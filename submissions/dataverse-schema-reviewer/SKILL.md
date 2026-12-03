---
name: dataverse-schema-reviewer
description: >-
  Use this skill whenever the user asks to review, audit, design, or improve a
  Microsoft Dataverse table, entity schema, solution data model, or column and
  relationship structure, before recommending schema changes.
---

Audit a Microsoft Dataverse data model against Power Platform best practices and produce a prioritized, actionable review.

## Instructions

1. **Parse the provided schema.**
   - Accept any format: solution XML (`customizations.xml`), JSON metadata export, ERD description, CSV column list, or plain-text table definitions.
   - Inventory tables (logical/schema names, ownership type), columns (data types, max lengths, required levels, audit flags), relationships (1:N, N:N, cascade behaviors), and choice/option sets.

2. **Check publisher prefix and naming conventions.**
   - Verify consistent publisher prefixes (avoid `new_` in production solutions).
   - Flag inconsistent casing, ambiguous abbreviations, or pluralization mismatches in logical vs. display names.

3. **Evaluate data types and storage choices.**
   - Flag oversized `Text` columns where `Multiline Text` or `Choice` is more appropriate.
   - Identify free-text fields that should be global `Choice` sets or lookup tables for reporting and Copilot Studio grounding.
   - Check primary name columns—ensure they are meaningful for lookup search and not left as blank auto-numbers unless intentional.

4. **Review relationships and cascade behaviors.**
   - Flag risky `Cascade All` delete/assign behaviors on parental relationships that could cause accidental data loss or lock contention.
   - Spot missing alternate keys for external integrations and unnecessary N:N native relationships that lack metadata (suggesting a manual intersect table when attributes like role or effective date are needed).

5. **Assess security, auditing, and agent readiness.**
   - Check table ownership (`User/Team` vs. `Organization`) against row-level access requirements.
   - Flag sensitive columns (PII, financials) that lack column-level security or auditing.
   - Note whether descriptions on tables and columns are populated—clear descriptions improve Copilot Studio and Dataverse search grounding.

6. **Deliver a prioritized report.**
   - Organize findings into **Critical (Fix Before Production)**, **Recommended**, and **Nice-to-Have**.
   - For each finding, state the affected table/column, why it matters, and the exact recommended change.

## Guardrails

- Do not assume tenant-specific limits or custom plugins not present in the schema; state assumptions explicitly.
- Warn clearly before suggesting destructive changes (e.g., changing a column data type or deleting a relationship on an existing table with data).

## Tone

Direct, architectural, and practical—focused on maintainability, data integrity, and downstream app/agent performance.
