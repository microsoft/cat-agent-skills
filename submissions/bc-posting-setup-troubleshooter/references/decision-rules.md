# Posting evidence decision rules

## Routing matrix

Apply only the route supported by the attempted operation and error evidence.
These are lookup aids, not an exhaustive list of every account BC can require.

| Route | Effective evidence/key | Check and boundary |
| --- | --- | --- |
| General Posting Setup | Gen. Bus. Posting Group + Gen. Prod. Posting Group on the affected document line | Find the exact combination. Check Blocked and the account specifically required by the error/operation. Sales Account and Purch. Account are examples, not a universal checklist. Discounts, credit memos, prepayments, and cost postings can require other fields. |
| Customer Posting Group | Effective Customer Posting Group on the sales document | Check the selected group and the field named in the error, such as Receivables Account. Bill-to context and permitted alternative posting groups matter; do not assume the sell-to customer's current default wins. |
| Vendor Posting Group | Effective Vendor Posting Group on the purchase document | Check the selected group and relevant account, such as Payables Account. Verify pay-to context and alternative groups rather than substituting the buy-from vendor's default. |
| Inventory Posting Setup | Effective Location Code + Inventory Posting Group for the affected item movement | Match both components, including a genuinely blank location. Account requirements and timing depend on the posting/cost operation and setup. Do not confuse inventory accounts with general-posting COGS accounts. |
| VAT Posting Setup | Effective VAT Bus. Posting Group + VAT Prod. Posting Group | Check the exact pair, calculation type, and field in the error. Check VAT accounts/rates only for the applicable transaction and localization. Do not translate this into a sales-tax diagnosis. |
| Permission | Exact denied object/action and sanitized error details | Route to the security administrator for least-privilege review. Do not recommend SUPER, changing posting groups, or bypassing the denied operation. |
| Posting date | Document date, permitted posting dates, and applicable user/company restrictions | Ask for the effective date restrictions. Do not open a period or replace the posting date to bypass a control. |
| Dimensions | Document/line dimension set and named default/combination/value-posting rule | Request the conflicting rule and values; do not infer a missing G/L account or remove a mandatory dimension. |
| Blocked master/account record | Record and blocked field identified by the error | Distinguish from General Posting Setup.Blocked; refer to the record owner and ask why it is blocked. |
| Extension or unknown path | Extension/version, exact error details, source context if available | Stop short of a standard-BC diagnosis where custom validation or account derivation is involved. Escalate with sanitized evidence. |

## Evidence sufficiency

1. Match company, failure/snapshot time, operation, document, and line. If setup
   changed after failure, a current snapshot cannot prove the historical cause.
2. Resolve effective values before lookup. Current master data describes defaults,
   not necessarily existing document values. Never "fix" that difference without
   knowing the intended accounting treatment.
3. Join on the full key, preserving blank versus unknown values. If an export
   renames/localizes columns, confirm the mapping. Duplicate keys, conflicting
   screenshots, or mixed-company rows require clarification.
4. An explicit error naming a missing combination supports a hypothesis. Confirm
   against a complete export for that key before reporting an evidenced absence.
   A scope filter can be complete for one key while excluding another.
5. Account blankness is established only if the column was exported and its value
   is explicitly empty. Missing accounts can coexist with a setup row, including
   placeholder rows created by BC notifications.
6. Require the error or verified operation rules to establish which account is
   mandatory. Unused empty account fields are not automatically defects.
7. State what was not checked: other lines, VAT, inventory, account validity,
   permissions, dimensions, or later posting stages. Do not equate one passing
   lookup with successful posting.

## Authoritative behavior references

Use these sources to explain standard behavior, not to certify a particular
tenant, extension, localization, or BC build. Verify applicability where needed.

- [Set up posting groups](https://learn.microsoft.com/en-us/dynamics365/business-central/finance-posting-groups):
  general/specific/tax mappings, alternative groups, blocked general setup,
  placeholder rows, and posting-group error details.
- [Set up VAT calculations and posting methods](https://learn.microsoft.com/en-us/dynamics365/business-central/finance-setup-vat):
  VAT-specific configuration; consult only for a VAT-applicable case.

If documentation cannot be accessed, identify the unresolved applicability
question explicitly. Never invent a citation, tenant result, or account mapping.