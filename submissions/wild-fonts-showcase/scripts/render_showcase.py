"""Render an offline, five-page specimen using the bundled, unmodified fonts."""

import argparse
import hashlib
import json
import os
from pathlib import Path
import tempfile


ROOT = Path(__file__).resolve().parents[1]
WIDTH, HEIGHT = 595.276, 841.89
PAPER = "#F5F1E8"
INK = "#15151B"
STYLES = (
    ("RubikGlitch", "Rubik Glitch", "#2222F4", "#CAFF59", ("SIGNAL", "LOST")),
    ("RubikWetPaint", "Rubik Wet Paint", "#DEFF57", "#15151B", ("STILL", "WET")),
    ("RubikBeastly", "Rubik Beastly", "#FF467B", "#32143D", ("ODD", "BEAST")),
    ("RubikPuddles", "Rubik Puddles", "#291A54", "#C6B9FF", ("MAKE", "WAVES")),
)


def normalize_headline(value):
    if not isinstance(value, str) or any(not 32 <= ord(c) <= 126 for c in value):
        raise ValueError("Headline must contain only printable ASCII characters.")
    value = " ".join(value.split())
    if not 1 <= len(value) <= 36 or not any(c.isalnum() for c in value):
        raise ValueError("Headline must be 1-36 characters with a letter or digit.")
    return value.upper()


def load_fonts():
    from reportlab.pdfbase import pdfmetrics
    from reportlab.pdfbase.ttfonts import TTFont

    manifest = json.loads((ROOT / "references" / "font-sources.json").read_text())
    for family, label, *_ in STYLES:
        entry = manifest["fonts"][family]
        path = ROOT / entry["path"]
        if hashlib.sha256(path.read_bytes()).hexdigest() != entry["sha256"]:
            raise ValueError("Bundled font integrity check failed: " + label)
        if not (path.parent / "OFL.txt").is_file():
            raise FileNotFoundError("Missing font license: " + label)
        font = TTFont(family, str(path), validate=1)
        missing = [chr(c) for c in range(32, 127) if c not in font.face.charToGlyph]
        if missing:
            raise ValueError("Missing printable ASCII glyphs: " + label)
        pdfmetrics.registerFont(font)
    if not (ROOT / "NOTICE").is_file():
        raise FileNotFoundError("Missing bundled NOTICE.")


