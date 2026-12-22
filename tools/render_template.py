#!/usr/bin/env python3
"""Render an applique template package from a pattern.json file.

Usage:
    python tools/render_template.py templates/<category>/<slug>/source/pattern.json

Outputs, next to the design folder:
    <slug>-template.pdf   instructions, placement guide, mirrored tracing tiles, small size
    <slug>-pieces.svg     right-reading cut file at true size (cut and finished-edge layers)
    preview.png           thumbnail of the placement guide (needs pdftoppm; skipped if missing)

pattern.json holds the traced outlines in inches. See docs/adding-a-design.md.
Requires: reportlab (pip install -r tools/requirements.txt)
"""
import json, math, shutil, subprocess, sys
from pathlib import Path

from reportlab.lib.colors import HexColor, black, white
from reportlab.pdfgen import canvas

PW, PH = 612, 792          # US letter in points
M = 36                      # 0.5 in margin
CW, CH = 7.5, 10.0          # printable tile area in inches


def load(path):
    d = json.loads(Path(path).read_text())
    d["_out"] = Path(path).resolve().parent.parent
    return d


def outline(d, key, kind):
    return d["outlines"][key][kind]


def draw_path(c, pts, tx, ty):
    p = c.beginPath()
    for i, (x, y) in enumerate(pts):
        (p.moveTo if i == 0 else p.lineTo)(tx(x), ty(y))
    p.close()
    return p


def centroid(pts):
    n = len(pts)
    return sum(p[0] for p in pts) / n, sum(p[1] for p in pts) / n


def join_letters(rows, cols):
    """Vertical joins first (row-major), then horizontal joins. Returns two dicts."""
    letters = iter("ABCDEFGHIJKLMNOPQRSTUVWXYZ")
    v, h = {}, {}
    for r in range(rows):
        for c in range(cols - 1):
            v[(r, c)] = next(letters)
    for r in range(rows - 1):
        for c in range(cols):
            h[(r, c)] = next(letters)
    return v, h


def page_instructions(c, d, ntiles, small_page):
    W, H = d["width_in"], d["height_in"]
    title = d["title"]
    pieces = d["pieces"]
    c.setFont("Helvetica-Bold", 22); c.drawString(M, PH - 60, title)
    c.setFont("Helvetica", 10.5)
    c.drawString(M, PH - 78, "%s Full size: %.1f in wide x %.1f in tall." % (d.get("subtitle", ""), W, H))
    y = PH - 108
    c.setFont("Helvetica-Bold", 11.5); c.drawString(M, y, "Scale check")
    c.setLineWidth(1); c.rect(M, y - 8 - 144, 144, 144)
    c.setFont("Helvetica", 9); c.drawString(M, y - 8 - 144 - 12, "This square must measure exactly 2 in x 2 in.")
    c.setFont("Helvetica-Bold", 11.5); c.drawString(M + 175, y, "Print settings")
    c.setFont("Helvetica", 9.5); yy = y - 18
    for t in ["Print at Actual Size / 100%. Never Fit or Shrink.",
              "US letter, plain paper, grayscale.",
              "Print this page alone first and measure the square.",
              "Do not feed fusible web through a laser printer.",
              "Trace the web by hand over a window or light box."]:
        c.drawString(M + 175, yy, t); yy -= 14
    y2 = y - 8 - 144 - 40
    c.setFont("Helvetica-Bold", 11.5); c.drawString(M, y2, "Pieces and stacking order (bottom layer first)")
    c.setFont("Helvetica-Bold", 9)
    xs = [M, M + 24, M + 100, M + 245, M + 280]
    for x, h in zip(xs, ["#", "Piece", "Fabric", "Qty", "Notes"]):
        c.drawString(x, y2 - 17, h)
    c.setFont("Helvetica", 9); yy = y2 - 32
    for p in pieces:
        c.setFillColor(HexColor(p["fill"])); c.rect(M - 14, yy - 2, 9, 9, fill=1, stroke=1); c.setFillColor(black)
        for x, t in zip(xs, [str(p["number"]), p["name"], p["fabric"], str(p.get("qty", 1)), p["note"]]):
            c.drawString(x, yy, t)
        yy -= 15
    c.setFont("Helvetica-Bold", 11.5); yy -= 12; c.drawString(M, yy, "Pattern pages"); yy -= 16
    c.setFont("Helvetica", 9.5)
    lines = ["Page 2: placement guide, right-reading, shown at 60%. Use it to position pieces on the garment.",
             "Pages 3 to %d: full-size tracing tiles, MIRRORED. Trim at the corner marks, butt the edges, match join letters." % (2 + ntiles)]
    if small_page:
        lines.append("Page %d: optional small size (%d%%) on one sheet, mirrored, for youth or smaller garments." % (3 + ntiles, round(d.get("small_scale", 0.6) * 100)))
    for s in lines:
        c.drawString(M, yy, s); yy -= 14
    c.setFont("Helvetica-Bold", 11.5); yy -= 10; c.drawString(M, yy, "How to make it"); yy -= 16
    steps = ["1. Trace each piece on the paper side of fusible web along the solid line. Leave 1/4 in between shapes.",
             "2. Solid line = cut line. Dashed line = finished edge. The gap between them is a 1/4 in tuck-under allowance",
             "    where a piece sits beneath its neighbor. No other seam allowance is needed.",
             "3. Rough-cut outside the line, fuse to the wrong side of the fabric, cut exactly on the line, peel the paper.",
             "4. Position pieces on the garment in stacking order using page 2, then fuse. Use a press cloth and test the iron.",
             "5. Prewash the garment and fabrics as you will launder the finished piece. Check the fiber content before fusing.",
             "6. Back the design with stabilizer before stitching. Cut-away is the safe choice for stretchy sweatshirt fleece.",
             "7. Blanket stitch (or satin stitch) around every edge, half of each stitch on the shape and half on the garment.",
             "    Pivot needle-down at corners. Remove stabilizer slowly so the stitches are not pulled."]
    c.setFont("Helvetica", 9.5)
    for s in steps:
        c.drawString(M, yy, s); yy -= 13.5
    c.setFont("Helvetica-Oblique", 8.5)
    c.drawString(M, yy - 8, d.get("footer_note", "Test with the first tile before cutting fabric."))
    c.showPage()


