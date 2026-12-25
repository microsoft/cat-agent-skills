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
- Required Bundle Product rows are skipped (unless they are a write-in or a return), because [the bundle line carries the price](https://learn.microsoft.com/dynamics365/sales/pricing-product-bundles).
- "(Base)" columns are ignored.

**Any other spreadsheet** is read the same way as Dynamics, so it needs a quotes file or `--no-quote-discount`.

**Salesforce** ([quote line item](https://developer.salesforce.com/docs/platform/object-reference/references/standard-objects/object-quotelineitem.html), [quote](https://developer.salesforce.com/docs/platform/object-reference/references/standard-objects/object-quote.html)), only with `--salesforce`

- Discount on a line is a percent off **Sales Price**, not List Price.
- Discount on the quote only restates the line discounts, so it is never applied again.

## When a quote is "not checked"

- A quantity, price or list price is blank, zero or not a number. A free line (price and total zero) is fine if it has a
  list price.
- A discount cell is blank and no CRM total proves that it is zero.
- The lines don't add up to the CRM's own line total or quote total, for example because lines are missing.
- The price list has no match, or several different matches. Product codes are compared when both files have them;
  the name is used only when one side has no code. Currency, unit and price list must each be stated in both files, or
  in neither. A bare "$" in one file does not match USD or CAD in the other.
- The quote is in the quotes file but none of its lines are in the lines file, even if its row holds only the number.
- A line holds only the quote number, or its two CRM totals disagree.
- The percent column holds an amount of money.
- Write-in products, also when they have a list price or stand on a bundle row.
- Credits and returns: a negative quantity or price, written as `-80`, `80-` or `(80)`.
- The same line exported twice.
- A line discount or quote discount over 100%, or larger than the amount it comes off.
- Two currencies on one quote. The Currency column, codes and signs in the amounts, and the text in Excel number formats
  must all agree. "$" fits any dollar or peso, "¥" yen or yuan, and "kr" any krone or krona.
- Several quotes or revisions share the name used to match the files.
- A discount of 1 or less without a "%" sign, when no CRM total shows whether 0.15 means 0.15% or 15%.

Every quote in either file is listed as checked or not checked. Total rows, and single cells below a blank or total row
(report footers), are not quotes; the notes list them.

## Decimal point or comma

The mark is taken only from cells that are numbers under one reading and not the other, such as `1,250.00` or `99.5`. If a file has none, these
decide: a line that matches its CRM total under one reading only, a column that mixes `1,250` with `950`, or the other
files of the export. If nothing settles it, the script stops and asks.

## Limits and rounding

- "Rep" as a limit name means the rep needs nobody's approval up to that percent.
- A limit is "up to and including". The comparison uses exact fractions, so 20.004% is over a 20% limit even though
  it is shown as 20.00%.
- Rounding explains at most half a cent per line, both here and against a limit. For currencies without cents, such as
  JPY, it is half a unit, and the file must state the currency. Anything larger is "not checked".
- Within that margin the CRM's own total is the one that is reported and compared with the limits.
- Totals exported in whole dollars or euros don't match when cents were dropped. Export them with cents.
