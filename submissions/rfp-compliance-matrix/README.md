# RFP Compliance Matrix

Shred an RFP, RFI, or tender document into a traceable compliance matrix so your bid team catches every mandatory requirement, formatting rule, and risk flag before writing a single page.

> **Scope note:** This skill extracts and structures RFP requirements for your bid team—it does **not** ship a built-in compliance framework or decide compliance on its own. By default, `Compliance Status` stays `TBD` unless you supply capability evidence.

## What it does

- **Captures submission rules upfront:** Deadlines, page limits, required forms, and Q&A cutoffs.
- **Preserves verbatim wording & granularity:** Keeps original RFP wording intact (rather than summarizing) and splits multi-obligation sentences so every individual requirement gets its own numbered row (`REQ-001`, `REQ-002`, ...) with exact section references, categories, and `Mandatory` / `Scored` / `Desirable` tags.
- **Tracks ownership & response mapping:** Generates a ready-to-assign matrix with `Compliance Status`, `Assigned Owner`, and `Response Section Ref` (so your team can verify where each requirement is answered in the proposal), plus CSV export on request.
- **Surfaces red flags & Q&A items:** Flags ambiguous clauses, strict SLAs, or missing details for buyer Q&A.

## Capability evidence & `Compliance Status`

- **What counts as capability evidence:** Product documentation, architecture/security specs, past RFP responses, or a list of active certifications (e.g., SOC 2, ISO 27001).
- **How to provide it:** Attach or paste your capability docs alongside the RFP in your prompt, or share them in a follow-up message after the initial matrix is generated.
- **Status values used:**
  - `TBD` — Default when no capability evidence is provided, or when supplied evidence does not address the requirement.
  - `Compliant` — Supplied evidence directly and fully satisfies the requirement.
  - `Partially Compliant` — Supplied evidence covers part of the requirement or needs configuration/roadmap work (gaps are noted in `Gap / Risk Flag`).
  - `Non-Compliant` — Supplied evidence shows the requirement cannot be met as stated.

## Example prompts

- "Shred this RFP PDF into a compliance matrix (one row per obligation) and list any questions we should ask during vendor Q&A."
- "Extract all security and SLA requirements from this RFI, and evaluate `Compliance Status` against our attached SOC 2 report and security whitepaper."
- "Map this RFP compliance matrix against our attached proposal outline to populate the `Response Section Ref` column."
