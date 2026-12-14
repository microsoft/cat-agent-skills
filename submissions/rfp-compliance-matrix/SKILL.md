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

2. **Shred and classify every requirement.**
   - Load `references/compliance-matrix-template.md` and apply its **Obligation & Priority Classification** (`Mandatory`, `Scored`, `Desirable`) and **Standard Bid Categories** (`Administrative`, `Functional`, `Security & Compliance`, `SLA & Support`, `Commercial & Legal`).
   - Assign a sequential ID (`REQ-001`, `REQ-002`, ...) and preserve the exact section/page reference from the source document.
   - Capture evaluation weights/points wherever stated.

3. **Build the Compliance Matrix.**
   - Output the Markdown table using the exact column schema from `references/compliance-matrix-template.md`:
     `ID | Section Ref | Category | Requirement Summary | Priority | Evaluation Weight | Compliance Status | Assigned Owner | Gap / Risk Flag`
   - Default `Compliance Status` to `TBD` unless the user supplied capability evidence.
   - Offer a downloadable/copyable CSV block if the matrix exceeds 15 rows or if the user asks for Excel/SharePoint import.

4. **Compile Red Flags & Vendor Q&A Log.**
   - Using the **Vendor Q&A Escalation Format** in `references/compliance-matrix-template.md`, list contradictory clauses, unrealistic SLAs, strict liability/IP terms, or missing technical details to submit before the Q&A cutoff.

## Guardrails

- Never paraphrase away mandatory constraints (numbers, SLAs, certifications, deadlines); keep exact thresholds intact.
- Do not mark any requirement as `Compliant` unless the user provided company capability evidence—default to `TBD`.

## Tone

Thorough, structured, and bid-ready—optimized for proposal managers, solution architects, and legal reviewers.
