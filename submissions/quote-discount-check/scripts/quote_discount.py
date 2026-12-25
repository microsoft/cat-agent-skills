#!/usr/bin/env python3
"""Work out the real discount from list price on every quote in a CRM export.

Standard library only for CSV. Reading .xlsx needs openpyxl. Nothing is written
except the optional --json file. Exit code 2 means the input needs attention.
"""
import argparse
import csv
import io
import json
import re
import sys
from decimal import Decimal, InvalidOperation
from fractions import Fraction
from pathlib import Path

CENT = Fraction(1, 100)

# Exact header names (lower case). "(Base)" columns are deliberately absent.
FIELDS = {
    "lines": {
        "quote_id": ["quote id", "quote number"],
        "quote_name": ["quote", "quote name"],
        "revision": ["revision id"],
        "line_id": ["(do not modify) quote product", "quote line item id", "line item id"],
        "product": ["existing product", "product name", "product"],
        "code": ["product number", "product code", "product id"],
        "write_in": ["write-in product"],
        "select": ["select product"],
        "type": ["product type"],
        "unit": ["unit"],
        "qty": ["quantity"],
        "list": ["list price"],
        "price": ["price per unit", "sales price", "unit price"],
        "overridden": ["price overridden", "pricing"],
        "volume": ["volume discount"],
        "manual": ["manual discount"],
        "pct": ["discount", "discount (%)", "discount %", "line discount", "line item discount"],
        "tax": ["tax"],
        "extended": ["extended amount"],
        "total": ["total price"],
        "currency": ["currency", "sales price currency", "currency iso code"],
    },
    "quotes": {
        "quote_id": ["quote id", "quote number"],
        "quote_name": ["name", "quote name"],
        "revision": ["revision id"],
        "pct": ["quote discount (%)"],
        "amount": ["quote discount amount"],
        "net": ["total pre-freight amount", "total price"],
        "price_list": ["price list"],
        "currency": ["currency", "total price currency", "currency iso code"],
        "status": ["status"],
    },
    "prices": {
        "product": ["product", "product name"],
        "code": ["product number", "product code", "product id"],
        "unit": ["unit"],
        "amount": ["amount", "list price"],
        "price_list": ["price list", "price book name"],
        "currency": ["currency", "list price currency", "currency iso code"],
    },
}
NEEDED = {
    "lines": [("quote_id", "quote_name"), ("qty",), ("price",)],
    "quotes": [("quote_id", "quote_name"), ("pct", "amount", "net")],
    "prices": [("product", "code"), ("amount",)],
}
NUMERIC = {
    "lines": {"qty", "list", "price", "volume", "manual", "pct", "tax", "extended", "total"},
    "quotes": {"pct", "amount", "net"},
    "prices": {"amount"},
}
SHOWN_ROWS = 50
SYMBOLS = {"€": "EUR", "£": "GBP", "₹": "INR", "$": "$", "¥": "¥"}
SHARED = {"$": {"USD", "CAD", "AUD", "NZD", "SGD", "HKD", "TWD", "MXN", "ARS", "CLP", "COP"},
          "¥": {"JPY", "CNY"}}  # signs that several currencies use
NAMES = {"us dollar": "USD", "euro": "EUR", "pound sterling": "GBP", "british pound": "GBP", "indian rupee": "INR",
         "canadian dollar": "CAD", "australian dollar": "AUD", "new zealand dollar": "NZD", "singapore dollar": "SGD",
         "hong kong dollar": "HKD", "mexican peso": "MXN", "japanese yen": "JPY", "yen": "JPY", "chinese yuan": "CNY",
         "swiss franc": "CHF", "swedish krona": "SEK", "norwegian krone": "NOK", "danish krone": "DKK",
         "polish zloty": "PLN", "brazilian real": "BRL", "south african rand": "ZAR"}
TOTAL_ROW = re.compile(r"(grand |sub ?)?totals?\s*:?\s*(\(.*\))?")


class InputProblem(Exception):
    pass


def text(value):
    return "" if value is None else re.sub(r"\s+", " ", str(value)).strip()


def key(value):
    return text(value).casefold()


# ---------------------------------------------------------------- reading files

