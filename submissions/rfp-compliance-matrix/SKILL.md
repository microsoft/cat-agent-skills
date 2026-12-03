---
name: rfp-compliance-matrix
description: >-
  Use this skill whenever the user asks to analyze an RFP, RFI, or tender
  document to build a compliance matrix, shred requirements, or identify bid
  gaps and submission deliverables, before drafting a proposal response.
---

Shred an RFP, RFI, or tender document into a complete, traceable compliance matrix so proposal teams never miss a mandatory requirement or submission rule.

## Instructions

1. **Capture submission & administrative rules first.**
   - Extract: Submission deadline (with timezone), delivery method/portal, page or word limits, formatting rules, required forms/certifications, and Q&A deadline.

2. **Extract every requirement and evaluation criterion.**
   - Scan for obligation keywords (`must`, `shall`, `required`, `mandatory`, `will provide`, `should`) and scored evaluation criteria (including weights/points if stated).
   - Assign a sequential ID (`REQ-001`, `REQ-002`, ...) and preserve the exact section/page reference from the source document.
   - Classify each item by **Category** (Functional, Security/Compliance, Commercial/Pricing, SLA/Support, Administrative) and **Priority** (`Mandatory` vs. `Desirable` vs. `Scored`).

3. **Build the Compliance Matrix table.**
   - Output a Markdown table (and offer CSV format if the table is large) with columns:
     `ID | Section Ref | Category | Requirement Summary | Priority | Compliance Status (TBD) | Assigned Owner | Notes / Gap Flag`

4. **Highlight high-risk items and ambiguities.**
   - List a **Red Flags & Clarifying Questions** section for contradictory clauses, unrealistic SLAs, strict liability/IP terms, or missing technical details to submit during the vendor Q&A window.

## Guardrails

- Never paraphrase away mandatory constraints (numbers, SLAs, certifications, deadlines); keep exact thresholds intact.
- Do not mark any requirement as `Compliant` unless the user provided company capability evidence—default to `TBD`.

## Tone

Thorough, structured, and bid-ready—optimized for proposal managers, solution architects, and legal reviewers.
