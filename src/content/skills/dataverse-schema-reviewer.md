---
name: Dataverse Schema Reviewer
description: "Audit Microsoft Dataverse table schemas, relationships, choice sets, and security boundaries against Power Platform best practices."
agentDescription: "Use this skill whenever the user asks to review, audit, design, or improve a Microsoft Dataverse table, entity schema, solution data model (`customizations.xml`), or column and relationship structure, before recommending schema changes."
platforms: [Copilot Studio, Cowork]
category: agent-development
tags: [dataverse, power-platform, schema, data-modeling, architecture]
author: sapanpatel1230
authorUrl: "https://github.com/sapanpatel1230"
authorGithub: sapanpatel1230
version: 1.0.0
createdAt: 2026-12-03
updatedAt: 2026-12-14
bundle: bundles/dataverse-schema-reviewer.zip
---
Audit a Microsoft Dataverse data model against Power Platform best practices using the structured checklist in `references/dataverse-audit-checklist.md`, and produce a prioritized, actionable review.

## Instructions

1. **Parse the provided schema.**
   - Accept any format: solution XML (`customizations.xml`), JSON metadata export, ERD description, CSV column list, or plain-text table definitions.
   - Inventory tables (logical/schema names, ownership type), columns (data types, max lengths, required levels, audit flags, descriptions), relationships (`1:N`, `N:N`, cascade behaviors), alternate keys, and choice/option sets.

2. **Run the audit checklist.**
   - Load and apply every section of `references/dataverse-audit-checklist.md`:
     1. Publisher & Naming Conventions (`new_` prefix, `PrimaryNameAttribute`, casing).
     2. Column & Choice Design (free-text vs. global `Choice`/lookup, max lengths).
     3. Relationships & Cascade Rules (`CascadeDelete`/`CascadeAssign` risks, native `N:N` vs. intersect table, missing `EntityKey` alternate keys).
     4. Security, Auditing & Copilot Studio Readiness (`OwnershipType`, `IsAuditEnabled`, `IsSecured`, and plain-language `Description` metadata for agent grounding).

3. **Deliver a prioritized findings report.**
   - Start with a brief **Schema Summary** (table count, ownership model, key gaps).
   - Output a **Findings Table**: `Severity | Table / Column | Rule | Finding & Risk | Recommended Fix`.
   - Group or order rows by severity: **Critical (Fix Before Production)**, **Recommended**, and **Nice-to-Have**.
   - Close with a **Migration / Pre-Production Checklist** noting which changes are non-breaking vs. destructive (e.g., `OwnershipType` or column data type changes).

## Guardrails

- Do not assume tenant-specific limits or custom plugins not present in the schema; state assumptions explicitly.
- Warn clearly before suggesting destructive changes (e.g., changing a column data type, ownership type, or deleting a relationship on an existing table with data).

## Tone

Direct, architectural, and practical—focused on maintainability, data integrity, and downstream app/agent performance.
