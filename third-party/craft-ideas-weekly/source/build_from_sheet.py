#!/usr/bin/env python3
"""Rebuild every design from this sheet (source/original-sheet.pdf) into templates/.

Usage (from the repo root):  python third-party/craft-ideas-weekly/source/build_from_sheet.py

The sheet is vector line art at true size on US letter. Each closed outline is a piece.
Pieces are found as the white regions enclosed by the lines, then written to
<slug>/source/pattern.json (inches) and rendered with tools/render_template.py.
Stacking order and names are set in DESIGNS below. Edit and rerun to change them.
Personal use only: the source sheet is (c) Craft Ideas Weekly, LLC.
"""
import json, math, os, subprocess, sys, tempfile
from pathlib import Path
import cv2, numpy as np
from scipy.ndimage import distance_transform_edt, gaussian_filter1d

HERE = Path(__file__).resolve().parent
ROOT = HERE.parents[2]
NOTICE = HERE.parent / "NOTICE.md"
FLORAL = {"scalloped-flower"}
DPI = 200
E = lambda k: cv2.getStructuringElement(cv2.MORPH_ELLIPSE, (k, k))
PALETTE = ["#F2B8C6", "#B8D8F2", "#CDE8B5", "#F6E0A0", "#D5C2EB", "#F4C7A6", "#A9DCD3", "#E3E3E3", "#EFB3B3"]

# (slug, title, page, tuck, [(region id or (x_px, y_px) seed, key, name), ...] bottom layer first, tags)
DESIGNS = [
 ("christmas-tree-tiers", "Christmas Tree Tiers", 1, True, [(11, "skirt", "Bottom skirt"), (10, "lower", "Lower tier"), (8, "middle", "Middle tier"), (2, "top", "Top tier")], ["christmas", "tree"]),
 ("star-patchwork", "Patchwork Star", 1, False, [(3, "p1", "Point 1"), (4, "p2", "Point 2"), (7, "p3", "Point 3"), (9, "p4", "Point 4"), (6, "p5", "Point 5"), (5, "center", "Center")], ["christmas", "star"]),
 ("stencil-tree", "Stencil Tree", 1, True, [(12, "tree", "Tree")], ["christmas", "tree", "one piece"]),
 ("ornament-small", "Small Ornament", 1, True, [(14, "ball", "Ball"), (13, "cap", "Cap")], ["christmas", "ornament"]),
 ("ornament-large", "Large Ornament", 1, True, [(16, "ball", "Ball"), (15, "cap", "Cap")], ["christmas", "ornament"]),
 ("bow-a", "Bow A", 2, True, [(2, "bow", "Bow")], ["christmas", "bow", "gift", "one piece"]),
 ("bow-b", "Bow B", 2, True, [(5, "bow", "Bow")], ["christmas", "bow", "gift", "one piece"]),
 ("circle-with-center", "Circle with Center", 2, True, [((1020, 800), "ring", "Outer ring"), (4, "center", "Center")], ["christmas", "wreath", "circle"]),
 ("scalloped-flower", "Scalloped Flower", 2, True, [((1040, 1520), "petals", "Petals"), (12, "center", "Center")], ["flower", "scalloped"]),
 ("gift-stack", "Gift Stack", 2, False, [(i, "g%d" % i, "Panel %d" % n) for n, i in enumerate([9, 7, 11, 10, 13, 14, 15, 16, 8], 1)], ["christmas", "gift", "present"]),
 ("candy-cane-a", "Candy Cane A", 3, False, [(2, "s1", "Stripe 1"), (3, "s2", "Stripe 2"), (4, "s3", "Stripe 3"), (8, "s4", "Stripe 4"), (11, "s5", "Stripe 5")], ["christmas", "candy cane"]),
 ("candy-cane-b", "Candy Cane B", 3, False, [(5, "s1", "Stripe 1"), (6, "s2", "Stripe 2"), (7, "s3", "Stripe 3"), (9, "s4", "Stripe 4"), (10, "s5", "Stripe 5")], ["christmas", "candy cane"]),
 ("santa-hat-a", "Santa Hat A", 3, True, [(12, "hat", "Hat"), (16, "cuff", "Cuff"), (13, "pom", "Pom-pom")], ["christmas", "santa", "hat"]),
 ("santa-hat-b", "Santa Hat B", 3, True, [(15, "hat", "Hat"), (17, "cuff", "Cuff"), (14, "pom", "Pom-pom")], ["christmas", "santa", "hat"]),
 ("reindeer-front", "Reindeer Front", 4, True, [(2, "antlr", "Right antler"), (3, "antll", "Left antler"), (7, "body", "Body and legs"), (6, "ear", "Ear"), (5, "head", "Head"), (10, "chest", "Chest patch")], ["christmas", "reindeer"]),
 ("reindeer-profile-a", "Reindeer Profile A", 4, True, [(4, "antler", "Antler"), (12, "body", "Body and legs"), (11, "tail", "Tail"), (8, "head", "Head"), (9, "ear", "Ear")], ["christmas", "reindeer"]),
 ("reindeer-profile-b", "Reindeer Profile B", 4, True, [(13, "antler", "Antler"), (17, "body", "Body and legs"), (16, "tail", "Tail"), (14, "head", "Head"), (15, "ear", "Ear")], ["christmas", "reindeer"]),
]


