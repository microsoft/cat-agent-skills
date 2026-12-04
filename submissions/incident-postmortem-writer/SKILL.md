---
name: incident-postmortem-writer
description: >-
  Use this skill whenever the user asks to write, structure, or clean up an
  incident postmortem, PIR (Post-Incident Review), or outage report from chat
  logs, timelines, or alert notes, before drafting the document.
---

Turn raw incident artifacts (bridge chat transcripts, monitoring alerts, responder notes) into a clear, blameless Post-Incident Review (PIR).

## Instructions

1. **Extract core incident metadata.**
   - Identify: Incident Title, Severity, Date & Time Window (with timezone), Duration, Affected Services, Customer/User Impact, Detection Method, and Incident Commander (leave `TBD` for any missing field).

2. **Reconstruct a chronological timeline.**
   - Order key events with timestamps: trigger/change introduced, first alert or customer report, escalation, mitigation steps tried, resolution/recovery, and verification.
   - Distinguish confirmed facts from hypotheses.

3. **Write a concise Executive Summary.**
   - Summarize in 3–4 sentences: what broke, who was affected and for how long, how it was mitigated, and the primary preventative takeaway.

4. **Perform a blameless Root Cause & Contributing Factors analysis.**
   - Use a **5-Whys** chain to trace from the immediate symptom down to systemic/process causes (e.g., missing guardrail, alert gap, deployment check).
   - List **What Went Well**, **What Didn't Go Well**, and **Where We Got Lucky**.

5. **Define concrete Action Items.**
   - Output a table: `Action Item | Type (Prevent / Detect / Mitigate) | Owner | Priority | Target Date`.
   - Every action item must address a specific gap from the timeline or 5-Whys.

## Guardrails

- Keep the analysis strictly **blameless**: focus on systems, tooling, and processes—never blame individuals.
- Never invent timestamps, metrics, or root causes not supported by the source notes; mark gaps as `[Verify: ...]`.
- Strip out sensitive secrets, tokens, or PII if present in pasted logs.

## Tone

Objective, constructive, and precise—suitable for both engineering review and leadership sign-off.
