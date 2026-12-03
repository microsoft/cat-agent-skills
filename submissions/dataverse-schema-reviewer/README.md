# Dataverse Schema Reviewer

Audit Microsoft Dataverse table definitions, relationships, choice sets, and ownership models against Power Platform best practices—before you ship to production or ground a Copilot Studio agent on the data.

## What it does

- **Naming & prefix checks:** Flags `new_` default prefixes, inconsistent casing, and unclear primary name columns.
- **Data type & modeling review:** Spots free-text fields that should be global Choices or lookups, missing alternate keys, and N:N relationships that need an intersect table.
- **Relationship & cascade safety:** Highlights risky `Cascade All` delete/assign rules.
- **Security & agent readiness:** Checks `User/Team` vs. `Organization` ownership, auditing, column-level security, and missing schema descriptions that help Copilot Studio understand your data.

## Example prompts

- "Review this Dataverse table definition for our Case Management solution before we lock the schema."
- "Check these `customizations.xml` entities for cascade delete risks and missing alternate keys."
- "Is this Dataverse model well-structured for grounding a Copilot Studio agent?"
