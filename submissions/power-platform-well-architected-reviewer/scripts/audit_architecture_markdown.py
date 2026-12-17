#!/usr/bin/env python3
"""Zero-dependency pre-screener for Power Platform architecture drafts (Markdown/text).

This is a fast first pass that points the reviewer at likely gaps. It does not replace the
review in SKILL.md: a clean result means none of these signals were found, not that the
architecture is Well-Architected.

Exit codes: 0 = no findings, 1 = one or more findings, 2 = usage or file error.
"""

import re
import sys
from pathlib import Path

REQUIRED_PILLARS = [
    "Reliability",
    "Security",
    "Operational Excellence",
    "Performance Efficiency",
    "Experience Optimization",
]

SLOP_PATTERNS = [
    (r"(?i)verify\s+(against|with)\s+current\s+microsoft.*documentation\s+before\s+implementation", "Unedited AI-draft disclaimer detected"),
    (r"(?i)reusable\s+draft\s+based\s+on\s+prior\s+discussion", "Unedited AI-draft disclaimer detected"),
    (r"(?i)verify\s+capabilities\s+before\s+implementation", "Unedited AI-draft disclaimer detected"),
    (r"(?i)visual\s+in\s+this\s+file\s+was\s+generated\s+with\s+(microsoft\s+)?copilot", "AI-generated diagram disclaimer detected"),
    (r"(?i)(dataverse|azure\s+sql)\s+and/or\s+(dataverse|azure\s+sql)", "System-of-record hedging ('Dataverse and/or Azure SQL') detected"),
    (r"(?i)delivery\s+roadmap", "Consulting SOW section ('Delivery Roadmap') found in reference architecture"),
]

# A custom API runtime named without an Azure compute host is a High-Severity Gap in SKILL.md.
# Patterns name a service runtime (e.g. "Python API", "FastAPI"), not a language mentioned in
# passing (e.g. "a Python script in the pipeline").
RUNTIME_PATTERNS = [
    (r"(?i)\bnode\.?js\b", "Node.js"),
    (r"(?i)\bnest\.?js\b", "NestJS"),
    (r"(?i)\bexpress(\.js)?\s+(api|server|backend)\b", "Express"),
    (r"(?i)\bpython\s+(api|service|backend|microservice)\b", "Python API"),
    (r"(?i)\b(fastapi|flask|django)\b", "Python web framework"),
    (r"(?i)\bspring\s+boot\b", "Spring Boot"),
    (r"(?i)\basp\.net(\s+core)?\b", "ASP.NET"),
]

# Word boundaries matter: a bare substring test for "aks" would match "breaks" or "speaks".
HOST_PATTERN = re.compile(
    r"(?i)\b(container\s+apps|app\s+service|azure\s+functions|function\s+app|aks|azure\s+kubernetes\s+service|kubernetes)\b"
)

GOVERNANCE_TERMS = [
    (r"(?i)\b(dlp|data\s+loss\s+prevention)\b", "DLP policy"),
    (r"(?i)\bmanaged\s+environments?\b", "Managed Environments"),
    (r"(?i)\bmanaged\s+solutions?\b", "Managed Solutions"),
    (r"(?i)\bcorrelation[\s_-]?ids?\b", "Correlation ID"),
]

# Generative AI in the workload makes the Responsible AI audit (SKILL.md Step 3) mandatory.
GENAI_PATTERN = re.compile(
    r"(?i)\b(copilot\s+studio|azure\s+openai|ai\s+foundry|ai\s+builder\s+prompts?|generative\s+(ai|orchestration)|large\s+language\s+model|llm)\b"
)
RAI_PATTERN = re.compile(r"(?i)\bresponsible\s+ai\b")


def _labelled_sections(text: str) -> str:
    """Return the text of headings and bold labels, where a document names its sections.

    A pillar counts as covered only when it is a heading ("## Security") or a bold label
    ("**Security**"). Otherwise a passing mention, or a Responsible AI principle such as
    "Reliability & Safety" or "Privacy & Security", would wrongly mark the pillar as present.
    """
    headings = re.findall(r"(?m)^\s{0,3}#{1,6}\s+(.+)$", text)
    bold = re.findall(r"\*\*([^*\n]+)\*\*|__([^_\n]+)__", text)
    labels = headings + [a or b for a, b in bold]
    # Drop the Responsible AI principles that share a word with a pillar.
    rai_names = re.compile(r"(?i)reliability\s*(&|and)\s*safety|privacy\s*(&|and)\s*security")
    return "\n".join(rai_names.sub("", label) for label in labels)


def audit_text(text: str) -> dict:
    labels = _labelled_sections(text)
    missing_pillars = [
        p for p in REQUIRED_PILLARS
        if not re.search(r"(?i)\b" + r"\s+".join(p.split()) + r"\b", labels)
    ]

    slop_hits = list(dict.fromkeys(msg for pattern, msg in SLOP_PATTERNS if re.search(pattern, text)))

    hosting_gaps = []
    if not HOST_PATTERN.search(text):
        for pattern, runtime in RUNTIME_PATTERNS:
            if re.search(pattern, text):
                hosting_gaps.append(
                    f"Mentions '{runtime}' without naming an Azure compute host "
                    "(Container Apps, App Service, Azure Functions, AKS)."
                )
        hosting_gaps = list(dict.fromkeys(hosting_gaps))

    missing_gov = [name for pattern, name in GOVERNANCE_TERMS if not re.search(pattern, text)]

    missing_rai = []
    if GENAI_PATTERN.search(text) and not RAI_PATTERN.search(text):
        missing_rai.append("Generative AI is in scope but no Responsible AI section was found.")

    return {
        "missing_pillars": missing_pillars,
        "slop_hits": slop_hits,
        "hosting_gaps": hosting_gaps,
        "missing_governance": missing_gov,
        "missing_responsible_ai": missing_rai,
    }


def main() -> int:
    if len(sys.argv) != 2:
        print("Usage: python audit_architecture_markdown.py <architecture.md>")
        return 2
    path = Path(sys.argv[1])
    if not path.is_file():
        print(f"Not a readable file: {path.name or path}")
        return 2
    try:
        text = path.read_text(encoding="utf-8", errors="replace")
    except OSError as exc:
        print(f"Could not read {path.name}: {exc.strerror}")
        return 2
    if not text.strip():
        print(f"{path.name} is empty; nothing to pre-screen.")
        return 2

    result = audit_text(text)
    issue_count = sum(len(v) for v in result.values())

    print(f"=== Architecture Pre-Screen: {path.name} ===")
    for label, key in [
        ("Missing Well-Architected Pillars (as headings or bold labels)", "missing_pillars"),
        ("AI-Slop / Draft Signals", "slop_hits"),
        ("Missing Compute Hosting Boundaries", "hosting_gaps"),
        ("Missing Core Governance Terms", "missing_governance"),
        ("Responsible AI", "missing_responsible_ai"),
    ]:
        items = result[key]
        status = "OK" if not items else f"{len(items)} finding(s)"
        print(f"\n[{label}] — {status}")
        for item in items:
            print(f"  - {item}")

    print("\nA clean pre-screen is not a verdict: complete the full review in SKILL.md.")
    return 1 if issue_count > 0 else 0


if __name__ == "__main__":
    raise SystemExit(main())