def regions(png):
    g = cv2.imread(str(png), 0)
    m = (g < 170).astype(np.uint8); m[:int(1.0 * DPI)] = 0          # drop the header text
    mc = cv2.morphologyEx(m, cv2.MORPH_CLOSE, E(7))
    n, lab, st, cen = cv2.connectedComponentsWithStats((1 - mc).astype(np.uint8), connectivity=4)
    return n, lab, st


def contour(mask, step=3.0, sig=1.6):
    cs, _ = cv2.findContours(mask.astype(np.uint8), cv2.RETR_EXTERNAL, cv2.CHAIN_APPROX_NONE)
    c = max(cs, key=cv2.contourArea)[:, 0, :].astype(float)
    seg = np.hypot(*np.diff(np.vstack([c, c[:1]]), axis=0).T); s = np.concatenate([[0], np.cumsum(seg)])
    t = np.arange(0, s[-1], step); cc = np.vstack([c, c[:1]])
    return np.stack([gaussian_filter1d(np.interp(t, s, cc[:, 0]), sig, mode="wrap"),
                     gaussian_filter1d(np.interp(t, s, cc[:, 1]), sig, mode="wrap")], 1)


def build(slug, title, page, tuck, items, tags, pages):
    n, lab, st = pages[page]
    fin = {}
    for rid, key, name in items:
        if isinstance(rid, tuple): rid = int(lab[rid[1], rid[0]])
        m = (lab == rid).astype(np.uint8)
        fin[key] = cv2.dilate(m, E(5)) > 0 if False else m > 0
    # grow each region half a line width so neighbours meet at the line center
    grown = {k: cv2.dilate(v.astype(np.uint8), E(5)) > 0 for k, v in fin.items()}
    owners = {}
    for k, v in fin.items():
        grown[k] = grown[k] & ~np.any([fin[o] for o in fin if o != k], axis=0) if len(fin) > 1 else grown[k]
    fin = grown
    keys = [k for _, k, _ in items]
    names = {k: nm for _, k, nm in items}
    if tuck == "area":
        keys.sort(key=lambda k: -int(fin[k].sum()))
    allm = np.any([fin[k] for k in keys], axis=0)
    ys, xs = np.nonzero(allm); x0, y0, x1, y1 = xs.min(), ys.min(), xs.max(), ys.max()
    W, H = (x1 - x0) / DPI, (y1 - y0) / DPI
    d = int(0.25 * DPI); dil_big = lambda m: cv2.dilate(m.astype(np.uint8), E(2 * d + 1)) > 0
    dil_small = lambda m: cv2.dilate(m.astype(np.uint8), E(9)) > 0
    cut = {k: fin[k].copy() for k in keys}
    over, under = {k: [] for k in keys}, {k: [] for k in keys}
    if tuck:
        for i, lo in enumerate(keys):
            for up in keys[i + 1:]:
                if (dil_small(fin[lo]) & fin[up]).any():
                    cut[lo] = cut[lo] | (dil_big(fin[lo]) & fin[up])
                    under[lo].append(up); over[up].append(lo)
    else:
        for i, lo in enumerate(keys):
            for up in keys[i + 1:]:
                if (dil_small(fin[lo]) & fin[up]).any(): over[up].append(lo); over[lo].append(up)
    inch = lambda c: np.stack([(c[:, 0] - x0) / DPI, (c[:, 1] - y0) / DPI], 1)
    G = {k: {"fin": inch(contour(fin[k])), "cut": inch(contour(cut[k]))} for k in keys}
    pieces = []
    for num, k in enumerate(keys, 1):
        dt = distance_transform_edt(cut[k]); yy, xx = np.unravel_index(np.argmax(dt), dt.shape)
        pole = np.array([(xx - x0) / DPI, (yy - y0) / DPI]); cen = G[k]["cut"].mean(0)
        if tuck:
            bits = []
            if over[k]: bits.append("Sits over " + ", ".join(names[o].lower() for o in over[k]))
            if under[k]: bits.append("tucks under " + ", ".join(names[o].lower() for o in under[k]))
            note = "; ".join(bits).capitalize() if bits else "Bottom layer"
        else:
            note = "Butts against " + ", ".join(names[o].lower() for o in over[k]) if over[k] else "Single piece"
        pieces.append({"key": k, "number": num, "name": names[k], "fabric": "Any", "note": note,
                       "fill": PALETTE[(num - 1) % len(PALETTE)], "light_text": False,
                       "label_dx_in": round(float(pole[0] - cen[0]), 3), "label_dy_in": round(float(pole[1] - cen[1]), 3), "qty": 1})
    ox = max(0.0, math.floor((7.5 - W) / 2 * 10) / 10); oy = max(0.0, math.floor((10 - H) / 2 * 10) / 10)
    r = lambda a: [[round(float(x), 3), round(float(y), 3)] for x, y in a]
    pj = {"title": title + " Applique Template", "slug": slug,
          "subtitle": "%d-piece raw-edge fusible applique." % len(keys),
          "width_in": round(W, 2), "height_in": round(H, 2), "tile_origin_in": [ox, oy],
          "placement_scale": math.floor(min(1.0, 7.0 / W, 8.0 / H) * 20) / 20,
          "number_only_labels": bool(min(W, H) < 2.2),
          "placement_note": "Center on the garment.",
          "footer_note": "Traced from the Craft Ideas Weekly free sheet. Personal use only. Test the first tile before cutting.",
          "pieces": pieces, "outlines": {k: {"fin": r(G[k]["fin"]), "cut": r(G[k]["cut"])} for k in keys}}
    cat_dir, cat_name = (("florals-and-nature", "Florals and nature") if slug in FLORAL else ("seasonal/winter-holidays", "Seasonal / Winter holidays"))
    out = ROOT / "templates" / cat_dir / slug; (out / "source").mkdir(parents=True, exist_ok=True)
    (out / "source" / "pattern.json").write_text(json.dumps(pj, separators=(",", ":")))
    diff = "Easy" if len(keys) <= 4 else "Medium" if len(keys) <= 7 else "Hard"
    (out / "design.json").write_text(json.dumps({
        "name": title, "slug": slug, "category": cat_name, "license": "Personal use only (Craft Ideas Weekly free sheet). Not CC0.",
        "summary": "%d-piece applique from the Craft Ideas Weekly free Christmas sheet. Personal use only, not for resale." % len(keys),
        "tags": tags + ["personal use", "raw-edge fusible"], "finished_size_in": "%.1f x %.1f" % (W, H), "pieces": len(keys),
        "difficulty": diff, "method": "Raw-edge fusible with blanket stitch", "status": "tested-print-pending", "added": "2026-12-22"}, indent=2) + "\n")
    rows = "\n".join("| %d | %s | %s |" % (p["number"], p["name"], p["note"]) for p in pieces)
    (out / "README.md").write_text("""# %s

**[⬇️ Download the PDF](%s-template.pdf?raw=true)** &nbsp;·&nbsp; [Cut file (SVG)](%s-pieces.svg?raw=true) &nbsp;·&nbsp; [Back to the gallery](%s)

%d-piece raw-edge fusible applique from the free Craft Ideas Weekly Christmas sheet. **Personal use only. Not for resale. Not CC0.** See [the notice](%s).

| | |
|---|---|
| Finished size | %.1f x %.1f in (as printed on the source sheet, assuming it was printed at 100%%) |
| Pieces | %d |
| Method | Raw-edge fusible, blanket stitch |
| Status | Print and fuse test pending |

![Placement guide](preview.png)

## Files
- [%s-template.pdf](%s-template.pdf): instructions and test square, placement guide, mirrored tracing tile, one-page layout.
- [%s-pieces.svg](%s-pieces.svg): right-reading cut file at true size.

## Pieces (bottom layer first)
| # | Piece | Notes |
|---|---|---|
%s

## Notes
- The source sheet shows only outlines. Stacking order and which piece tucks under which were set by me from the artwork. If a piece is on the wrong layer, change the order in `build_from_sheet.py` and rerun it.
- Where pieces only butt together, nothing tucks under. Add 1/4 in under any edge you want to overlap.
""" % (title, slug, slug, os.path.relpath(ROOT / "GALLERY.md", out).replace(os.sep, "/"), len(keys), os.path.relpath(NOTICE, out).replace(os.sep, "/"), W, H, len(keys), slug, slug, slug, slug, rows))
    subprocess.run([sys.executable, str(ROOT / "tools" / "render_template.py"), str(out / "source" / "pattern.json")], check=True)
    return slug, len(keys), round(W, 1), round(H, 1)


def main():
    tmp = Path(tempfile.mkdtemp())
    subprocess.run(["pdftoppm", "-r", str(DPI), "-gray", "-png", str(HERE / "original-sheet.pdf"), str(tmp / "pg")], check=True)
    pages = {p: regions(next(tmp.glob("pg-%d.png" % p))) for p in (1, 2, 3, 4)}
    for cfg in DESIGNS:
        print(build(*cfg, pages))


if __name__ == "__main__":
    main()
