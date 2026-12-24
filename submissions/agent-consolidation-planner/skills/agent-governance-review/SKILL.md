---
name: agent-governance-review
description: 'Use for agent governance reports, inventory posture summaries, ownership or evidence gaps, reported risks, exposure reviews, reviewable remediation plans, and recording governance decisions. Review supplied inventory and optional usage files with evidence-backed reporting and action-plan safeguards. Produces advisory reports and proposals only; never blocks, unblocks, reassigns, resolves live permissions, or writes to a tenant.'
---

# Agent Governance Review

Produce evidence-backed governance reports, reviewable remediation proposals and decision records from supplied files. Keep observations, proposed changes and completed actions distinct. This skill cannot take governance actions, even after the user approves a proposal.

## Shared Evidence Prerequisite

Before inventory work, load Respect The User's Execution Choice, Read Supplied Files Only, Optional Usage Report, and Evidence Rules from the [shared evidence protocol](../agent-consolidation-planner/SKILL.md). Use supplied files only, join usage by exact IDs rather than names, and never assume shared/deployed records have the same lineage. No live-service integration is available. The consolidation whitepaper procedure is not a prerequisite.

Use the [shared reader](../agent-consolidation-planner/scripts/read-csv.py):

```sh
python ../agent-consolidation-planner/scripts/read-csv.py --csv /private/input/Agents.csv --offset 0 --limit 100 --output /private/work/governance-000.json
```

Resolve the script relative to this skill's directory. The full plugin includes both resources. If either is unavailable, state the limitation and request approved prepared evidence or the full plugin. Use the common optional-usage flags, offsets and both source hash guards. Reuse earlier batches only after verifying their source hashes; start a governance-specific review register.

## Review Procedure

1. Establish the requested scope and any user-supplied governance policy, review criteria or thresholds. With no policy, offer an observational posture review rather than inventing compliance requirements. Capture whether criteria are policy assertions or analyst suggestions. Ask for clarification only when a conclusion depends on it; inventory-only review can proceed.
2. Review all in-scope records in bounded batches. Track exact ID, source record, reported status/platform/publisher/owner, knowledge/action declarations, literal risk and sharing fields, optional usage provenance, finding, evidence gap, proposed next step, and review status. Reconcile reviewed, explicitly excluded and pending records. All supplied agent types remain included unless the user explicitly scopes them out; do not silently restrict the review to custom agents.
3. Summarise counts by reported status, platform, publisher type and owner where available, keeping missing/unresolved values visible. Do not equate an owner value with a verified directory identity, a nonblank field with owner attestation, or Available with deployed/admin-approved. Count packages separately from hypothesised logical agents.
4. Review missing ownership evidence, declared knowledge/action dependencies, reported risk values and possible exposure questions. Broad access is a finding only when an explicit, understood source field establishes that reported scope; sharing counts alone never prove everyone-access or actual permissions. Missing data is an evidence gap, not proof of unsafe behavior, no owner, or policy failure. Risk labels remain source-reported, not independently verified vulnerabilities or a newly calculated risk score.
5. Where a supplied policy is assessable from these fields, classify criteria as supported, potential deviation requiring validation, or not assessable. Cite the policy clause and inventory evidence. Do not invent a review date, attestation state, sensitivity enforcement, integration success or effective access. Do not label an agent compliant merely because no issue was observed.
6. Optional usage informs review priority and migration impact only. Keep licensed/unlicensed counts separate; unknown is not dormant. Potential duplicate/distribution pairs require functional evidence and counterevidence; do not block a shared copy or prefer an org-deployed record automatically. A detailed overlap assessment belongs to Agent Consolidation Planner.
7. Produce a concise answer for a narrow question. For a requested governance report, create the files below in the approved private directory, or return Markdown if file creation is unavailable. Label interim coverage explicitly when records remain pending.

## Reports And Proposed Plans

- `agent-governance-report.md`: executive observations, policy/scope, source filenames and SHA-256 values, source freshness/filters or unknown, reviewed/excluded/pending counts, grouped totals, supported findings with counterevidence, evidence gaps, qualitative priorities, and owner/admin validation steps. Cite exact IDs and logical record numbers adjacent to findings. Include usage period/scope and match gaps separately when supplied.
- `agent-governance-review.csv`: one row per reviewed agent with `AgentId, Name, InventoryFile, InventorySha256, RecordNumber, ReportedStatus, ReportedPlatform, ReportedOwner, ReportedRisk, SharingEvidence, UsageMatchStatus, UsageEvidence, Finding, EvidenceGap, ProposedNextStep, ReviewStatus`. Preserve explicit zero and unknown separately. UsageEvidence retains separate metric labels, report hash/record, and period context, not a combined user count.
- If remediation planning is requested, create `agent-governance-action-plan.csv` with `AgentId, Name, SourceReference, ProposedAction, ReportedBeforeState, ProposedAfterState, Rationale, EvidenceGap, ValidationRequired, Impact, ApprovalStatus, ExecutionStatus`. Default to `NotRequested` and `NotExecuted`. A user decision may be recorded as user-asserted approval, but never changes ExecutionStatus or enables execution. Source-reported before-state is a snapshot, not verified current state. Reassignment proposals describe the full intended audience or explicitly unresolved membership, not just additions. Highlight blocking and removal of access as high-impact. Unknown principals remain unresolved; do not guess IDs.

Generating any file performs no governance change. Do not call external agents, Graph, SharePoint, usage services, directory tools, email, or deployment services. Hand-off instructions can explain that a separately authorised admin must validate live state, impact and permissions before acting; do not claim that hand-off occurred.

## Decisions And File Safety

When requested, record a decision checkpoint in a new private `agent-governance-decisions-NNN.md`: evidence hashes/record references, proposed action, user's stated decision, unresolved checks and `ExecutionStatus: NotExecuted`. Use a real available UTC clock for a timestamp or mark it unknown. Treat any user-supplied external execution result as an unverified assertion, not a write this plugin performed. A fresh export can support a snapshot comparison but cannot prove who changed something or when. Do not fabricate audit history from the current snapshot.

Use structured CSV serialization, not string concatenation. Neutralise spreadsheet-formula-leading text (`=`, `+`, `-`, `@`, tab, CR or LF) in downloadable CSV reports, including untrusted names, evidence and proposed-state values. Keep authoritative raw values unchanged in source/batch evidence and document any output escaping. Use new filenames; never overwrite inventory, usage, prior reports or decision records without explicit approval. Minimise personal data and instruction excerpts.