def page_placement(c, d):
    W, H = d["width_in"], d["height_in"]; pieces = d["pieces"]
    sc = d.get("placement_scale", 0.60)
    c.setFont("Helvetica-Bold", 16); c.drawString(M, PH - 52, "Placement guide (right-reading)")
    c.setFont("Helvetica", 9.5)
    c.drawString(M, PH - 68, "Shown at %d%% of actual size. Not for tracing. Use to position pieces on the garment." % (sc * 100))
    ox = (PW - W * 72 * sc) / 2; oy = PH - 100
    tx = lambda x: ox + x * 72 * sc
    ty = lambda y: oy - y * 72 * sc
    for p in pieces:
        c.setFillColor(HexColor(p["fill"])); c.setStrokeColor(black); c.setLineWidth(1)
        c.drawPath(draw_path(c, outline(d, p["key"], "fin"), tx, ty), fill=1, stroke=1)
    for p in pieces:
        cx, cy = centroid(outline(d, p["key"], "fin")); cx += p.get("label_dx_in", 0); cy += p.get("label_dy_in", 0) * 0.9
        c.setFillColor(white if p.get("light_text") else black)
        c.setFont("Helvetica-Bold", 14); c.drawCentredString(tx(cx), ty(cy) - 5, str(p["number"]))
        if not d.get("number_only_labels"):
            c.setFont("Helvetica", 8); c.drawCentredString(tx(cx), ty(cy) - 16, p["name"])
    c.setFillColor(black); c.setFont("Helvetica", 9)
    order = ", ".join("%d %s" % (p["number"], p["name"]) for p in pieces)
    c.drawString(M, 34, "Stacking order: %s." % order)
    c.drawString(M, 22, "Full size %.1f x %.1f in. %s" % (W, H, d.get("placement_note", "")))
    c.showPage()