def sheets(path):
    """Yield (label, rows, delimiter). A .csv is tried with each delimiter."""
    suffix = path.suffix.lower()
    if suffix in (".xlsx", ".xlsm"):
        try:
            import openpyxl
        except ImportError:
            raise InputProblem("Reading .xlsx needs openpyxl. Install it, or save the sheet as CSV.")
        book = openpyxl.load_workbook(path, data_only=True)
        for sheet in book.worksheets:
            rows = []
            for row in sheet.iter_rows():
                cells = []
                for cell in row:
                    value = cell.value
                    if isinstance(value, (int, float)) and not isinstance(value, bool):
                        # A percent-formatted 0.15 is 15%.
                        percent = "%" in (cell.number_format or "")
                        number = Decimal(repr(value)) * (100 if percent else 1)
                        value = format(number, "f") + ("%" if percent else "")
                        # "\0" marks a real number (no decimal-mark guess) and carries the format's currency.
                        style = re.sub(r"\[\$-[^\]]*\]", "", cell.number_format or "")
                        sign = re.search(r"\[\$([A-Z]{3})\b", style)
                        sign = sign or re.search("[€£₹¥$]", style.replace("[$", "["))
                        value = "\0" + value + "\0" + (sign[sign.lastindex or 0] if sign else "")
                    cells.append(value)
                rows.append(cells)
            yield f"{path.name} [{sheet.title}]", rows, None
        return
    if suffix not in (".csv", ".txt", ".tsv"):
        raise InputProblem(f"{path.name}: save it as .xlsx or .csv first.")
    raw = path.read_bytes()
    if raw[:2] in (b"\xff\xfe", b"\xfe\xff"):
        body = raw.decode("utf-16")
    else:
        try:
            body = raw.decode("utf-8-sig")
        except UnicodeDecodeError:
            body = raw.decode("cp1252", errors="replace")
    for delimiter in (",", ";", "\t"):
        yield path.name, list(csv.reader(io.StringIO(body, newline=""), delimiter=delimiter)), delimiter


def load(path, kind, overrides):
    """Find the header row and return the table as a list of dicts of raw text."""
    path = Path(path)
    if not path.is_file():
        raise InputProblem(f"File not found: {path}")
    aliases = {f: list(names) for f, names in FIELDS[kind].items()}
    for field, header in overrides.items():
        if field not in aliases:
            raise InputProblem(f"--column {kind}.{field}: use one of {', '.join(aliases)}")
        aliases[field] = [key(header)]
    best = None
    for label, rows, delimiter in sheets(path):
        for number, row in enumerate(rows[:30]):
            # A column taken from the parent quote may be labelled "Quote ID (Quote) (Quote)".
            names = [re.sub(r"( \(quote\))+$", "", key(c)) for c in row]
            found = {}
            for field, options in aliases.items():
                hit = next((o for o in options if o in names), None)
                if hit:
                    found[field] = names.index(hit)
            if all(any(f in found for f in group) for group in NEEDED[kind]):
                if best is None or len(found) > len(best["found"]):
                    best = {"label": label, "rows": rows, "at": number, "found": found,
                            "names": names, "delimiter": delimiter}
    if best is None:
        wanted = "; ".join(" or ".join(aliases[f][0] for f in group) for group in NEEDED[kind])
        raise InputProblem(f"{path.name}: no header row with the columns a {kind} file needs ({wanted}). "
                           f"Map a differently named column with --column {kind}.FIELD=\"Header\".")
    for index in best["found"].values():
        if best["names"].count(best["names"][index]) > 1:
            raise InputProblem(f"{path.name}: the column '{best['names'][index]}' appears twice. "
                               "Rename or remove one so the right one is used.")
    unused = [n for i, n in enumerate(best["names"])
              if i not in best["found"].values() and "discount" in n and "(base)" not in n]
    records, single = [], 0
    for offset, row in enumerate(best["rows"][best["at"] + 1:], best["at"] + 2):
        filled = sum(1 for c in row if text(c))
        if filled <= 1:  # blank rows and one-cell report footers
            single += filled
            continue
        record = {f: text(row[i]) if i < len(row) else "" for f, i in best["found"].items()}
        for field in set(record) - NUMERIC[kind]:
            record[field] = record[field].lstrip("\0").split("\0")[0]
        record["_row"] = offset
        records.append(record)
    return {"label": best["label"], "delimiter": best["delimiter"], "records": records, "unused": unused,
            "single": single,
            "fields": set(best["found"]), "headers": {best["names"][i] for i in best["found"].values()}}


