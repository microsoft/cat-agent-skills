# Dataverse Schema Audit Checklist

Use this checklist when auditing `customizations.xml`, JSON metadata exports, or tabular schema definitions.

## 1. Publisher & Naming Conventions
- **Publisher Prefix:** Confirm all custom tables, columns, relationships, and global choices use a dedicated solution publisher prefix (flag `new_` as Critical).
- **Schema vs. Logical Name:** Check consistent PascalCase for SchemaName and lowercase for LogicalName.
- **Primary Name Column (`PrimaryNameAttribute`):** Must be a meaningful, searchable text field (or formatted auto-number like `CASE-{SEQNUM:5}`). Flag if left as a generic unused `Name` field.

## 2. Column & Choice Design
- **Free-Text vs. Choice/Lookup:** Flag `nvarchar` / `Text` columns used for finite status, category, region, or priority values; recommend a Global Choice or Lookup table.
- **Max Length Sizing:** Flag `Single Line of Text` columns left at default `100` or inflated to `4000` when `Multiline Text` (`ntext`) or a tighter limit is appropriate.
- **Local vs. Global Choices:** Recommend Global Choices for any option set reused across 2+ tables or referenced by Power Automate / Copilot Studio topics.

## 3. Relationships & Cascade Rules
- **Cascade Delete (`CascadeDelete`):** Flag `Cascade` on `1:N` relationships unless child records have no independent audit value; prefer `Restrict` or `RemoveLink` to prevent accidental mass deletion and SQL lock contention.
- **Cascade Assign (`CascadeAssign`):** Flag `All` on high-volume parent-child hierarchies (e.g., Account -> Case -> Activity) due to ownership-update performance hits.
- **Native N:N vs. Manual Intersect:** Flag native `N:N` relationships if the business process needs attributes on the link (role, effective date, status, primary flag)—recommend an explicit intersect table.
- **Alternate Keys (`EntityKey`):** Verify at least one Alternate Key exists on tables synced with external systems (ERP, SAP, Dynamics, SharePoint).

## 4. Security, Auditing & Copilot Studio Readiness
- **Ownership (`OwnershipType`):** Verify `UserOwned` vs. `OrganizationOwned` matches row-level security needs (cannot be changed after table creation).
- **Auditing (`IsAuditEnabled`):** Enable on tables and sensitive columns; flag if auditing is off on financial, status, or approval fields.
- **Column-Level Security (`IsSecured`):** Flag PII, salary, SSN/tax ID, or token fields that lack column-level security.
- **Schema Descriptions (`Description`):** Verify table and column `Description` metadata is populated in plain business language—Copilot Studio and Dataverse search use these descriptions for grounding and disambiguation.
