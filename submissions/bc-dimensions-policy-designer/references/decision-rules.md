# Dimension policy decision rules

## Model and allocation

| Decision | Rule | Evidence or caution |
| --- | --- | --- |
| Dimension versus attribute | Use a dimension for a justified transactional analysis axis. Reuse an existing field/module when it already satisfies the reporting grain. | A salesperson field or project record is not automatically a new dimension requirement. Verify report access before deciding. |
| Values and hierarchy | Define meanings, ownership, posting eligibility, blocked flags, and lifecycle. | Do not assume every total/grouping value is usable on entries. Check the supplied value type against the target version. |
| Global/shortcut slots | Two globals, eight total shortcuts. Globals are also shortcut dimensions 1 and 2. | Do not propose ten independent slots or require every dimension to have a shortcut. |
| Populated-company changes | Separate a proposed allocation from the controlled dimension-change process. | Changes can update stored global/shortcut representations and affect performance, locking, reports, and integrations. They are not historical reclassification by new defaults. |

## Value Posting is not default selection

| Value Posting | Validation meaning | Example |
| --- | --- | --- |
| Blank | No restriction from this Value Posting setting; other controls still apply. | SALES may be suggested but not mandatory just because it is a default. |
| Code Mandatory | A nonblank value is required; any applicable Allowed Values Filter further restricts it. | A blank default plus Code Mandatory requires a deliberate selection, not an invented value. |
| Same Code | The effective value must equal the configured default value. | SALES and ADMIN requirements for the same dimension can conflict. A deliberately blank Same Code default requires a blank value; it is not Code Mandatory. |
| No Code | The dimension must not be used for the affected account. | Conflicts with a requirement for a nonblank value on the same posting context. |

Preserve the distinction between an omitted dimension, an explicitly empty
value, an unknown column, and a literal setting label such as "Blank" in a
normalized fixture. Confirm export conventions before interpreting them.

Default dimension priorities are scoped by source code and source table.
Priority 1 is higher than priority 2 in the documented example. Do not extrapolate
an arbitrary global "customer always wins" rule. Current documentation describes
a lowest-table-ID selection for tied tables, but also discusses entry order and
same-account-type conflicts; verify the exact context/build rather than promising
tie outcomes. Prefer explicit, owner-justified priorities where appropriate.

On sales/purchase documents, header dimensions are treated as coming from the
customer/vendor, including values entered manually or inherited from other
sources. Entry order and overwrite decisions therefore matter. A selected
default still must satisfy applicable posting restrictions; priorities do not
make contradictory Same Code/No Code rules compatible.

Account-specific and account-type defaults need separate evidence. Identify
applicable rules and test their interactions rather than assuming a default
selection proves posting is valid. Include balancing accounts for journals.
Unresolved Allowed Values Filter syntax requires clarification or a verified
expanded set, not guessed string matching.

## Combination rules

- **No limitation:** no restriction from this pair setting; other controls apply.
- **Blocked:** both dimensions cannot coexist on an entry, regardless of values.
- **Limited:** only specifically blocked value pairs are prohibited by that
  combination rule. A blank value-combination cell means allowed by that rule,
  but only if the relevant export is complete.
- A blocked dimension or dimension value is a separate restriction.
- Mirrored matrix cells describe the same pair; conflicting mirrored exports
  require clarification. Missing rows in a partial export prove nothing.

## Operational and historical boundaries

Before adding Code Mandatory/Same Code rules, identify affected automatic
postings and G/L accounts. Microsoft warns against those options on accounts used
by Post Inventory Cost to G/L. Adjust Exchange Rates behavior also requires
version-specific review of dimension posting options; do not promise one rule
works for every batch job or release.

Changes to defaults do not rewrite dimension sets on all existing documents or
posted entries. Inspect open documents separately. Historical G/L dimension
correction is a different controlled process and does not change subledger
dimensions for the transaction; cost accounting and analysis views also need
impact assessment. Do not execute corrections as part of policy design.

## Official behavior references

- [Work with dimensions](https://learn.microsoft.com/en-us/dynamics365/business-central/finance-dimensions):
  global/shortcut slots, default priorities, header behavior, combinations, and
  dimension-change considerations.
- [Set up default dimensions](https://learn.microsoft.com/en-us/training/modules/dimensions-dynamics-365-business-central/4-default):
  Value Posting options, allowed values, and periodic-posting cautions.
- [Set up default dimension priorities](https://learn.microsoft.com/en-us/training/modules/dimensions-dynamics-365-business-central/6-priorities):
  source-specific selection, entry order, and value-posting conflicts.
- [Troubleshoot and correct dimensions](https://learn.microsoft.com/en-us/dynamics365/business-central/finance-troubleshooting-correcting-dimensions):
  blank Same Code, posting restrictions, and limits of historical G/L corrections.

These are standard-behavior references, not proof of a tenant result. Cite
applicability limits and request confirmation for unsupported versions,
localizations, extensions, or inaccessible documentation.