# ------------------------------------------------------------- reading numbers

def split_money(raw):
    """Return (digits with marks, negative?, percent?, currency hint)."""
    if raw.startswith("\0"):
        digits, sign = raw[1:].split("\0")
        return digits.strip("-%"), digits.startswith("-"), "%" in digits, SYMBOLS.get(sign, sign)
    value = raw.replace("\u00a0", " ").replace("\u202f", " ").replace("\u2212", "-").strip()
    hint = next((code for sign, code in SYMBOLS.items() if sign in value), "")
    code = re.search(r"^([A-Z]{3})(?![A-Za-z])|(?<![A-Za-z])([A-Z]{3})$", value)
    if code:
        hint = code.group(1) or code.group(2)
        value = value.replace(hint, "", 1)
    percent = "%" in value
    value = re.sub(r"[€£₹$¥%\s']", "", value)
    negative = value.startswith("-") or (value.startswith("(") and value.endswith(")"))
    return value.strip("-()"), negative, percent, hint


def decimal_mark(tables):
    """Decide per file whether '.' or ',' is the decimal mark. Ask when nothing shows it."""
    marks, unclear = {}, {}
    for kind, table in tables.items():
        seen, grouped = set(), set()
        for field in sorted(NUMERIC[kind] & table["fields"]):
            values = [split_money(r[field])[0] for r in table["records"] if not r[field].startswith("\0")]
            short = any(re.fullmatch(r"\d{1,3}", v) and int(v) for v in values)
            for digits in values:
                commas, dots = digits.count(","), digits.count(".")
                if commas and dots:
                    seen.add("," if digits.rfind(",") > digits.rfind(".") else ".")
                elif commas > 1 or dots > 1:
                    seen.add("." if commas else ",")
                elif commas or dots:
                    mark, other = (",", ".") if commas else (".", ",")
                    whole, rest = digits.split(mark)
                    if len(rest) != 3 or whole in ("", "0") or len(whole) > 3 or field == "pct":
                        seen.add(mark)  # as a thousands mark this is malformed, or over 100%
                    else:
                        unclear.setdefault(kind, digits)
                        # "1,250" beside "950" is not a column with three fixed decimals.
                        if short and rest.endswith("0"):
                            grouped.add(other)
        if len(seen) > 1:
            raise InputProblem(f"{table['label']}: some numbers use a decimal comma and others a decimal "
                               "point. Say which is right with --decimal comma or --decimal point.")
        if not seen and kind in unclear:
            seen = grouped | {m for r in table["records"] if kind == "lines" for m in only_mark(r)}
        if len(seen) == 1:
            marks[kind] = seen.pop()
    known = set(marks.values())
    for kind in tables:
        if kind not in marks and kind in unclear and len(known) != 1:  # one export, one number format
            raise InputProblem(f"{tables[kind]['label']}: '{unclear[kind]}' could be thousands or three decimals, "
                               "and nothing else in the files settles it. Ask, then use --decimal comma or "
                               "--decimal point.")
        marks.setdefault(kind, next(iter(known)) if len(known) == 1 else ".")
    return marks


def only_mark(line):
    """The decimal mark, if just one of the two makes the line match the CRM's own total."""
    fits = []
    for mark in ".,":
        try:
            values = read_line(line, mark)
        except NotChecked:
            continue
        if values["stated"] is not None and agrees(values["net"], values["stated"]):
            fits.append(mark)
    return fits if len(fits) == 1 else []


def number(raw, mark):
    """Fraction, None for blank, or 'bad' when the cell is not a number."""
    if raw.startswith("\0"):
        return Fraction(Decimal(raw[1:].split("\0")[0].rstrip("%")))
    if raw in ("", "-", "--"):
        return None
    digits, negative, _, _ = split_money(raw)
    group = "," if mark == "." else "."
    if group in digits and not re.match(r"^\d{1,3}(%s\d{2,3})*%s\d{3}(%s\d*)?$"
                                        % ((re.escape(group),) * 2 + (re.escape(mark),)), digits):
        return "bad"
    try:
        value = Fraction(Decimal(digits.replace(group, "").replace(mark, ".")))
    except (InvalidOperation, ValueError, OverflowError):
        return "bad"
    return -value if negative else value


