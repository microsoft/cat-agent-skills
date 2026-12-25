# Quote Discount Check

The discount field on a quote rarely shows the whole discount. A rep can lower the unit price below list, take
something off the line, and take something more off the quote. This skill measures each quote against list price and
tells you who needs to approve it under your own limits.

**Example.** 50 licences with a list price of 100.00:

| Step | Amount |
|---|---|
| List: 50 × 100.00 | 5,000.00 |
| Unit price lowered to 80.00 | 4,000.00 |
| Manual discount of 200.00 on the line | 3,800.00 |
| 5% off the whole quote | **3,610.00** |

The discount fields add up to 9.75%, which a manager could approve at a 10% limit. The real discount is
1 − 3,610 ÷ 5,000 = **27.8%**, which needs the VP.

## How to use it

Attach your quote lines export and ask, for example:

- *"Which open quotes need director approval? Managers can approve 10%, directors 20%, VPs 30%."*
- *"What discount did we really give on these quotes?"*

**Dynamics 365 Sales:** export the Quote Products and the Quotes. Add the Price List Items if reps can override
prices. **Salesforce:** a quote line item report with details, including List Price and Sales Price, is enough. The
exact columns are listed in the instructions. Any spreadsheet with a list price, a quoted price and a quantity per
line works too, once its column names are mapped.

To try it without your own data, use the invented files in `assets/`: `sample-quote-lines.csv`, `sample-quotes.csv`
and `sample-price-list.csv` (Dynamics layout), or `sample-salesforce-quote-lines.csv`.

## Good to know

- **It would rather say "not checked" than guess.** A blank list price, a write-in product, or lines that don't add up
  to the CRM's total are listed with the reason.
- **It doesn't know who approved what.** It says which approver the discount calls for, not whether approval was given.
- **It compares with the list price in your export.** If your price list is already a discounted partner list, the
  discount is measured from there.
- **It doesn't cover** free months, contract length, payment terms, margin, tax or exchange rates. One-off and recurring
  lines count together. Currencies are never added up.
- **Custom pricing:** if your CRM calculates prices with its own plug-in or a CPQ package, quotes that don't add up the
  standard way are reported as not checked.

Python 3.8 or later. CSV needs nothing else; `.xlsx` files need `openpyxl`. Runs offline and changes nothing in the CRM.
