# Incident Severity & L2 Escalation Matrix

Use this matrix deterministically during **Step 2** of incident triage.

## Impact × Urgency Priority Matrix

| Impact \ Urgency | High (Work blocked, no workaround) | Medium (Degraded, workaround exists) | Low (Minor / informational) |
| :--- | :--- | :--- | :--- |
| **Enterprise / Multi-Site (1)** | **P1 — Critical** | **P2 — High** | **P3 — Moderate** |
| **Department / Team (2)** | **P2 — High** | **P3 — Moderate** | **P4 — Low** |
| **Single User (3)** | **P3 — Moderate** | **P4 — Low** | **P4 — Low** |

## Mandatory Escalation Triggers (Bypass L1 Self-Service)

Immediately create a ServiceNow incident and emit an L2 Teams Adaptive Card when **any** of the following apply:

1. **Priority is P1 or P2** (multi-user outage, critical business service unavailable, executive/VIP hard blocker).
2. **Suspected Security Incident** (phishing compromise, anomalous MFA prompts, unauthorized admin access, ransomware indicators) → Route to `SecOps-Incident-Response`.
3. **Low Grounding Confidence (< 0.80)** or zero verified KB/runbook matches.
4. **Failed Auto-Remediation** (Power Automate flow returned a non-transient error or exhausted retries).
5. **User Explicitly Requests Human Support** after one troubleshooting turn.

## Target Initial Response SLAs (Reference Defaults)

| Priority | Initial Response Target | Escalation Channel |
| :--- | :--- | :--- |
| **P1 — Critical** | 15 minutes | Teams Major Incident Swarm Channel + On-Call Pager |
| **P2 — High** | 30 minutes | Teams L2 Queue Adaptive Card |
| **P3 — Moderate** | 4 business hours | Standard ServiceNow L1/L2 Queue |
| **P4 — Low** | 1 business day | Standard ServiceNow L1 Queue |

