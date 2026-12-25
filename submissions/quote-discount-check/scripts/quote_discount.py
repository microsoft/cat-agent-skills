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
WHOLE = {"CLP", "ISK", "JPY", "KRW", "PYG", "VND", "XAF", "XOF"}  # currencies without cents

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
        "price_list": ["price list", "price book", "price book name"],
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
PARENT = {"quote_id", "quote_name", "revision", "currency"}  # may be exported as "Quote ID (Quote) (Quote)"
SHOWN_ROWS = 50
SHARED = {"$": {"USD", "CAD", "AUD", "NZD", "SGD", "HKD", "TWD", "MXN", "ARS", "CLP", "COP"},
          "¥": {"JPY", "CNY"}, "KR": {"SEK", "NOK", "DKK", "ISK"}}  # signs that several currencies use
NAMES = {"€": "EUR", "£": "GBP", "₹": "INR", "₩": "KRW", "₫": "VND", "₺": "TRY", "₽": "RUB", "₪": "ILS",
         "zł": "PLN", "kč": "CZK", "us$": "USD", "c$": "CAD", "ca$": "CAD", "a$": "AUD", "au$": "AUD", "nz$": "NZD",
         "hk$": "HKD", "s$": "SGD", "mx$": "MXN", "nt$": "TWD", "r$": "BRL",
         "us dollar": "USD", "euro": "EUR", "pound sterling": "GBP", "british pound": "GBP", "indian rupee": "INR",
         "canadian dollar": "CAD", "australian dollar": "AUD", "new zealand dollar": "NZD", "singapore dollar": "SGD",
         "hong kong dollar": "HKD", "mexican peso": "MXN", "japanese yen": "JPY", "yen": "JPY", "chinese yuan": "CNY",
         "swiss franc": "CHF", "swedish krona": "SEK", "norwegian krone": "NOK", "danish krone": "DKK",
         "polish zloty": "PLN", "brazilian real": "BRL", "south african rand": "ZAR"}
CURRENCY_SIGN = "$¢£¥฿\u20a0-\u20cf"
WORD = re.compile(rf"[A-Z]{{1,2}}\$|[{CURRENCY_SIGN}]|[^\W\d_]+")
# The text an Excel number format shows: [$EUR-407], "EUR", \E\U\R or a bare code or sign. The rest is layout.
FORMAT = re.compile(rf'\[\$([^\]-]*)[^\]]*\]|"([^"]*)"|\\(.)|([A-Z]{{3}}|[{CURRENCY_SIGN}])|\[[^\]]*\]|[_*].|.')
AMOUNT = re.compile(r"([^\d.,]*)([\d.,]+(?:[eE][+-]?\d{1,2})?)([^\d.,]*)")
NEGATIVE = {("", ""): False, ("+", ""): False, ("-", ""): True, ("", "-"): True, ("(", ")"): True, ("-(", ")"): True}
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
                        style = cell.number_format or ""
                        # A percent-formatted 0.15 is 15%. A quoted "%" is only text: 0.5 is shown as 0.5%.
                        percent = "%" in re.sub(r'"[^"]*"|\\.|\[[^\]]*\]', "", style)
                        number = Decimal(repr(value)) * (100 if percent else 1)
                        value = format(number, "f") + ("%" if percent else "")
                        # "\0" marks a real number (no decimal-mark guess) and carries the format's own text.
                        shown = FORMAT.sub(lambda m: next((g for g in m.groups() if g), " "), style)
                        value = "\0" + value + "\0" + shown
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


