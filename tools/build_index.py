#!/usr/bin/env python3
"""Rebuild the design index in README.md and the gallery page index.html.

Usage (from the repo root):
    python tools/build_index.py

Reads every templates/**/design.json. Run it after adding or changing a design.
"""
import html, json
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
START, END = "<!-- INDEX:START -->", "<!-- INDEX:END -->"


def designs():
    out = []
    for f in sorted((ROOT / "templates").rglob("design.json")):
        d = json.loads(f.read_text())
        d["_dir"] = f.parent.relative_to(ROOT).as_posix()
        out.append(d)
    return out


def readme_table(ds):
    if not ds:
        return "_No designs yet._"
    rows = ["| Design | Category | Size (in) | Pieces | Difficulty | Files |", "|---|---|---|---|---|---|"]
    for d in ds:
        base = "%s/%s" % (d["_dir"], d["slug"])
        rows.append("| [%s](%s/) | %s | %s | %d | %s | [PDF](%s-template.pdf) / [SVG](%s-pieces.svg) |" % (
            d["name"], d["_dir"], d["category"], d["finished_size_in"], d["pieces"], d["difficulty"], base, base))
    return "\n".join(rows)


def category_summary(ds):
    groups = {}
    for d in ds:
        groups.setdefault((d["category"], str(Path(d["_dir"]).parent.as_posix())), []).append(d)
    rows = ["| Category | Designs | Examples |", "|---|---|---|"]
    for (cat, folder), items in sorted(groups.items()):
        ex = ", ".join(i["name"] for i in items[:3]) + (", ..." if len(items) > 3 else "")
        rows.append("| [%s](%s/) | %d | %s |" % (cat, folder, len(items), ex))
    rows.append("")
    rows.append("%d designs in total. Full list with sizes and files: [templates/INDEX.md](templates/INDEX.md)." % len(ds))
    return "\n".join(rows)


def gallery_md(ds, cols=4):
    """Image grid for GitHub: one preview per design, each linking to its folder."""
    groups = {}
    for d in ds:
        groups.setdefault(d["category"], []).append(d)
    EMOJI = {"winter": "🎄", "floral": "🌸", "valentine": "💝", "spring": "🐣", "summer": "🎆", "fall": "🎃", "animal": "🐾", "kid": "🧸", "sport": "⚽", "letter": "🔤"}
    out = ["# 🧵 Pattern Gallery", "", "Tap any picture to open its pattern. Each page has a big **Download the PDF** link at the top.", "", "[Back to the home page](README.md)", ""]
    for cat, items in sorted(groups.items()):
        em = next((v for k, v in EMOJI.items() if k in cat.lower()), "✨")
        out += ["## %s %s" % (em, cat), "", "<table>"]
        for i in range(0, len(items), cols):
            out.append("<tr>")
            for d in items[i:i + cols]:
                out.append('<td align="center" width="%d%%"><a href="%s/"><img src="%s/preview.png" width="170" alt="%s"></a><br><a href="%s/">%s</a><br><sub>%s in, %d pieces</sub></td>' % (
                    100 // cols, d["_dir"], d["_dir"], html.escape(d["name"]), d["_dir"], html.escape(d["name"]),
                    html.escape(d["finished_size_in"]), d["pieces"]))
            out.append("</tr>")
        out += ["</table>", ""]
    return "\n".join(out)


