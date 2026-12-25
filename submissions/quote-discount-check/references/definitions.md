# How each number is defined

| Term | Definition |
|---|---|
| List | List price per unit × quantity, summed over the quote's lines |
| Net | What the customer pays before tax and freight, after every discount |
| Given away | List − net |
| Real discount | 1 − net ÷ list |
| Entered discount | 1 − net ÷ (quoted unit price × quantity): what the discount fields add up to when a price cut below list is ignored |
| Price cut | List − quoted unit price × quantity. Negative when the price was raised above list |
| Volume, Line, Quote-level | Amounts taken off after that. Price cut + volume + line + quote-level = list − net |
| Deepest line | The line with the largest real discount, after its share of any quote-level discount |

Discounts are applied one after the other, never added: 20% then 10% is 28%.

## How CRM fields are read

**Dynamics 365 Sales** ([quote product](https://learn.microsoft.com/dynamics365/developer/reference/entities/quotedetail), [quote](https://learn.microsoft.com/dynamics365/developer/reference/entities/quote))

- Volume Discount is an amount **per unit**. Manual Discount is an amount for the **whole line**.
- Net line = (Price Per Unit − Volume Discount) × Quantity − Manual Discount. Extended Amount also includes Tax, so
  tax is taken out before the two are compared.
- Quote Discount (%) applies to the sum of the lines after line discounts. Quote Discount Amount comes off as well. When a quote
  has both, the result is accepted only if it matches Total Pre-Freight Amount.
- Price Overridden = Use Default: Price Per Unit is the list price. Override Price: the list price comes from the
  price list items file, matched on product, unit, price list and currency.
- Required Bundle Product rows are skipped, because [the bundle line carries the price](https://learn.microsoft.com/dynamics365/sales/pricing-product-bundles).
- "(Base)" columns are ignored.

**Salesforce** ([quote line item](https://developer.salesforce.com/docs/platform/object-reference/references/standard-objects/object-quotelineitem.html), [quote](https://developer.salesforce.com/docs/platform/object-reference/references/standard-objects/object-quote.html))

- Discount on a line is a percent off **Sales Price**, not List Price.
- Discount on the quote only restates the line discounts, so it is never applied again.

## When a quote is "not checked"

- A quantity, price or list price is blank, or not a number.
- A discount cell is blank and no CRM total proves that it is zero.
- The lines don't add up to the CRM's own line total or quote total, for example because lines are missing.
- The price list has no match, or several different matches. Product codes are compared when both files have them;
  the name is used only when one side has no code. The currency must be stated in both files, or in neither.
- The quote is in the quotes file but none of its lines are in the lines file.
- Write-in products, credits and returns, or the same line exported twice.
- Two currencies on one quote. The Currency column, codes and signs in the amounts, and Excel currency formats must
  all agree. "$" fits any dollar or peso.
- Several quotes or revisions share the name used to match the files.

## Decimal point or comma

The mark is taken from numbers that can only be read one way, such as `1,250.00` or `99.5`. If a file has none, these
decide: a line that matches its CRM total under one reading only, a column that mixes `1,250` with `950`, or the other
files of the export. If nothing settles it, the script stops and asks.

## Limits and rounding

- "Rep" as a limit name means the rep needs nobody's approval up to that percent.
- A limit is "up to and including". The comparison uses exact fractions, so 20.004% is over a 20% limit even though
  it is shown as 20.00%. A difference of one cent or less is treated as rounding.
- CRM totals may differ from the calculated ones by two cents, or one cent per line on long quotes. If the CRM total
  has no cents, up to one whole unit per line is allowed, but never more than 0.1% of the total.
