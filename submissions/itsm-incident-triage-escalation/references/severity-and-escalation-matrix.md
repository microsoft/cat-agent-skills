# Incident Severity & Escalation Matrix

Apply this matrix exactly during **Step 2** of incident triage.

## Impact × Urgency Priority Matrix

| Impact \ Urgency | High (work blocked, no workaround) | Medium (degraded, workaround exists) | Low (minor) |
| :--- | :--- | :--- | :--- |
| **Organisation-wide / multi-site** | **P1 — Critical** | **P2 — High** | **P3 — Moderate** |
| **Department / team** | **P2 — High** | **P3 — Moderate** | **P4 — Low** |
| **Single user** | **P3 — Moderate** | **P4 — Low** | **P4 — Low** |

## Escalation Triggers (Skip L1 Self-Service)

Write the escalation summary and hand over to a person when **any** of these apply:

1. **Priority is P1 or P2** (multi-user outage, critical business service unavailable, executive hard blocker).
2. **Suspected security incident** (phishing, unexpected MFA prompts, unauthorised admin access, ransomware signs) → the security team, whatever the priority.
3. **No approved runbook or KEDB article matches** the incident.
4. **Runbook steps or an approved self-service action failed.**
5. **The user asks for a person** after one troubleshooting turn.

## Reference Initial Response Targets

Replace these defaults with your service desk's own SLAs.

| Priority | Initial response target | Suggested route |
| :--- | :--- | :--- |
| **P1 — Critical** | 15 minutes | Major-incident process and on-call engineer |
| **P2 — High** | 30 minutes | L2 support queue |
| **P3 — Moderate** | 4 business hours | Standard service desk queue |
| **P4 — Low** | 1 business day | Standard service desk queue |