# -------------------------------------------------------------------- the check

class NotChecked(Exception):
    pass


def required(value, what):
    if value is None:
        raise NotChecked(f"{what} is blank")
    if value == "bad":
        raise NotChecked(f"{what} is not a number")
    return value


def optional(value, what):
    if value == "bad":
        raise NotChecked(f"{what} is not a number")
    if value is not None and value < 0:
        raise NotChecked(f"{what} is negative")
    return value


def agrees(calculated, stated, rows=1):
    """Allow for rounding: cents, or whole units when the CRM total has no cents."""
    allowed = max(2 * CENT, CENT * rows)
    if stated.denominator == 1:
        allowed = max(allowed, min(Fraction(rows), abs(stated) / 1000))
    return abs(calculated - stated) <= allowed


def code(currency):
    return NAMES.get(key(currency), key(currency).upper())


def currencies(records, fields):
    """Every currency stated in the currency columns, then in the amounts themselves."""
    found = [r["currency"] for r in records if r.get("currency")]
    return found + [hint for r in records for f in fields for hint in [split_money(r.get(f, ""))[3]] if hint]


def one_currency(found):
    """Reconcile names, codes and signs into one currency. None means they conflict."""
    codes = {code(c) for c in found}
    signs = codes & set(SHARED)
    firm = codes - signs
    if len(firm) > 1 or len(signs) > 1 or any(not firm <= SHARED[s] for s in signs):
        return None
    return next((c for c in found if code(c) in firm), found[0] if found else "")


def list_price(line, get, prices, context):
    """Return (list price per unit, where it came from)."""
    if get("list") is not None:
        return required(get("list"), "list price"), "list price column"
    if key(line.get("select")) == "write in" or (line.get("write_in") and not line.get("product")):
        raise NotChecked("write-in product, so there is no list price")
    if key(line.get("overridden")) in ("use default", "no", "false"):
        return required(get("price"), "price"), "price not overridden"
    if prices is None:
        raise NotChecked("list price is blank or was overridden; add the price list or price book export")
    matches = []
    for row in prices:
        # The name only counts when one side has no product code.
        field = "code" if line.get("code") and row.get("code") else "product"
        same = line.get(field) and key(line[field]) == key(row.get(field))
        clash = any(a and b and key(a) != key(b) for a, b in (
            (line.get("unit"), row.get("unit")), (context["price_list"], row.get("price_list"))))
        ours, theirs = context["currency"], row["_currency"]
        if None in (ours, theirs) or bool(ours) != bool(theirs) or one_currency([ours, theirs]) is None:
            clash = True  # also when only one side states its currency
        if same and not clash:
            matches.append(row["_amount"])
    if not matches:
        raise NotChecked("not found in the price list for this product, unit, currency and price list; "
                         "both files must state the currency, or neither")
    if len(set(matches)) > 1:
        raise NotChecked("several different list prices match; add price list, unit and currency columns")
    return required(matches[0], "price list amount"), "price list"


def read_line(line, mark):
    """Read the numbers on a line, its net, and the CRM's own total before tax."""
    def get(field):
        return number(line.get(field, ""), mark)

    qty = required(get("qty"), "quantity")
    price = required(get("price"), "price")
    if qty <= 0 or price < 0:
        raise NotChecked("zero or negative quantity or price (credit or return)")
    volume = optional(get("volume"), "volume discount")
    manual = optional(get("manual"), "manual discount")
    pct = optional(get("pct"), "line discount")
    if pct is not None and pct > 100:
        raise NotChecked("line discount is over 100%")

    after_volume = (price - (volume or 0)) * qty
    net = after_volume * (1 - Fraction(pct or 0) / 100) - (manual or 0)

    if get("total") is not None:
        stated = required(get("total"), "total price")
    elif get("extended") is not None:
        stated = required(get("extended"), "extended amount") - (optional(get("tax"), "tax") or 0)
    else:
        stated = None
    return {"get": get, "qty": qty, "price": price, "volume": volume, "manual": manual, "pct": pct,
            "after_volume": after_volume, "net": net, "stated": stated}