def load(path, kind, overrides, lines=None):
    """Find the header row and return the table as a list of dicts of raw text."""
    path = Path(path)
    if not path.is_file():
        raise InputProblem(f"File not found: {path}")
    aliases = {f: list(names) for f, names in FIELDS[kind].items()}
    for field, header in overrides.items():
        if field not in aliases:
            raise InputProblem(f"--column {kind}.{field}: use one of {', '.join(aliases)}")
        aliases[field] = [key(header)]
    fits = {}
    for label, rows, delimiter in sheets(path):
        if lines and lines["source"] == (path.resolve(), label):
            continue  # the lines cannot also be their own quote total or price list
        for number, row in enumerate(rows[:30]):
            names = [key(c) for c in row]
            found = {}
            for field, options in aliases.items():
                endings = ("", " (quote)", " (quote) (quote)") if field in PARENT else ("",)
                hit = next((o + end for end in endings for o in options if o + end in names), None)
                if hit:
                    found[field] = names.index(hit)
            if all(any(f in found for f in group) for group in NEEDED[kind]) and (
                    label not in fits or len(found) > len(fits[label]["found"])):
                fits[label] = {"label": label, "rows": rows, "at": number, "found": found, "names": names,
                               "delimiter": delimiter}
    if len(fits) > 1:
        raise InputProblem(f"More than one sheet could be the {kind} file: {', '.join(fits)}. "
                           "Save the right one as its own file.")
    if not fits:
        wanted = "; ".join(" or ".join(aliases[f][0] for f in group) for group in NEEDED[kind])
        raise InputProblem(f"{path.name}: no header row with the columns a {kind} file needs ({wanted}). "
                           f"Map a differently named column with --column {kind}.FIELD=\"Header\".")
    best = next(iter(fits.values()))
    for field in [f for f in overrides if f not in best["found"]]:
        raise InputProblem(f"{best['label']}: no column named '{overrides[field]}' for --column {kind}.{field}.")
    for index in best["found"].values():
        if best["names"].count(best["names"][index]) > 1:
            raise InputProblem(f"{path.name}: the column '{best['names'][index]}' appears twice. "
                               "Rename or remove one so the right one is used.")
    unused = [n for i, n in enumerate(best["names"])
              if i not in best["found"].values() and "discount" in n and "(base)" not in n]
    records, gap = [], False
    for offset, row in enumerate(best["rows"][best["at"] + 1:], best["at"] + 2):
        filled = [text(c).lstrip("\0").split("\0")[0] for c in row if text(c)]
        if not filled:
            gap = True
            continue
        record = {f: text(row[i]) if i < len(row) else "" for f, i in best["found"].items()}
        for field in set(record) - NUMERIC[kind]:
            record[field] = record[field].lstrip("\0").split("\0")[0]
        # A single cell below a blank row or a total is a report footer, unless it names a quote.
        footer = gap and len(filled) == 1
        gap = footer or bool(TOTAL_ROW.fullmatch(key(filled[0])))
        record.update(_row=offset, _text=filled[0], _footer=footer)
        records.append(record)
    return {"label": best["label"], "delimiter": best["delimiter"], "records": records, "unused": unused,
            "fields": set(best["found"]), "source": (path.resolve(), best["label"])}


# ------------------------------------------------------------- reading numbers

def split_money(raw):
    """Return (digits with marks, negative?, percent?, every currency code and sign)."""
    if raw.startswith("\0"):
        digits, shown = raw[1:].split("\0")
        return digits.strip("-%"), "-" in digits, "%" in digits, [code(w) for w in WORD.findall(shown)]
    value = re.sub("[\u2010-\u2015\u2212\ufe63\uff0d]", "-", raw)
    value = re.sub(r"(?<=\d)[ '’](?=\d{3}(?!\d))", "", value)  # 12 000 and 12'000
    parts = AMOUNT.fullmatch(value)
    around = (parts[1], parts[3]) if parts else ("", "")
    words = [w for a in around for w in WORD.findall(a)]
    signs = tuple(re.sub(r"[\s%]", "", WORD.sub("", a)) for a in around)
    known = all(re.fullmatch("[A-Z]{3}", w) or key(w) in NAMES or code(w) in SHARED for w in words)
    if not parts or not known or signs not in NEGATIVE:
        return "", False, False, []
    return parts[2], NEGATIVE[signs], "%" in value, [code(w) for w in words]