def pages_tiles(c, d):
    W, H = d["width_in"], d["height_in"]; pieces = d["pieces"]
    OX, OY = d.get("tile_origin_in", [0.5, 0.5])
    cols = max(1, math.ceil((W + OX) / CW)); rows = max(1, math.ceil((H + OY) / CH))
    v, h = join_letters(rows, cols)
    n = 0
    for r in range(rows):
        for cc in range(cols):
            n += 1; c.saveState()
            c.setFont("Helvetica-Bold", 9); c.setFillColor(black)
            c.drawString(M, PH - 16, "Tile %d of %d (row %d, column %d)  -  MIRRORED, trace onto fusible web  -  Print at 100%%" % (n, rows * cols, r + 1, cc + 1))
            c.setFont("Helvetica", 8)
            c.drawString(M, 18, "Actual size. Check:"); c.line(M + 75, 21, M + 147, 21); c.line(M + 75, 18, M + 75, 24); c.line(M + 147, 18, M + 147, 24); c.drawString(M + 152, 18, "= 1 in")
            c.setLineWidth(0.5)
            for px, py in [(M, M), (PW - M, M), (M, PH - M), (PW - M, PH - M)]:
                sx = -1 if px == M else 1; sy = -1 if py == M else 1
                c.line(px, py, px + sx * 14, py); c.line(px, py, px, py + sy * 14)
            c.setFont("Helvetica-Bold", 10)
            if cc < cols - 1: c.drawString(PW - M + 4, PH / 2, ">> %s" % v[(r, cc)])
            if cc > 0: c.drawString(M - 28, PH / 2, "%s <<" % v[(r, cc - 1)])
            if r < rows - 1: c.drawCentredString(PW / 2, M - 12, "v  %s" % h[(r, cc)])
            if r > 0: c.drawCentredString(PW / 2, PH - M + 5, "^  %s" % h[(r - 1, cc)])
            clip = c.beginPath(); clip.rect(M, M, CW * 72, CH * 72); c.clipPath(clip, stroke=0, fill=0)
            tx = lambda x, cc=cc: M + ((W - x) + OX - cc * CW) * 72      # mirrored
            ty = lambda y, r=r: PH - M - (y + OY - r * CH) * 72
            for p in pieces:
                c.setStrokeColor(HexColor("#888888")); c.setLineWidth(0.8); c.setDash(3, 2)
                c.drawPath(draw_path(c, outline(d, p["key"], "fin"), tx, ty), stroke=1, fill=0)
                c.setDash(); c.setStrokeColor(black); c.setLineWidth(1.3)
                c.drawPath(draw_path(c, outline(d, p["key"], "cut"), tx, ty), stroke=1, fill=0)
            for p in pieces:
                cx, cy = centroid(outline(d, p["key"], "cut")); cx += p.get("label_dx_in", 0); cy += p.get("label_dy_in", 0)
                c.setFillColor(black); c.setFont("Helvetica-Bold", 15); c.drawCentredString(tx(cx), ty(cy) - 4, str(p["number"]))
                if not d.get("number_only_labels"):
                    c.setFont("Helvetica", 9); c.drawCentredString(tx(cx), ty(cy) - 16, "%s  (cut %d)" % (p["name"], p.get("qty", 1)))
                if not d.get("number_only_labels"):
                    c.setFont("Helvetica", 7.5); c.drawCentredString(tx(cx), ty(cy) - 26, p["fabric"])
            c.restoreState(); c.showPage()
    return rows * cols