def check_line(line, mark, prices, context, salesforce):
    values = read_line(line, mark)
    get, qty, price, volume, manual, pct, after_volume, net, stated = values.values()
    # The CRM's own line total proves the columns were read the right way.
    if stated is not None:
        if not agrees(net, stated):
            raise NotChecked(f"line works out at {money(net)} but the CRM total before tax is {money(stated)}")
    else:
        # Without a CRM total, every discount column this CRM has must be filled in.
        entered = [pct] if salesforce else [volume, manual] if {"volume", "manual"} & set(line) else [pct]
        if None in entered:
            raise NotChecked("a discount is blank and there is no line total to confirm it is zero")
        if pct and pct < 1 and "%" not in line["pct"]:
            raise NotChecked("line discount could be a fraction or a percent, and no line total confirms it")
    if net < 0:
        raise NotChecked("line total is negative")

    unit_list, source = list_price(line, get, prices, context)
    if unit_list < 0 or (unit_list == 0 and price > 0):
        raise NotChecked("list price is zero or negative")
    return {"list": unit_list * qty, "quoted": price * qty, "net": net, "source": source,
            "volume": (volume or 0) * qty, "line": after_volume - net,
            "product": line.get("product") or line.get("code") or "", "row": line["_row"]}


def approver(list_total, net, limits):
    """Lowest limit that covers the discount. Limits are 'up to and including'."""
    if not limits or list_total - net <= CENT:
        return "none"
    for name, limit in limits:
        if net >= list_total * (1 - limit / 100) - CENT:
            return name
    return "above every limit"


def check_quote(lines, header, mark, header_mark, prices, limits, scope, salesforce):
    """header is None when there is no quote-level discount to read."""
    context = {"price_list": header.get("price_list", "") if header else ""}
    amounts = (NUMERIC["lines"] | NUMERIC["quotes"]) - {"qty", "pct"}
    found = currencies(lines + [header or {}], sorted(amounts))
    context["currency"] = one_currency(found)
    result = {"currency": context["currency"] or ""}
    done, problems = [], []
    result["bundle_rows"] = sum(key(l.get("type")) == "required bundle product" for l in lines)
    if context["currency"] is None:
        problems.append(f"more than one currency on the quote ({', '.join(sorted({cell(c) for c in found}))})")
    ids = [l["line_id"] for l in lines if l.get("line_id")]
    if len(ids) != len(set(ids)):
        problems.append("the same line appears twice in the export")
    for line in lines:
        if key(line.get("type")) == "required bundle product":
            continue  # Dynamics does not charge for these; the bundle line carries the price
        try:
            done.append(check_line(line, mark, prices, context, salesforce))
        except NotChecked as why:
            name = line.get("product") or line.get("write_in") or line.get("code") or "line"
            problems.append(f"row {line['_row']} ({name}): {why}")

    detail = sum((d["net"] for d in done), Fraction(0))
    off = Fraction(0)
    if not problems:
        try:
            if not done:
                raise NotChecked("no priced lines")
            if header is not None:
                stated = number(header.get("net", ""), header_mark)
                stated = None if stated is None else required(stated, "quote total")
                if not salesforce:  # Salesforce's quote Discount only restates the lines
                    pct = optional(number(header.get("pct", ""), header_mark), "quote discount (%)")
                    amount = optional(number(header.get("amount", ""), header_mark), "quote discount amount")
                    if stated is None and (pct is None or amount is None):
                        raise NotChecked("a quote-level discount is blank and there is no "
                                         "Total Pre-Freight Amount to confirm it is zero")
                    if stated is None and pct and amount:
                        raise NotChecked("the quote has a percent and an amount discount, and no Total "
                                         "Pre-Freight Amount to confirm how they combine")
                    off = detail * Fraction(pct or 0) / 100 + (amount or 0)
                if stated is not None and not agrees(detail - off, stated, len(done)):
                    raise NotChecked(f"lines and quote discount give {money(detail - off)} but the CRM total "
                                     f"before freight and tax is {money(stated)}; lines may be missing, or the "
                                     "CRM prices this quote in its own way")
            if off > detail:
                raise NotChecked("quote discount is larger than the lines")
        except NotChecked as why:
            problems.append(str(why))
    listed = sum((d["list"] for d in done), Fraction(0))
    if not problems and listed == 0:
        problems.append("list value is zero")
    if problems:
        result.update(checked=False, reasons=problems)
        return result

    net = detail - off
    quoted = sum((d["quoted"] for d in done), Fraction(0))
    share = 1 - off / detail if detail else Fraction(1)
    priced = [d for d in done if d["list"]]
    deepest = min(priced, key=lambda d: d["net"] * share / d["list"])
    result.update(
        checked=True, list=listed, net=net, given_away=listed - net, real=1 - net / listed,
        shown=1 - net / quoted if quoted else None,
        price_cut=listed - quoted, volume=sum(d["volume"] for d in done),
        line=sum(d["line"] for d in done), quote=off,
        deepest={"product": deepest["product"], "row": deepest["row"],
                 "discount": 1 - deepest["net"] * share / deepest["list"]},
        sources=sorted({d["source"] for d in done}))
    order = ["none"] + [n for n, _ in limits] + ["above every limit"]
    if scope == "line":
        result["needs"] = max((approver(d["list"], d["net"] * share, limits) for d in priced), key=order.index)
        result["shown_needs"] = max((approver(d["quoted"], d["net"] * share, limits) for d in priced),
                                    key=order.index)
    else:
        result["needs"] = approver(listed, net, limits)
        result["shown_needs"] = approver(quoted, net, limits)
    result["hidden"] = (order.index(result["needs"]) > order.index(result["shown_needs"])
                        and key(result["needs"]) != "rep")  # within the rep's own limit: nobody to ask
    return result