def decimal_mark(tables):
    """Decide per file whether '.' or ',' is the decimal mark. Ask when nothing shows it."""
    marks, unclear = {}, {}
    for kind, table in tables.items():
        seen, grouped = set(), set()
        for field in sorted(NUMERIC[kind] & table["fields"]):
            cells = [r[field] for r in table["records"] if not r[field].startswith("\0")]
            short = any(re.fullmatch(r"\d{1,3}", d) and int(d) for d in (split_money(c)[0] for c in cells))
            for raw in cells:
                read = {m: number(raw, m) for m in ".,"}
                read = {m: v for m, v in read.items() if v not in (None, "bad") and (field != "pct" or v <= 100)}
                if len(read) == 1:
                    seen |= set(read)
                elif len(set(read.values())) == 2:
                    digits = split_money(raw)[0]
                    unclear.setdefault(kind, digits)
                    # "1,250" beside "950" is not a column with three fixed decimals.
                    if short and digits.endswith("0"):
                        grouped.add("." if "," in digits else ",")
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
        if values["stated"] is not None and abs(values["net"] - values["stated"]) <= CENT / 2:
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
    if group in digits and not re.match(r"^[1-9]\d{0,2}(%s\d{2,3})*%s\d{3}(%s\d*)?$"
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


def rounding(currency):
    """The most that rounding an amount once can change it: half a cent, or half a yen."""
    return Fraction(1, 2) if code(currency or "") in WHOLE else CENT / 2


def percentage(raw, mark, what, proven):
    """A percent off. proven: a CRM total will show whether 0.15 means 0.15% or 15%."""
    value = optional(number(raw, mark), what)
    if value and split_money(raw)[3]:
        raise NotChecked(f"{what} is an amount of money, not a percent")
    if value and value > 100:
        raise NotChecked(f"{what} is over 100%")
    if value and value <= 1 and "%" not in raw and not proven:
        raise NotChecked(f"{what} could be a fraction or a percent, and no CRM total confirms it")
    return value


def code(currency):
    return NAMES.get(key(currency), key(currency).upper())


def currencies(records, fields):
    """Every currency stated in the currency columns, then in the amounts themselves."""
    found = [r["currency"] for r in records if r.get("currency")]
    return found + [hint for r in records for f in fields for hint in split_money(r.get(f, ""))[3]]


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
    if key(line.get("overridden")) in ("use default", "no", "false"):
        return required(get("price"), "price"), "price not overridden"
    if prices is None:
        raise NotChecked("list price is blank or was overridden; add the price list or price book export")
    matches, one_sided = [], set()
    for row in prices:
        # The name only counts when one side has no product code.
        field = "code" if line.get("code") and row.get("code") else "product"
        same = line.get(field) and key(line[field]) == key(row.get(field))
        # Each of these must be stated by both sides or by neither. "$" alone does not say which dollar.
        ours, theirs = (code(c or "") for c in (context["currency"], row["_currency"]))
        pairs = {"unit": (key(line.get("unit")), key(row.get("unit"))), "currency": (ours, theirs),
                 "price list": (key(context["price_list"]), key(row.get("price_list")))}
        clash = row["_currency"] is None or any(a != b for a, b in pairs.values())
        if same:
            one_sided |= {n for n, (a, b) in pairs.items() if (a in SHARED or not a) != (b in SHARED or not b)}
        if same and not clash:
            matches.append(row["_amount"])
    if not matches:
        raise NotChecked("not found in the price list for this product, unit, currency and price list" + (
            f"; only one side states the {' and '.join(sorted(one_sided))}" if one_sided else ""))
    if len(set(matches)) > 1:
        raise NotChecked("several different list prices match; add price list, unit and currency columns")
    return required(matches[0], "price list amount"), "price list"


def manual_review(line, mark):
    """Lines no price list can judge. Looked at first, on bundle rows as well."""
    if line.get("write_in") or key(line.get("select")).replace("-", " ") == "write in":
        raise NotChecked("write-in product, so there is no list price to compare with; review it by hand")
    if any(v not in (None, "bad") and v < 0 for v in (number(line[f], mark) for f in ("qty", "price"))):
        raise NotChecked("negative quantity or price (credit or return)")


def read_line(line, mark):
    """Read the numbers on a line, its net, and the CRM's own total before tax."""
    def get(field):
        return number(line.get(field, ""), mark)

    qty = required(get("qty"), "quantity")
    price = required(get("price"), "price")
    if qty <= 0 or price < 0:
        raise NotChecked("zero or negative quantity or price")
    volume = optional(get("volume"), "volume discount")
    manual = optional(get("manual"), "manual discount")
    totals = []
    if get("total") is not None:
        totals.append(required(get("total"), "total price"))
    if get("extended") is not None:
        totals.append(required(get("extended"), "extended amount") - (optional(get("tax"), "tax") or 0))
    if len(set(totals)) > 1:
        raise NotChecked("the line has two CRM totals that disagree")
    stated = totals[0] if totals else None
    pct = percentage(line.get("pct", ""), mark, "line discount", totals)

    after_volume = (price - (volume or 0)) * qty
    net = after_volume * (1 - Fraction(pct or 0) / 100) - (manual or 0)
    return {"get": get, "qty": qty, "price": price, "volume": volume, "manual": manual, "pct": pct,
            "after_volume": after_volume, "net": net, "stated": stated}


def check_line(line, mark, prices, context, salesforce):
    values = read_line(line, mark)
    get, qty, price, volume, manual, pct, after_volume, net, stated = values.values()
    # The CRM's own line total proves the columns were read the right way.
    if stated is not None:
        if abs(net - stated) > rounding(context["currency"]):
            raise NotChecked(f"line works out at {money(net)} but the CRM total before tax is {money(stated)}")
        net = stated
    else:
        # Without a CRM total, every discount column this CRM or this file has must be filled in.
        amounts, present = {"volume", "manual"}, {"volume", "manual", "pct"} & set(line)
        needed = present | (amounts if amounts & present and not salesforce else {"pct"})
        if any(values[f] is None for f in needed):
            raise NotChecked("a discount is blank and there is no line total to confirm it is zero")
    if net < 0:
        raise NotChecked("line total is negative")

    unit_list, source = list_price(line, get, prices, context)
    if unit_list < 0 or (unit_list == 0 and price > 0):
        raise NotChecked("list price is zero or negative")
    return {"list": unit_list * qty, "quoted": price * qty, "net": net, "source": source,
            "volume": (volume or 0) * qty, "line": after_volume - net,
            "product": line.get("product") or line.get("code") or "", "row": line["_row"]}


def approver(list_total, net, limits, slack):
    """Lowest limit that covers the discount. Limits are 'up to and including'."""
    if not limits or list_total - net <= slack:
        return "none"
    for name, limit in limits:
        if net >= list_total * (1 - limit / 100) - slack:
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
    if any(len({key(l.get(f)) for l in lines}) > 1 for f in ("quote_id", "revision")):
        problems.append("these lines belong to several quotes or revisions; export Quote ID and Revision ID "
                        "in both files")
    for line in lines:
        try:
            manual_review(line, mark)
            if key(line.get("type")) == "required bundle product":
                continue  # Dynamics does not charge for these; the bundle line carries the price
            done.append(check_line(line, mark, prices, context, salesforce))
        except NotChecked as why:
            name = line.get("product") or line.get("write_in") or line.get("code") or "line"
            problems.append(f"row {line['_row']} ({name}): {why}")

    net = detail = sum((d["net"] for d in done), Fraction(0))
    slack, stated = rounding(context["currency"]), None
    if not problems:
        try:
            if not done:
                raise NotChecked("no priced lines")
            if header is not None:
                stated = number(header.get("net", ""), header_mark)
                stated = None if stated is None else required(stated, "quote total")
                if not salesforce:  # Salesforce's quote Discount only restates the lines
                    pct = percentage(header.get("pct", ""), header_mark, "quote discount", stated is not None)
                    amount = optional(number(header.get("amount", ""), header_mark), "quote discount amount")
                    if stated is None:
                        if pct is None or amount is None:
                            raise NotChecked("a quote-level discount is blank and there is no "
                                             "Total Pre-Freight Amount to confirm it is zero")
                        if pct and amount:
                            raise NotChecked("the quote has a percent and an amount discount, and no Total "
                                             "Pre-Freight Amount to confirm how they combine")
                    net = detail - detail * Fraction(pct or 0) / 100 - (amount or 0)
                if stated is not None:
                    if abs(net - stated) > slack * len(done):
                        raise NotChecked(f"lines and quote discount give {money(net)} but the CRM total before "
                                         f"freight and tax is {money(stated)}; lines may be missing, or the "
                                         "CRM prices this quote in its own way")
                    net = stated
            if net < 0:
                raise NotChecked("quote discount is larger than the lines")
        except NotChecked as why:
            problems.append(str(why))
    listed = sum((d["list"] for d in done), Fraction(0))
    if not problems and listed == 0:
        problems.append("list value is zero")
    if problems:
        result.update(checked=False, reasons=problems)
        return result

    quoted = sum((d["quoted"] for d in done), Fraction(0))
    share = net / detail if detail else Fraction(1)
    priced = [d for d in done if d["list"]]
    deepest = min(priced, key=lambda d: d["net"] * share / d["list"])
    result.update(
        checked=True, total_matched=stated is not None,
        list=listed, net=net, given_away=listed - net, real=1 - net / listed,
        shown=1 - net / quoted if quoted else None,
        price_cut=listed - quoted, volume=sum(d["volume"] for d in done),
        line=sum(d["line"] for d in done), quote=detail - net,
        deepest={"product": deepest["product"], "row": deepest["row"],
                 "discount": 1 - deepest["net"] * share / deepest["list"]},
        sources=sorted({d["source"] for d in done}))
    order = ["none"] + [n for n, _ in limits] + ["above every limit"]
    parts = [(listed, quoted, net, slack * len(done))]
    if scope == "line":
        parts = [(d["list"], d["quoted"], d["net"] * share, slack) for d in priced]
    result["needs"], result["shown_needs"] = (
        max((approver(p[base], p[2], limits, p[3]) for p in parts), key=order.index) for base in (0, 1))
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
    if max(len(checked), len(skipped)) > SHOWN_ROWS:
        notes = notes + [f"Each table shows its first {SHOWN_ROWS} quotes; use --json for all of them."]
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
        tables["quotes"] = load(args.quotes, "quotes", overrides["quotes"], tables["lines"])
    if args.price_list:
        tables["prices"] = load(args.price_list, "prices", overrides["prices"], tables["lines"])
    lines, quotes = tables["lines"], tables.get("quotes")
    dynamics = lines["fields"] & {"volume", "extended"} or quotes and quotes["fields"] & {"pct", "amount"}
    if args.salesforce and dynamics:
        raise InputProblem("These files have Dynamics discount or amount columns. Run without --salesforce.")
    if not args.salesforce and quotes is None and not args.no_quote_discount:
        raise InputProblem("These lines cannot show a discount given on the whole quote. Use --salesforce if they "
                           "come from Salesforce. Otherwise add the quotes export with --quotes, or use "
                           "--no-quote-discount if the user confirms there is none.")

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
        # Quotes without a number stay apart from each other.
        return key(record[by]) or record["_row"], key(record["revision"]) if revision else ""

    known = {key(r[by]) for t in (lines, quotes) if t for r in t["records"] if r[by] and not r["_footer"]}

    groups, headers, notes, aside = {}, {}, [], []
    for table, target in ((lines, groups), (quotes, headers)):
        for row in table["records"] if table else []:
            named = row.get("product") or row.get("code") or row.get("write_in")
            words = [key(w) for w in (row[by], named) if w]
            total = words and all(TOTAL_ROW.fullmatch(w) for w in words)
            if table is lines and not row[by] and not total and (named or row["qty"]):
                raise InputProblem(f"{lines['label']} row {row['_row']} has no quote. Export with the quote on "
                                   "every row (in a Salesforce report, details only).")
            if total or row["_footer"] and key(row[by]) not in known or table is lines and not row[by]:
                aside.append(f"{table['label']} row {row['_row']} ({cell(row['_text'])})")
            else:
                target.setdefault(quote_key(row), []).append(row)
    if not groups and not headers:
        raise InputProblem(f"{lines['label']}: no quote lines found under the header row.")

    results = []
    for name in list(groups) + [h for h in headers if h not in groups]:
        found, group = headers.get(name, []), groups.get(name)
        if not group:
            group = found
            result = {"checked": False, "currency": "", "reasons": [
                "no lines for this quote in the lines file; export its lines, or leave it out of the quotes file"]}
        elif quotes and len(found) != 1:
            result = {"checked": False, "currency": "", "reasons": [
                "not in the quotes file" if not found else
                f"{len(found)} quotes or revisions share this name; export Quote ID and Revision ID in both files"]}
        else:
            result = check_quote(group, found[0] if found else None, marks["lines"], marks.get("quotes"),
                                 prices, limits, args.limit_applies_to, args.salesforce)
        label = group[0].get("quote_name") or group[0][by] or "(no quote number)"
        if by == "quote_id" and label != group[0][by]:
            label = f"{group[0][by]} {label}".strip()
        if revision and group[0]["revision"]:
            label += " rev " + group[0]["revision"]
        result.update(name=label, status=found[0].get("status", "") if len(found) == 1 else "")
        results.append(result)

    bundled = sum(r.get("bundle_rows", 0) for r in results)
    if bundled:
        notes.append(f"{bundled} required bundle product row(s) left out: the bundle line carries their price.")
    unproven = sum(r["checked"] and not r["total_matched"] for r in results)
    if unproven:
        notes.append(f"{unproven} checked quote(s) have no CRM quote total, so missing or repeated lines there "
                     "cannot be detected.")
    for table in tables.values():
        if table["unused"]:
            notes.append(f"{table['label']}: discount columns not used: {', '.join(cell(u) for u in table['unused'])}.")
    if by == "quote_name" and not quotes:
        notes.append("Lines were grouped by quote name; two quotes with the same name would be merged.")
    if aside:
        notes.append(f"{len(aside)} total or footer row(s) not read as quotes: {', '.join(aside[:10])}"
                     + (", and more in the --json file." if len(aside) > 10 else "."))
    if args.no_quote_discount and not args.salesforce:
        notes.append("Quote-level discounts were not read: run with --no-quote-discount.")
    if args.salesforce:
        notes.append("Read as a Salesforce export: a quote Discount only restates the lines, so it was not applied.")
    marked = {tables[k]["label"]: m for k, m in marks.items() if tables[k]["delimiter"]}
    if marked:
        notes.append("Decimal mark: " + ", ".join(f"{n} {'comma' if m == ',' else 'point'}"
                                                  for n, m in marked.items()) + ".")
    print(report(results, limits, args.limit_applies_to, notes))
    if args.json:
        payload = {"limits": [{"name": n, "up_to_percent": float(p)} for n, p in limits],
                   "limit_applies_to": args.limit_applies_to, "quotes": [plain(r) for r in results], "notes": notes,
                   "rows_not_read_as_quotes": aside}
        Path(args.json).write_text(json.dumps(payload, indent=2, ensure_ascii=False), encoding="utf-8")


def main():
    parser = argparse.ArgumentParser(description=__doc__.splitlines()[0])
    parser.add_argument("lines", help="quote lines export (.csv or .xlsx), one row per product")
    parser.add_argument("--quotes", help="quotes export, one row per quote")
    parser.add_argument("--price-list", help="price list items export")
    parser.add_argument("--limit", action="append", default=[], metavar="NAME=PERCENT")
    parser.add_argument("--limit-applies-to", choices=["quote", "line"], default="quote")
    parser.add_argument("--salesforce", action="store_true",
                        help="Salesforce export: the quote's Discount only restates its lines")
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