def render_showcase(output_pdf, headline="TYPE GOES OFF SCRIPT"):
    headline = normalize_headline(headline)
    from reportlab.lib.colors import HexColor
    from reportlab.pdfbase import pdfmetrics
    from reportlab.pdfgen.canvas import Canvas

    load_fonts()
    output = Path(output_pdf).expanduser().resolve()
    if output.suffix.lower() != ".pdf":
        raise ValueError("Output must have a .pdf extension.")
    if output.exists():
        raise FileExistsError("Choose a new output file; refusing to overwrite: " + str(output))
    if ROOT == output.parent or ROOT in output.parents:
        raise ValueError("Write output outside the read-only skill resource directory.")
    output.parent.mkdir(parents=True, exist_ok=True)
    handle, temporary = tempfile.mkstemp(suffix=".pdf", dir=output.parent)
    os.close(handle)
    try:
        c = Canvas(temporary, pagesize=(WIDTH, HEIGHT), pageCompression=1, invariant=1)
        c.setTitle(headline + " | Wild Fonts")
        c.setAuthor("Wild Fonts Showcase")
        c.setSubject("Original Rubik Filtered type specimens; embedded fonts SIL OFL 1.1")

        def rectangle(x, y, w, h, color):
            c.setFillColor(HexColor(color))
            c.rect(x, y, w, h, fill=1, stroke=0)

        def text(value, x, y, size=10, color=INK, font="Helvetica"):
            c.setFillColor(HexColor(color))
            c.setFont(font, size)
            c.drawString(x, y, value)

        def display(value, family, x, y, max_width, max_height, color):
            face = pdfmetrics.getFont(family).face
            left, bottom, right, top = face.bbox
            # Include worst-case glyph overhangs, not just advance widths.
            overhang = max(0, -left) + max(0, right - 1000)
            size = min(
                max_width / (pdfmetrics.stringWidth(value, family, 1) + overhang / 1000),
                max_height * 1000 / (top - bottom),
            )
            text(value, x + max(0, -left) * size / 1000,
                 y - bottom * size / 1000, size, color, family)

        def footer(number, color):
            text("RUBIK FILTERED / FOUR FONTS. ZERO RESTRAINT.", 34, 26, 7, color)
            text(f"{number:02d} / 05", WIDTH - 66, 26, 7, color)

        rectangle(0, 0, WIDTH, HEIGHT, INK)
        text("WILD FONTS", 34, 797, 12, PAPER, "Helvetica-Bold")
        text("AN OFFLINE TYPE EXPERIMENT / VOLUME 01", 34, 777, 8, PAPER)
        title_lines = [headline]
        if len(headline) > 22:
            words = headline.split()
            split = min(range(1, len(words)), key=lambda i: abs(
                len(" ".join(words[:i])) - len(" ".join(words[i:])))) if len(words) > 1 else 0
            title_lines = [" ".join(words[:split]), " ".join(words[split:])] if split else [headline]
        for i, line in enumerate(title_lines):
            size = min(23, 527 / pdfmetrics.stringWidth(line, "Helvetica-Bold", 1))
            text(line, 34, 737 - i * 27, size, PAPER, "Helvetica-Bold")
        for i, (family, label, bg, fg, _) in enumerate(STYLES):
            y = 116 + (3 - i) * 137
            rectangle(24, y, WIDTH - 48, 126, bg)
            text(f"0{i + 1} / {label.upper()}", 40, y + 105, 8, fg, "Helvetica-Bold")
            display(("TYPE", "GOES", "OFF", "SCRIPT")[i], family,
                    36, y + 8, WIDTH - 72, 90, fg)
        text("FOUR ORIGINAL POSTERS FOLLOW. TURN IT UP.", 34, 75, 9, PAPER)
        footer(1, PAPER)
        c.showPage()

        descriptions = (
            ("DIGITAL FRICTION", "A fractured signal, held together by the letterform."),
            ("FRESHLY APPLIED", "Dripping edges. Loud color. Absolutely not dry yet."),
            ("BEAUTIFULLY STRANGE", "Organic, unruly silhouettes with creature energy."),
            ("LIQUID LETTERFORMS", "Hollow shapes, rippling contours, slow-motion noise."),
        )
        for i, (family, label, bg, fg, words) in enumerate(STYLES):
            rectangle(0, 0, WIDTH, HEIGHT, bg)
            text(f"0{i + 1} / {label.upper()}", 34, 797, 12, fg, "Helvetica-Bold")
            text("STATIC REGULAR / BUNDLED TRUETYPE / EMBEDDED IN THIS PDF",
                 34, 777, 7, fg)
            c.setStrokeColor(HexColor(fg))
            c.setLineWidth(0.7)
            c.line(34, 760, WIDTH - 34, 760)
            for ring in range(5):
                c.circle(WIDTH - 100, 671, 14 + ring * 13, fill=0, stroke=1)
            text(descriptions[i][0], 34, 692, 10, fg, "Helvetica-Bold")
            display(words[0], family, 28, 455, WIDTH - 56, 170, fg)
            display(words[1], family, 28, 275, WIDTH - 56, 170, fg)
            rectangle(24, 57, WIDTH - 48, 180, PAPER)
            text("THE SPECIMEN / A-Z + 0-9", 40, 214, 8, INK, "Helvetica-Bold")
            for value, y in (("ABCDEFGHIJKLM", 164), ("NOPQRSTUVWXYZ", 121),
                             ("0123456789 !?&", 78)):
                display(value, family, 36, y, WIDTH - 72, 39, INK)
            text(descriptions[i][1], 34, 251, 9, fg)
            footer(i + 2, fg)
            c.showPage()
        c.save()
        # Exclusive creation also protects a destination created during rendering.
        with open(temporary, "rb") as source, output.open("xb") as target:
            target.write(source.read())
    finally:
        Path(temporary).unlink(missing_ok=True)
    return {
        "path": str(output), "pages": 5, "bytes": output.stat().st_size,
        "headline": headline, "fonts": [style[1] for style in STYLES],
    }


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--output", required=True, type=Path)
    parser.add_argument("--headline", default="TYPE GOES OFF SCRIPT")
    args = parser.parse_args()
    try:
        result = render_showcase(args.output, args.headline)
    except (ImportError, OSError, ValueError, KeyError) as error:
        parser.exit(1, f"Cannot render font showcase: {error}\n")
    print(json.dumps(result, ensure_ascii=True))


if __name__ == "__main__":
    main()
