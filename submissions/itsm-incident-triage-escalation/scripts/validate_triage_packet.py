#!/usr/bin/env python3
"""Zero-dependency validator for ServiceNow incident triage packets."""

import json
import re
import sys
from pathlib import Path

REQUIRED_FIELDS = {
    "correlation_id": str,
    "short_description": str,
    "description": str,
    "impact": int,
    "urgency": int,
    "priority": str,
    "category": str,
    "cmdb_ci": str,
    "assignment_group": str,
    "confidence_score": (int, float),
    "escalation_required": bool,
    "work_notes": str,
}

EXPECTED_PRIORITY = {
    (1, 1): "P1", (1, 2): "P2", (1, 3): "P3",
    (2, 1): "P2", (2, 2): "P3", (2, 3): "P4",
    (3, 1): "P3", (3, 2): "P4", (3, 3): "P4",
}

ALLOWED_CATEGORIES = {
    "Network", "Software", "Hardware", "Identity & Access", "Collaboration", "Security", "Other",
}

SECOPS_GROUP = "SecOps-Incident-Response"

# Patterns are matched against each decoded string value (see _iter_strings), never against
# serialized JSON, where json.dumps would turn a tab or newline into an escape sequence.
SECRET_PATTERNS = [
    (re.compile(r"(?i)\bbearer\s+[A-Za-z0-9\-._~+/]+=*"), "Bearer token detected"),
    # A credential-named key followed by a value. The optional quote after the name catches
    # JSON-style keys such as {"password": "..."}; the token names cover a copied OAuth/OIDC
    # response ({"access_token": "...", "token_type": "Bearer"}), where the bearer rule above
    # cannot fire because the token and its type are separate fields.
    (re.compile(
        r"(?i)(password|passwd|pwd|secret|api[_-]?key|private[_-]?key|"
        r"(?:access|refresh|id|auth|session|sas)[_-]?token|connection[_-]?string|account[_-]?key)"
        r"[\"']?\s*[:=]\s*\S+"
    ), "Possible credential/secret detected"),
    # Raw token formats that need no key name: a JSON Web Token, and an Azure Storage key
    # inside a connection string.
    (re.compile(r"\beyJ[A-Za-z0-9_-]{5,}\.[A-Za-z0-9_-]{5,}\.[A-Za-z0-9_-]*"), "JSON Web Token detected"),
    (re.compile(r"(?i)AccountKey=[A-Za-z0-9+/=]{20,}"), "Storage account key detected"),
    (re.compile(r"\b\d{3}-\d{2}-\d{4}\b"), "Possible SSN/PII detected"),
]

CITATION_URL = re.compile(r"^https?://\S+$")

# bool is a subclass of int in Python, so numeric fields must reject it explicitly.
NUMERIC_FIELDS = {"impact", "urgency", "confidence_score"}


def _iter_strings(value):
    """Yield every string in a JSON value, including keys and nested citations.

    A key and its scalar value are also yielded together as "key: value", so a pair such as
    {"password": "..."} is seen by the credential pattern even though key and value are
    separate strings in the decoded JSON.
    """
    if isinstance(value, str):
        yield value
    elif isinstance(value, dict):
        for k, v in value.items():
            yield from _iter_strings(k)
            if isinstance(k, str) and isinstance(v, (str, int, float)) and not isinstance(v, bool):
                yield f"{k}: {v}"
            yield from _iter_strings(v)
    elif isinstance(value, list):
        for item in value:
            yield from _iter_strings(item)


