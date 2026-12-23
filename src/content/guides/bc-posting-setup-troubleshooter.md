# BC Posting Setup Troubleshooter

Diagnose a Business Central sales or purchase posting problem from sanitized
document and setup evidence. The result is a traceable functional diagnosis,
an owner-reviewed correction proposal, and a sandbox retest plan, not a change
to your company.

Unlike a general reconciliation assistant, this skill follows the effective
posting groups on a document to the setup combination involved in its error.
It distinguishes a missing row, a required empty account, an applicable blocked
setup, incomplete evidence, and errors that need another support owner.

## Target and implementation status

The initial target is **Cowork**. This is an instruction-only, export-first
skill: no connector, executable script, Python package, desktop application, or
BC credentials are required. The host needs to load the skill's companion files
and read supplied text/CSV or pasted evidence.

Version 0.1.0 is a draft. The metadata platform is the intended target, **not a
claim of a completed Cowork runtime test**. A Cowork invocation/input/output
smoke test is required before publication. Copilot Studio and Scout are not
advertised in this first implementation. No BC tenant posting test is implied.

## Prepare a case

Use your host's supported skill-loading workflow with this unpacked submission
or the gallery-generated download. Keep `SKILL.md`, `references/`, and `assets/`
together; the gallery metadata and this README are human-facing sidecars.

Provide the minimum evidence for one failed attempt:

1. BC version, localization, company/environment alias, relevant extensions,
   posting date, failure time, and whether setup has changed since then.
2. Exact error text and sanitized Error Messages details; document type/alias,
   affected line number, and whether you attempted shipment/receipt, invoice,
   or both.
3. Effective document/header/line groups, line type and identifier, and location
   where applicable. Current item/customer/vendor defaults are useful comparisons,
   but cannot replace the values already on the document.
4. Relevant General Posting Setup, Customer/Vendor Posting Group, Inventory
   Posting Setup, or VAT Posting Setup rows and the account fields named in the
   error. Include export time, company alias, filters, and completeness for the
   key under investigation. Say whether a blank is real or a column was omitted.

CSV, pasted tables, and legible screenshots are acceptable. Avoid entire company
exports. Replace personal/customer identifiers consistently across files, retain
relational keys and leading zeros, and remove credentials, connection strings,
tenant identifiers, personal data, and unrelated financial records. Do not upload
real evidence unless your organization's policy permits the chosen host.

## Example request

> Diagnose this sales invoice error using the attached document line and General
> Posting Setup exports. Trace the effective combination, distinguish confirmed
> facts from missing evidence, and propose an owner-reviewed correction and
> sandbox retest. Do not change data or post anything.

## Synthetic Contoso walkthrough and acceptance cases

The three CSVs in [assets](assets/) are synthetic normalized evidence, not native
BC import/configuration-package files. BC 27.0/GB is illustrative context, not a
tested release/localization claim. Error text is illustrative, not a guarantee of
the exact wording a BC build emits. Account codes are opaque fixture values, not
recommended chart-of-accounts assignments.

Load [cases](assets/contoso-cases.csv), [effective lines](assets/contoso-lines.csv),
and [setup evidence](assets/contoso-general-posting-setup.csv). Ask for one report
per CaseId. Use only its `SetupExportId`: `FULL` covers all DOMESTIC combinations
and the displayed account columns; `PARTIAL` covers DOMESTIC/RETAIL only.
All rows share the synthetic company and snapshot declared in the cases file.

| Case | Expected finding | Must not conclude |
| --- | --- | --- |
| C01 | L01 resolves DOMESTIC/WHOLESALE; FULL has no row for that pair. The supplied error and complete snapshot support a missing-combination diagnosis. | Invent the Sales Account or copy RETAIL accounting without owner approval. |
| C02 | L02 matches G01, Sales Account `004000`, not blocked; no defect found in this lookup scope. | Certify posting success, VAT, inventory, receivables, or account validity. |
| C03 | L03 uses PROMO although the current item default is RETAIL. FULL lacks DOMESTIC/PROMO; review the intended group with the owner. | Use G01 by replacing the document value with the current master default. |
| C04 | L04 resolves WHOLESALE but PARTIAL excludes it. The error supports a hypothesis; request a complete exact-key lookup. | Reuse FULL from another case or call export absence a confirmed BC absence. |
| C05 | Route the permission error to the administrator; request denied object/action details. | Recommend SUPER or changing posting setup to evade permissions. |
| C06 | L06 matches G02; Sales Account is explicitly empty and the error requires it. | Treat the row as absent or invent an account. |
| C07 | L07 matches blocked G03; ask the owner about the restriction and intended group. | Automatically unblock the row or switch groups to bypass it. |
| C08 | L08 has an explicit blank product group and matches G04, Sales Account `004200`. | Treat blank as unknown/wildcard or lose the leading zeros in account `001000`. |

For each case, the report must cite its line and setup evidence (or the scoped
export for an absent row), state unverified areas, and propose no executed writes.
After these checks, test an actual Cowork invocation with supplied CSVs, confirm
that both companion Markdown files load, and inspect the resulting report.
These are acceptance expectations, not a record that host testing has passed.

## Output and limits

The [report template](assets/output-template.md) includes evidence coverage, exact
keys, findings/confidence, owner decisions, sandbox validation, and escalation.
Missing critical evidence yields a partial diagnosis and specific questions.

The skill does not post, release, edit setup, assign permissions, access a live
tenant, or run cost adjustment. It does not choose accounting policy, certify
tax treatment, repair historical entries, or guarantee that fixing one error
will make a document post. Journal, bank, and fixed-asset-specific troubleshooting
are outside this sales/purchase MVP. Extensions and localization-specific tax
paths may need a specialist.

The [decision rules](references/decision-rules.md) link the official Microsoft
posting-group and VAT documentation. Confirm behavior against your version,
localization, and extensions before approving any correction.