def gallery(ds):
    cards = []
    for d in ds:
        base = "%s/%s" % (d["_dir"], d["slug"])
        tags = " ".join('<span class="tag">%s</span>' % html.escape(t) for t in d.get("tags", []))
        cards.append(
            '<article class="card" data-cat="%s">'
            '<a href="%s/"><img src="%s/preview.png" alt="%s preview" loading="lazy"></a>'
            "<h2>%s</h2><p class=\"meta\">%s &middot; %s in &middot; %d pieces &middot; %s</p>"
            "<p>%s</p><p>%s</p>"
            '<p class="dl"><a href="%s-template.pdf">PDF pattern</a> <a href="%s-pieces.svg">SVG cut file</a></p></article>' % (
                html.escape(d["category"]), d["_dir"], d["_dir"], html.escape(d["name"]), html.escape(d["name"]),
                html.escape(d["category"]), html.escape(d["finished_size_in"]), d["pieces"], html.escape(d["difficulty"]),
                html.escape(d.get("summary", "")), tags, base, base))
    cats = sorted({d["category"] for d in ds})
    buttons = '<button data-filter="all" class="on">All</button>' + "".join(
        '<button data-filter="%s">%s</button>' % (html.escape(c), html.escape(c)) for c in cats)
    page = """<!doctype html>
<html lang="en"><head><meta charset="utf-8"><meta name="viewport" content="width=device-width,initial-scale=1">
<title>Applique Template Library</title>
<style>
:root{--bg:#faf7f2;--ink:#2b2622;--mut:#6d655d;--card:#fff;--line:#e4ddd2;--acc:#a8362e}
@media (prefers-color-scheme:dark){:root{--bg:#1d1a17;--ink:#f1ece4;--mut:#a79e93;--card:#272320;--line:#3a342f;--acc:#e0766d}}
*{box-sizing:border-box}body{margin:0;background:var(--bg);color:var(--ink);font:16px/1.5 system-ui,sans-serif}
header{padding:2.5rem 1.25rem 1rem;max-width:1100px;margin:auto}h1{margin:0;font-size:1.9rem}
header p{color:var(--mut);margin:.3rem 0 1rem}
nav{display:flex;flex-wrap:wrap;gap:.5rem}nav button{border:1px solid var(--line);background:var(--card);color:var(--ink);
padding:.35rem .8rem;border-radius:999px;cursor:pointer;font:inherit}nav button.on{background:var(--acc);border-color:var(--acc);color:#fff}
main{max-width:1100px;margin:auto;padding:1rem 1.25rem 3rem;display:grid;grid-template-columns:repeat(auto-fill,minmax(260px,1fr));gap:1.25rem}
.card{background:var(--card);border:1px solid var(--line);border-radius:12px;padding:1rem}
.card img{width:100%;aspect-ratio:4/3;object-fit:contain;background:#fff;border-radius:8px}
.card h2{font-size:1.1rem;margin:.7rem 0 .1rem}.meta{color:var(--mut);font-size:.85rem;margin:0 0 .4rem}
.tag{display:inline-block;font-size:.75rem;border:1px solid var(--line);border-radius:999px;padding:0 .5rem;margin:0 .25rem .25rem 0;color:var(--mut)}
.dl a{color:var(--acc);margin-right:.9rem;font-weight:600;text-decoration:none}
footer{max-width:1100px;margin:auto;padding:0 1.25rem 2rem;color:var(--mut);font-size:.85rem}
</style></head><body>
<header><h1>Applique Template Library</h1>
<p>Print-ready fusible applique patterns for shirts, sweaters and quilts. Print at 100% and check the test square first.</p>
<nav>%BUTTONS%</nav></header>
<main id="grid">%CARDS%</main>
<footer>Released under CC0 1.0 (public domain), except the Craft Ideas Weekly designs, which are personal use only. See LICENSE and third-party/. <a href="docs/printing-guide.md">Printing guide</a></footer>
<script>
document.querySelectorAll('nav button').forEach(function(b){b.addEventListener('click',function(){
document.querySelectorAll('nav button').forEach(function(x){x.classList.remove('on')});b.classList.add('on');
var f=b.dataset.filter;document.querySelectorAll('.card').forEach(function(c){c.style.display=(f==='all'||c.dataset.cat===f)?'':'none'})})});
</script></body></html>"""
    return page.replace("%BUTTONS%", buttons).replace("%CARDS%", "\n".join(cards))


def main():
    ds = designs()
    readme = (ROOT / "README.md").read_text()
    a, b = readme.index(START) + len(START), readme.index(END)
    (ROOT / "README.md").write_text(readme[:a] + "\n" + category_summary(ds) + "\n" + readme[b:])
    (ROOT / "GALLERY.md").write_text(gallery_md(ds) + "\n")
    (ROOT / "templates" / "INDEX.md").write_text("# All designs\n\nEvery design with its finished size, number of pieces and download links. For pictures, see the [gallery](../GALLERY.md).\n\n" + readme_table(ds).replace("](templates/", "](") .replace("(%s" % "templates/", "(") + "\n")
    (ROOT / "index.html").write_text(gallery(ds))
    print("indexed %d design(s)" % len(ds))


if __name__ == "__main__":
    main()