def validate_packet(data: dict) -> list[str]:
    errors: list[str] = []

    if not isinstance(data, dict):
        return ["Payload must be a JSON object."]

    for field, expected_type in REQUIRED_FIELDS.items():
        if field not in data:
            errors.append(f"Missing required field: '{field}'")
        elif field in NUMERIC_FIELDS and isinstance(data[field], bool):
            errors.append(f"Field '{field}' must be a number, not a boolean.")
        elif not isinstance(data[field], expected_type):
            errors.append(f"Field '{field}' must be of type {expected_type}, got {type(data[field]).__name__}")

    if errors:
        return errors

    allowed = set(REQUIRED_FIELDS) | {"kb_citations"}
    # Field names come from untrusted input, so report only how many there are, never the names.
    extras = set(data) - allowed
    if extras:
        errors.append(f"{len(extras)} unexpected field(s) present (schema sets additionalProperties=false).")

    if data["priority"] not in ("P1", "P2", "P3", "P4"):
        errors.append("priority must be one of P1, P2, P3, P4.")

    if data["category"] not in ALLOWED_CATEGORIES:
        errors.append(f"category must be one of {sorted(ALLOWED_CATEGORIES)}.")

    citations = data.get("kb_citations", [])
    # A citation counts as grounding evidence only with a non-blank title and an http(s) URL;
    # otherwise an empty entry would satisfy the no-verified-KB escalation check below.
    if not isinstance(citations, list) or not all(
        isinstance(c, dict)
        and isinstance(c.get("title"), str) and c["title"].strip()
        and isinstance(c.get("url"), str) and CITATION_URL.match(c["url"].strip())
        for c in citations
    ):
        errors.append("kb_citations must be a list of objects with a non-blank 'title' and an http(s) 'url'.")
        citations = []

    if len(data["correlation_id"].strip()) < 8:
        errors.append("correlation_id must be at least 8 characters for idempotency.")

    if not (10 <= len(data["short_description"]) <= 160):
        errors.append("short_description must be between 10 and 160 characters.")

    if len(data["description"].strip()) < 20:
        errors.append("description must be at least 20 characters.")

    if (data["impact"], data["urgency"]) not in EXPECTED_PRIORITY:
        errors.append("impact and urgency must each be 1, 2, or 3.")
    else:
        expected_p = EXPECTED_PRIORITY[(data["impact"], data["urgency"])]
        if data["priority"] != expected_p:
            # impact and urgency are validated integers here; the priority value itself is not echoed.
            errors.append(f"Priority mismatch: impact={data['impact']}, urgency={data['urgency']} requires '{expected_p}'.")

    if not (0.0 <= float(data["confidence_score"]) <= 1.0):
        errors.append("confidence_score must be between 0.0 and 1.0.")

    if data["priority"] in ("P1", "P2") and not data["escalation_required"]:
        errors.append(f"{data['priority']} incidents must set escalation_required=true.")

    if float(data["confidence_score"]) < 0.80 and not data["escalation_required"]:
        errors.append("Low confidence (< 0.80) incidents must set escalation_required=true.")

    # Mandatory trigger 3: zero verified KB/runbook matches escalates, whatever the confidence.
    if not citations and not data["escalation_required"]:
        errors.append("Incidents with no verified KB citations must set escalation_required=true.")

    # Mandatory trigger 2 in references/severity-and-escalation-matrix.md: a security incident
    # escalates to SecOps whatever its priority or confidence.
    if data["category"] == "Security":
        if not data["escalation_required"]:
            errors.append("Security incidents must set escalation_required=true, whatever their priority or confidence.")
        if data["assignment_group"] != SECOPS_GROUP:
            errors.append(f"Security incidents must be assigned to '{SECOPS_GROUP}'.")

    if not data["work_notes"].startswith("[AI Incident Copilot Triage]"):
        errors.append("work_notes must begin with '[AI Incident Copilot Triage]' for transparency.")

    strings = list(_iter_strings(data))
    for pattern, msg in SECRET_PATTERNS:
        if any(pattern.search(s) for s in strings):
            errors.append(f"Security hygiene failure: {msg}")

    return errors


def main() -> int:
    if len(sys.argv) != 2:
        print("Usage: python validate_triage_packet.py <payload.json>")
        return 2
    payload_path = Path(sys.argv[1])
    if not payload_path.exists():
        print(f"File not found: {payload_path}")
        return 2
    data = json.loads(payload_path.read_text(encoding="utf-8"))
    errors = validate_packet(data)
    if errors:
        print("VALIDATION FAILED:")
        for e in errors:
            print(f"  - {e}")
        return 1
    print("VALIDATION PASSED: Incident triage packet is schema-valid, deterministic, and sanitized.")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())