# ----------------------------------------------------------------------- output

def money(value):
    return f"{float(round(value, 2)):,.2f}"


def percent(value):
    return "-" if value is None else f"{float(round(value * 100, 2)):.2f}%"


def cell(value):
    return text(value).replace("|", "/").replace("`", "'")[:80]


def report(results, limits, scope, notes):
    checked = [r for r in results if r["checked"]]
    skipped = [r for r in results if not r["checked"]]
    out = ["# Quote discount check", "",
           f"{len(results)} quotes: {len(checked)} checked, {len(skipped)} not checked."]
    if limits:
        out.append("Limits (up to and including): " + ", ".join(f"{n} {float(p):g}%" for n, p in limits)
                   + f". Applied to: {'each line' if scope == 'line' else 'the whole quote'}.")
        out.append(f"Quotes that need a higher approver than their entered discount suggests: "
                   f"{sum(r['hidden'] for r in checked)}.")
    if checked:
        checked.sort(key=lambda r: (not r["hidden"], -r["real"]))
        out += ["", "## Checked", "",
                "| Quote | Status | Currency | List | Net | Given away | Real discount | Entered discount | Price cut "
                "| Volume | Line | Quote-level | Deepest line |" + (" Needs | Entered suggests |" if limits else ""),
                "|" + "---|" * (15 if limits else 13)]
        for r in checked[:SHOWN_ROWS]:
            row = [cell(r["name"]), cell(r["status"]) or "-", r["currency"] or "not stated", money(r["list"]),
                   money(r["net"]), money(r["given_away"]), percent(r["real"]), percent(r["shown"]),
                   money(r["price_cut"]), money(r["volume"]), money(r["line"]), money(r["quote"]),
                   f"{cell(r['deepest']['product'])} {percent(r['deepest']['discount'])}"]
            if limits:
                row += [cell(r["needs"]), cell(r["shown_needs"])]
            out.append("| " + " | ".join(row) + " |")
        if len(checked) > SHOWN_ROWS:
            out.append(f"\n{len(checked) - SHOWN_ROWS} more checked quotes are not shown; use --json for all.")
        out += ["", "## Totals for checked quotes, by currency", "",
                "| Currency | Quotes | List | Net | Given away | Real discount |", "|---|---|---|---|---|---|"]
        for currency in sorted({code(r["currency"]) for r in checked}):
            group = [r for r in checked if code(r["currency"]) == currency]
            currency = group[0]["currency"]
            listed, net = sum(r["list"] for r in group), sum(r["net"] for r in group)
            out.append(f"| {currency or 'not stated'} | {len(group)} | {money(listed)} | {money(net)} "
                       f"| {money(listed - net)} | {percent(1 - net / listed)} |")
    if skipped:
        out += ["", "## Not checked (no result, not a pass)", "", "| Quote | Why |", "|---|---|"]
        for r in skipped[:SHOWN_ROWS]:
            out.append(f"| {cell(r['name'])} | " + "; ".join(text(x).replace("|", "/") for x in r["reasons"]) + " |")
        if len(skipped) > SHOWN_ROWS:
            out.append(f"\n{len(skipped) - SHOWN_ROWS} more unchecked quotes are not shown; use --json for all.")
    if notes:
        out += ["", "## Notes", ""] + [f"- {n}" for n in notes]
    return "\n".join(out)


