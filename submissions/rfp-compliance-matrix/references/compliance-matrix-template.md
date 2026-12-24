# RFP Shredding & Compliance Matrix Reference

Use this taxonomy and output template when shredding an RFP, RFI, or tender document.

## 1. Obligation & Priority Classification
- **Mandatory (`shall`, `must`, `required`, `will`, `mandatory`):** Pass/fail or strict compliance gate; missing any item risks disqualification.
- **Scored (`evaluated`, `weighted`, `points`, `criteria`):** Directly affects proposal score; capture exact weight/points if stated.
- **Desirable (`should`, `preferred`, `may`, `optional`):** Value-add or differentiator; flag clearly so bid teams can weigh effort vs. score.

## 2. Standard Bid Categories
- `Administrative` — submission portal, deadlines, page limits, font/margin rules, required forms, insurance/tax certificates.
- `Functional` — core product/service capabilities, integrations, reporting, onboarding.
- `Security & Compliance` — SOC 2, ISO 27001, GDPR/HIPAA, SSO/MFA, encryption, data residency, audit logs.
- `SLA & Support` — uptime %, RTO/RPO, response/resolution times, support hours, escalation tiers.
- `Commercial & Legal` — pricing format, payment terms, liability caps, IP ownership, termination clauses.

## 3. Compliance Status Values
Assign `Compliance Status` strictly from these four values based on user-supplied capability evidence (product docs, past responses, certifications):
- `TBD` — Default when no capability evidence is supplied, or when the supplied evidence does not address the obligation.
- `Compliant` — Supplied capability evidence directly and fully satisfies the requirement.
- `Partially Compliant` — Supplied evidence covers part of the obligation, or requires configuration, workaround, or roadmap delivery (explain the partial gap in `Gap / Risk Flag`).
- `Non-Compliant` — Supplied capability evidence indicates the requirement cannot be met as stated.

## 4. Compliance Matrix Output Schema
Preserve the **original verbatim RFP wording** and give **each individual obligation its own row** (split compound sentences). Use these exact columns in Markdown (or CSV when the user asks for an export):

```csv
ID,Section Ref,Category,Requirement Text (Verbatim),Priority,Evaluation Weight,Compliance Status,Assigned Owner,Response Section Ref,Gap / Risk Flag
REQ-001,Sec 3.1 p.12,Security & Compliance,"Solution must support SAML 2.0 SSO.",Mandatory,Pass/Fail,TBD,Security Lead,TBD,""
REQ-002,Sec 3.1 p.12,Security & Compliance,"Solution must enforce MFA for all administrative users.",Mandatory,Pass/Fail,TBD,Security Lead,TBD,""
```

## 5. Vendor Q&A Escalation Format
For every ambiguous, contradictory, or high-risk requirement, append an entry to the **Vendor Q&A Log**:
- `Q-01 | Section Ref | Ambiguity / Conflict | Proposed Question for Buyer | Impact if Unresolved`