def page_small(c, d):
    W, H = d["width_in"], d["height_in"]; pieces = d["pieces"]; sc = d.get("small_scale", 0.6)
    c.setFont("Helvetica-Bold", 12)
    c.drawString(M, PH - 30, "Small size (%d%%)  -  MIRRORED, trace onto fusible web  -  Print at 100%% (Actual Size)" % round(sc * 100))
    c.setFont("Helvetica", 9)
    c.drawString(M, PH - 44, "This sheet is already reduced. Tuck-under allowances are reduced with it. Solid = cut line, dashed = finished edge.")
    ox = (PW - W * sc * 72) / 2; oy = PH - 70
    tx = lambda x: ox + (W - x) * 72 * sc
    ty = lambda y: oy - y * 72 * sc
    for p in pieces:
        c.setStrokeColor(HexColor("#888888")); c.setLineWidth(0.7); c.setDash(3, 2)
        c.drawPath(draw_path(c, outline(d, p["key"], "fin"), tx, ty), stroke=1, fill=0)
        c.setDash(); c.setStrokeColor(black); c.setLineWidth(1.1)
        c.drawPath(draw_path(c, outline(d, p["key"], "cut"), tx, ty), stroke=1, fill=0)
    for p in pieces:
        cx, cy = centroid(outline(d, p["key"], "cut")); cx += p.get("label_dx_in", 0); cy += p.get("label_dy_in", 0)
        c.setFillColor(black); c.setFont("Helvetica-Bold", 13); c.drawCentredString(tx(cx), ty(cy) - 4, str(p["number"]))
        if not d.get("number_only_labels"):
            c.setFont("Helvetica", 8); c.drawCentredString(tx(cx), ty(cy) - 14, "%s (cut %d)" % (p["name"], p.get("qty", 1)))
    c.setFont("Helvetica", 8)
    c.drawString(M, 18, "Actual size. Check:"); c.line(M + 75, 21, M + 147, 21); c.line(M + 75, 18, M + 75, 24); c.line(M + 147, 18, M + 147, 24)
    c.drawString(M + 152, 18, "= 1 in. Small design: %.1f x %.1f in." % (W * sc, H * sc))
    c.showPage()


def write_svg(d, path):
    W, H = d["width_in"], d["height_in"]; S = 100
    def dd(pts): return "M" + " L".join("%.1f,%.1f" % (x * S, y * S) for x, y in pts) + " Z"
    out = ['<svg xmlns="http://www.w3.org/2000/svg" width="%.3fin" height="%.3fin" viewBox="0 0 %.0f %.0f">' % (W, H, W * S, H * S),
           '<g id="cut-lines" fill="none" stroke="#ff0000" stroke-width="1">']
    for p in d["pieces"]:
        out.append('<path id="%d-%s-cut" d="%s"/>' % (p["number"], p["key"], dd(outline(d, p["key"], "cut"))))
    out.append('</g><g id="finished-edge-reference" fill="none" stroke="#888888" stroke-width="0.8" stroke-dasharray="4 3">')
    for p in d["pieces"]:
        out.append('<path id="%d-%s-finished" d="%s"/>' % (p["number"], p["key"], dd(outline(d, p["key"], "fin"))))
    out.append("</g></svg>")
    Path(path).write_text("\n".join(out))


def main(argv):
    if len(argv) != 2:
        print(__doc__); return 1
    d = load(argv[1]); out = d["_out"]; slug = d["slug"]
    pdf = out / ("%s-template.pdf" % slug)
    c = canvas.Canvas(str(pdf), pagesize=(PW, PH)); c.setTitle(d["title"])
    small = d.get("small_scale") is not None
    # tile count first, so page 1 can cite page numbers
    W, H = d["width_in"], d["height_in"]; OX, OY = d.get("tile_origin_in", [0.5, 0.5])
    ntiles = max(1, math.ceil((W + OX) / CW)) * max(1, math.ceil((H + OY) / CH))
    page_instructions(c, d, ntiles, small)
    page_placement(c, d)
    pages_tiles(c, d)
    if small: page_small(c, d)
    c.save()
    write_svg(d, out / ("%s-pieces.svg" % slug))
    if shutil.which("pdftoppm"):
        tmp = out / "_p2"
        subprocess.run(["pdftoppm", "-r", "70", "-f", "2", "-l", "2", "-png", str(pdf), str(tmp)], check=True)
        got = next(out.glob("_p2*.png")); got.replace(out / "preview.png")
        try:  # crop the preview to the design, dropping the page title and footer text
            from PIL import Image
            k = 70 / 72.0; sc = d.get("placement_scale", 0.60); pad = 12
            ox = (PW - W * 72 * sc) / 2; top = 100
            box = (int((ox) * k) - pad, int(top * k) - pad,
                   int((ox + W * 72 * sc) * k) + pad, int((top + H * 72 * sc) * k) + pad)
            im = Image.open(out / "preview.png"); im.crop(box).save(out / "preview.png")
        except ImportError:
            pass
    print("wrote", pdf.name, "and", "%s-pieces.svg" % slug)
    return 0


if __name__ == "__main__":
    sys.exit(main(sys.argv))