def plain(value):
    if isinstance(value, Fraction):
        return float(round(value, 6))
    if isinstance(value, dict):
        return {k: plain(v) for k, v in value.items()}
    return [plain(v) for v in value] if isinstance(value, list) else value


# ------------------------------------------------------------------------- main

def parse_limits(values):
    limits = []
    for value in values:
        name, _, raw = value.rpartition("=")
        try:
            limit = Fraction(Decimal(raw.strip().rstrip("%")))
        except (InvalidOperation, ValueError, OverflowError):
            limit = None
        if not name.strip() or limit is None or not 0 <= limit <= 100:
            raise InputProblem(f"--limit {value!r}: write it as \"Manager=10\" (percent, 0 to 100).")
        limits.append((name.strip(), limit))
    limits.sort(key=lambda x: x[1])
    if len({n for n, _ in limits}) != len(limits) or len({p for _, p in limits}) != len(limits):
        raise InputProblem("Each --limit needs its own name and its own percentage.")
    return limits


def run(args):
    limits = parse_limits(args.limit)
    overrides = {"lines": {}, "quotes": {}, "prices": {}}
    for item in args.column:
        match = re.match(r"^(lines|quotes|prices)\.(\w+)=(.+)$", item)
        if not match:
            raise InputProblem(f"--column {item!r}: write it as lines.price=\"Header\".")
        overrides[match[1]][match[2]] = match[3]

    tables = {"lines": load(args.lines, "lines", overrides["lines"])}
    if args.quotes:
        tables["quotes"] = load(args.quotes, "quotes", overrides["quotes"])
    if args.price_list:
        tables["prices"] = load(args.price_list, "prices", overrides["prices"])
    lines, quotes = tables["lines"], tables.get("quotes")
    # Salesforce has no separate quote-level discount: its quote Discount restates the lines.
    salesforce = "sales price" in lines["headers"] and not lines["fields"] & {"manual", "volume", "extended"}
    if not salesforce and quotes is None and not args.no_quote_discount:
        raise InputProblem("These lines cannot show a discount given on the whole quote. Add the quotes export "
                           "with --quotes, or use --no-quote-discount if the user confirms there is none.")

    marks = decimal_mark(tables) if args.decimal == "auto" else \
        {k: "," if args.decimal == "comma" else "." for k in tables}
    prices = None
    if "prices" in tables:
        prices = tables["prices"]["records"]
        for row in prices:
            row["_amount"] = number(row["amount"], marks["prices"])
            row["_currency"] = one_currency(currencies([row], ["amount"]))

    # Join on the quote number when both files have it, otherwise on the name.
    by = "quote_id" if "quote_id" in lines["fields"] and (quotes is None or "quote_id" in quotes["fields"]) \
        else "quote_name"
    if by not in lines["fields"] or (quotes and by not in quotes["fields"]):
        raise InputProblem("The lines and quotes files share no quote number or quote name column.")
    revision = "revision" in lines["fields"] and (quotes is None or "revision" in quotes["fields"])

    def quote_key(record):
        return key(record[by]), key(record["revision"]) if revision else ""

    groups, notes = {}, []
    skipped = lines["single"] + (quotes["single"] if quotes else 0)
    for line in lines["records"]:
        named = line.get("product") or line.get("code") or line.get("write_in")
        if TOTAL_ROW.fullmatch(key(line[by])) and not named:
            skipped += 1
            continue
        if not line[by]:
            if named or line["qty"]:
                raise InputProblem(f"{lines['label']} row {line['_row']} has no quote. Export with the quote on "
                                   "every row (in a Salesforce report, details only).")
            skipped += 1
            continue
        groups.setdefault(quote_key(line), []).append(line)
    if not groups:
        raise InputProblem(f"{lines['label']}: no quote lines found under the header row.")
    headers = {}
    for row in quotes["records"] if quotes else []:
        if TOTAL_ROW.fullmatch(key(row[by])):
            skipped += 1
            continue
        headers.setdefault(quote_key(row), []).append(row)

    results = []
    for name in list(groups) + [h for h in headers if h not in groups]:
        found, group = headers.get(name, []), groups.get(name)
        if not group:
            group = found
            result = {"checked": False, "currency": "", "reasons": [
                "no lines for this quote in the lines file; export its lines, or leave it out of the quotes file"]}
        elif quotes and len(found) != 1:
            result = {"checked": False, "currency": "", "reasons": [
                "not in the quotes file, or its row there is empty" if not found else
                f"{len(found)} quotes or revisions share this name; export Quote ID and Revision ID in both files"]}
        else:
            result = check_quote(group, found[0] if found else None, marks["lines"], marks.get("quotes"),
                                 prices, limits, args.limit_applies_to, salesforce)
        label = group[0].get("quote_name") or group[0][by] or "(no quote number)"
        if by == "quote_id" and label != group[0][by]:
            label = f"{group[0][by]} {label}"
        if revision and group[0]["revision"]:
            label += " rev " + group[0]["revision"]
        result.update(name=label, status=found[0].get("status", "") if len(found) == 1 else "")
        results.append(result)

    bundled = sum(r.get("bundle_rows", 0) for r in results)
    if bundled:
        notes.append(f"{bundled} required bundle product row(s) left out: the bundle line carries their price.")
    if not quotes or "net" not in quotes["fields"]:
        notes.append("No quote totals were given, so lines missing from the export cannot be detected.")
    for table in tables.values():
        if table["unused"]:
            notes.append(f"{table['label']}: discount columns not used: {', '.join(cell(u) for u in table['unused'])}.")
    if by == "quote_name" and not quotes:
        notes.append("Lines were grouped by quote name; two quotes with the same name would be merged.")
    if skipped:
        notes.append(f"{skipped} total or footer row(s), or rows with a single value, skipped.")
    if args.no_quote_discount and not salesforce:
        notes.append("Quote-level discounts were not read: run with --no-quote-discount.")
    marked = {tables[k]["label"]: m for k, m in marks.items() if tables[k]["delimiter"]}
    if marked:
        notes.append("Decimal mark: " + ", ".join(f"{n} {'comma' if m == ',' else 'point'}"
                                                  for n, m in marked.items()) + ".")
    print(report(results, limits, args.limit_applies_to, notes))
    if args.json:
        payload = {"limits": [{"name": n, "up_to_percent": float(p)} for n, p in limits],
                   "limit_applies_to": args.limit_applies_to, "quotes": [plain(r) for r in results], "notes": notes}
        Path(args.json).write_text(json.dumps(payload, indent=2, ensure_ascii=False), encoding="utf-8")


def main():
    parser = argparse.ArgumentParser(description=__doc__.splitlines()[0])
    parser.add_argument("lines", help="quote lines export (.csv or .xlsx), one row per product")
    parser.add_argument("--quotes", help="quotes export, one row per quote")
    parser.add_argument("--price-list", help="price list items export")
    parser.add_argument("--limit", action="append", default=[], metavar="NAME=PERCENT")
    parser.add_argument("--limit-applies-to", choices=["quote", "line"], default="quote")
    parser.add_argument("--no-quote-discount", action="store_true",
                        help="the user confirms no quote carries a quote-level discount")
    parser.add_argument("--decimal", choices=["auto", "point", "comma"], default="auto")
    parser.add_argument("--column", action="append", default=[], metavar="FILE.FIELD=HEADER")
    parser.add_argument("--json", help="also write every result to this file")
    if hasattr(sys.stdout, "reconfigure"):
        sys.stdout.reconfigure(encoding="utf-8")
    try:
        run(parser.parse_args())
    except InputProblem as problem:
        print(f"Input needs attention: {problem}", file=sys.stderr)
        return 2
    return 0


if __name__ == "__main__":
    sys.exit(main())
