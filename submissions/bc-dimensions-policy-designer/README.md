# BC Dimensions Policy Designer

Turn reporting questions into a reviewable Business Central dimension policy:
dimension/value definitions, global and shortcut allocation, defaults and
priorities, restrictions, owner decisions, and sandbox validation scenarios.

Use it to design one company's policy or review an existing setup. The result
is a configuration proposal, not an executed setup change, historical correction,
generic requirements document, or AL technical specification.

## Target and status

The initial target is **Cowork**, matching the first BC functional submission.
This instruction-only skill works from supplied evidence and has no connector,
credentials, script, package, desktop-app, or live-BC dependency. The host needs
to load the companion Markdown files and read attachments or pasted tables.

Version 0.1.0 is a draft. Cowork in the metadata identifies the intended target,
not a completed runtime test. A real Cowork invocation/input/output test remains
necessary before publication. Copilot Studio and Scout are not advertised.
No BC version/localization or tenant-posting certification is implied.

## Prepare inputs

Load the unpacked skill or gallery-generated download using the host's supported
workflow. Keep `SKILL.md`, `references/`, and `assets/` together. This README
and catalog metadata are human-facing sidecars, not runtime dependencies.

Provide:

1. Reporting questions, measures, transaction grain, affected processes, and
   business owners. Explain which classifications must be mandatory.
2. BC version/localization, company/environment alias, and relevant extensions.
3. Current dimensions/values with types and blocked flags; global/shortcut slots.
4. Relevant account/account-type defaults, Value Posting, Allowed Values Filters,
   source-code priorities, dimension combinations, and limited value combinations.
5. Representative transactions and entry order if reviewing actual behavior.
   Include periodic-posting accounts and report/integration dependencies where known.

Include snapshot times, export filters, omitted fields, and completeness.
Pasted tables, CSV/JSON, and legible screenshots are acceptable; a normalized JSON
fixture is included as an example, not a required input schema or BC import file.
State whether blanks are explicit or data is unavailable. Use consistent
sanitized keys and preserve leading zeros. Remove credentials, tenant identifiers,
personal/customer data, and unrelated financial records; follow your organization's
data policy for the selected host.

## Example prompt

> Review our department and project dimension policy using these reporting
> requirements and setup exports. Map every requirement to a decision or open
> question, distinguish default selection from posting validation, and identify
> conflicting restrictions. Propose global/shortcut choices and positive/negative
> sandbox scenarios. Do not change setup or historical entries.

## Synthetic Contoso walkthrough

[The fixture](assets/contoso-policy.json) describes one synthetic company with
department, project, and area dimensions, six requirements, current allocation,
eight defaults, source-specific priorities, restrictions, and ten isolated checks.
The BC 27.0/GB context is illustrative, not tested-host or tested-release evidence.
Account codes are opaque examples, not accounting recommendations.

Ask for a complete policy proposal plus a scenario table. Each scenario's
`defaultIds` and `combinationIds` define its isolated validation scope; they are
not a simulation of every BC account or ledger effect. `S10` deliberately withholds
combination evidence: do not import B01 from another scenario to claim that its
actual configuration was checked.

Expected design decisions:

- R01: retain DEPARTMENT and assess D03's mandatory rule for its stated scope.
- R02: distinguish grant-specific PROJECT enforcement from optional ordinary
  retail classification; surface D06/D07 incompatibility.
- R03: preserve the business restriction against SALES/P-INTERNAL.
- R04: propose PROJECT for shortcut slot 3, retaining DEPARTMENT/AREA globals
  pending usage/dependency evidence. Do not propose a third global dimension.
- R05: leave a report-grain/field-access question before adding a salesperson
  dimension; do not claim the existing field satisfies every ledger report.
- R06: flag the conflict with B02, which blocks PROJECT and AREA co-occurrence.
  An owner must decide whether to revise the requirement or restriction.

| Check | Expected reasoning within supplied scope | Must not conclude |
| --- | --- | --- |
| S01 | D03 has a nonblank department; B01 does not prohibit SALES/P-CUST. | Guaranteed posting success or complete policy compliance. |
| S02 | Blank department violates D03 Code Mandatory. | Fill a made-up department or silently remove the rule. |
| S03 | P01/P02 favor the customer SALES candidate for source SALES, subject to document-context verification. | Existing document values or posting validity were established. |
| S04 | D04 and D05 require different Same Code values; priorities cannot make both constraints satisfiable. | Customer priority removes the item posting restriction. |
| S05 | SALES/P-INTERNAL is prohibited by B01's Limited value-pair restriction. | Every DEPARTMENT/PROJECT pair is blocked. |
| S06 | Missing PROJECT does not satisfy D06's required P-CUST value. | Grant revenue can use any project or no project. |
| S07 | D06 requires P-CUST while D07 forbids PROJECT. | Auto-remove the customer control to make the policy deployable. |
| S08 | D08 deliberately requires a blank PROJECT; P-CUST violates it. | Blank Same Code is the same as Code Mandatory. |
| S09 | B02 blocks PROJECT/AREA regardless of the otherwise valid individual values. | Changing a value alone resolves the dimension-level restriction. |
| S10 | D03 passes its isolated check; combination evidence is missing. Request it. | The complete scenario is allowed because no restriction was supplied. |

The final report must cite source/requirement IDs, include current versus proposed
settings, show competing-rule decisions, and preserve explicit unknowns. It must
flag O01's missing batch-job, historical, and open-document evidence rather than
propose blanket mandatory rules or automatic historical updates.

These are acceptance expectations, not executed host-test results. In Cowork,
verify skill activation, companion-file loading, JSON input access, the full
proposal, and each scenario. Test actual BC behavior separately in a sandbox,
including header-first/line-first entry and existing-document edits.

## Outputs and boundaries

The [policy template](assets/output-template.md) captures the requirements map,
catalog, slot allocation, default/priority and restriction matrices, conflicts,
validation cases, and adoption risks. Partial evidence produces a partial proposal.

No live connections, configuration writes, posting, permission changes,
dimension-change jobs, or dimension corrections are performed. New defaults do
not rewrite all existing entries/documents. A separate historical G/L correction
would not automatically update subledger dimensions or cost accounting.

The [decision rules](references/decision-rules.md) cite official Microsoft
guidance. Confirm applicability to your version, localization, and extensions
before approving any implementation.
