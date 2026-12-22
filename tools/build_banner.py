#!/usr/bin/env python3
"""Rebuild docs/images/banner.png (the picture at the top of README.md).

Usage (from the repo root):
    python tools/build_banner.py

Edit FEATURED to change which three designs appear on the banner.
Needs Pillow and the Lora and DM Sans fonts (Google Fonts, free). If a font is
missing the script says so and stops, so the banner never silently changes.
"""
from pathlib import Path
from PIL import Image, ImageDraw, ImageFont

ROOT = Path(__file__).resolve().parent.parent
FEATURED = [
    "templates/seasonal/winter-holidays/reindeer-face",
    "templates/seasonal/winter-holidays/christmas-tree-with-star",
    "templates/seasonal/winter-holidays/santa-hat-and-beard",
]
CREAM, TERRA, INK, SAGE, SHADOW = (244, 236, 223), (184, 80, 58), (56, 42, 36), (110, 130, 105), (224, 212, 192)
FONT_DIRS = ["/usr/share/fonts/truetype/google-fonts", "/usr/share/fonts/truetype/google-fonts/ofl/dmsans",
             "~/Library/Fonts", "/Library/Fonts", "C:/Windows/Fonts"]


def font(names, size, weight=None):
    for d in FONT_DIRS:
        for n in names:
            p = Path(d).expanduser() / n
            if p.exists():
                f = ImageFont.truetype(str(p), size)
                if weight:
                    try:
                        f.set_variation_by_axes([weight] if "Lora" in n else [14, weight])
                    except Exception:
                        pass
                return f
    raise SystemExit("Font not found: %s. Install Lora and DM Sans from fonts.google.com." % names[0])


def dashed_rect(d, box, color, width, dash=18, gap=12):
    x0, y0, x1, y1 = box
    for (a, b, horiz, fixed) in ((x0, x1, True, y0), (x0, x1, True, y1), (y0, y1, False, x0), (y0, y1, False, x1)):
        t = a
        while t < b:
            e = min(t + dash, b)
            d.line([(t, fixed), (e, fixed)] if horiz else [(fixed, t), (fixed, e)], fill=color, width=width)
            t += dash + gap


def main():
    im = Image.new("RGB", (1600, 560), CREAM)
    d = ImageDraw.Draw(im)
    dashed_rect(d, (22, 20, 1578, 540), TERRA, 4)
    lora = ["Lora-Variable.ttf", "Lora-Bold.ttf"]
    sans = ["DMSans[opsz,wght].ttf", "DMSans-Regular.ttf"]
    d.text((84, 118), "Applique", font=font(lora, 101, 700), fill=INK)
    d.text((84, 236), "Template Library", font=font(lora, 68, 700), fill=INK)
    d.rectangle((88, 347, 268, 352), fill=TERRA)
    f = font(sans, 32, 400)
    d.text((86, 378), "Free patterns to print at home.", font=f, fill=INK)
    d.text((86, 423), "Trace, fuse, stitch.", font=f, fill=INK)
    x = 850
    for rel in FEATURED:
        d.rectangle((x + 6, 86, x + 226, 486), fill=SHADOW)
        d.rectangle((x, 80, x + 220, 480), fill="white")
        dashed_rect(d, (x + 8, 88, x + 212, 472), SAGE, 2, 9, 6)
        pv = Image.open(ROOT / rel / "preview.png").convert("RGB")
        pv.thumbnail((190, 360))
        im.paste(pv, (x + (220 - pv.width) // 2, 80 + (400 - pv.height) // 2))
        x += 246
    im.save(ROOT / "docs" / "images" / "banner.png")
    print("wrote docs/images/banner.png")


if __name__ == "__main__":
    main()
