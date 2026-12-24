---
name: rfp-compliance-matrix
description: >-
  Use this skill whenever the user asks to analyze an RFP, RFI, or tender
  document to build a compliance matrix, shred requirements, or identify bid
  gaps and submission deliverables, before drafting a proposal response.
---

Shred an RFP, RFI, or tender document into a complete, traceable compliance matrix using the taxonomy and schema in `references/compliance-matrix-template.md`.

## Instructions

1. **Capture submission & administrative rules first.**
   - Extract: Submission deadline (with timezone), delivery method/portal, page or word limits, formatting rules (font, margins, file type), required forms/certifications, and vendor Q&A deadline.
   - Present these in a **Submission Gatekeepers** summary block at the top so nothing is buried.

2. **Shred and classify every obligation individually.**
   - Load `references/compliance-matrix-template.md` and apply its **Obligation & Priority Classification** (`Mandatory`, `Scored`, `Desirable`) and **Standard Bid Categories** (`Administrative`, `Functional`, `Security & Compliance`, `SLA & Support`, `Commercial & Legal`).
   - **Keep original RFP wording verbatim** instead of paraphrasing or summarizing, so exact thresholds, metrics, and legal qualifiers remain intact.
   - **Split multi-obligation sentences** so each distinct obligation receives its own sequential row (`REQ-001`, `REQ-002`, ...) and nothing gets missed when a single sentence asks for multiple things.
   - Preserve the exact section/page reference from the source document and capture evaluation weights/points wherever stated.

3. **Build the Compliance Matrix & evaluate supplied evidence.**
   - Output the Markdown table using the exact column schema from `references/compliance-matrix-template.md`:
     `ID | Section Ref | Category | Requirement Text (Verbatim) | Priority | Evaluation Weight | Compliance Status | Assigned Owner | Response Section Ref | Gap / Risk Flag`
   - **Compliance Status:** Default to `TBD` unless the user supplied capability evidence (e.g., product documentation, feature matrices, past RFP responses, or a list of certifications). When evidence is provided, evaluate each row using the four defined status values (`Compliant`, `Partially Compliant`, `Non-Compliant`, `TBD`) and note any partial gaps or missing evidence in `Gap / Risk Flag`.
   - **Response Section Ref:** Populate with the corresponding section/heading if the user provided a proposal outline or draft; otherwise default to `TBD` so the bid team can track where each requirement is answered.
   - Offer a downloadable/copyable CSV block if the matrix exceeds 15 rows or if the user asks for Excel/SharePoint import.

4. **Compile Red Flags & Vendor Q&A Log.**
   - Using the **Vendor Q&A Escalation Format** in `references/compliance-matrix-template.md`, list contradictory clauses, unrealistic SLAs, strict liability/IP terms, or missing technical details to submit before the Q&A cutoff.

## Guardrails

- Keep original RFP wording verbatim—never paraphrase away mandatory constraints (numbers, SLAs, certifications, deadlines), and split compound obligations into separate rows.
- Never infer `Compliant` or `Partially Compliant` without explicit capability evidence supplied by the user—default `Compliance Status` to `TBD`.

## Tone

Thorough, structured, and bid-ready—optimized for proposal managers, solution architects, and legal reviewers.
