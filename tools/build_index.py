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
    out = ["# Pattern Gallery", "", "Tap any picture to open its pattern. Each page has a big **Download the PDF** link at the top.", "", "[Back to the home page](README.md)", ""]
    for cat, items in sorted(groups.items()):
        out += ["## %s" % cat, "", "<table>"]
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
        cards.append(
            '<article class="card" data-cat="%s">'
            '<a class="pic" href="%s/"><img src="%s/preview.png" alt="%s" loading="lazy"></a>'
            '<div class="body"><h2><a href="%s/">%s</a></h2>'
            '<p class="meta">%s in &middot; %d pieces &middot; %s</p>'
            '<p class="sum">%s</p>'
            '<p class="dl"><a class="btn" href="%s-template.pdf">Download the PDF</a>'
            '<a class="alt" href="%s-pieces.svg">Cut file</a></p></div></article>' % (
                html.escape(d["category"]), d["_dir"], d["_dir"], html.escape(d["name"]), d["_dir"], html.escape(d["name"]),
                html.escape(d["finished_size_in"]), d["pieces"], html.escape(d["difficulty"]),
                html.escape(d.get("summary", "")), base, base))
    cats = sorted({d["category"] for d in ds})
    buttons = '<button data-filter="all" class="on">All patterns</button>' + "".join(
        '<button data-filter="%s">%s</button>' % (html.escape(c), html.escape(c)) for c in cats)
    page = """<!doctype html>
<html lang="en"><head><meta charset="utf-8"><meta name="viewport" content="width=device-width,initial-scale=1">
<title>Applique Template Library</title>
<link rel="preconnect" href="https://fonts.googleapis.com"><link rel="preconnect" href="https://fonts.gstatic.com" crossorigin>
<link href="https://fonts.googleapis.com/css2?family=DM+Sans:wght@400;500;700&family=Lora:wght@600;700&display=swap" rel="stylesheet">
<style>
:root{--bg:#f4ecdf;--paper:#fffdf9;--ink:#3b2b25;--mut:#7a665c;--line:#e3d6c3;--acc:#b5523b;--acc2:#7f9a7b}
@media (prefers-color-scheme:dark){:root{--bg:#211a17;--paper:#2b2320;--ink:#f3eadf;--mut:#b5a595;--line:#43372f;--acc:#e08a70;--acc2:#93ad8f}}
*{box-sizing:border-box}body{margin:0;background:var(--bg);color:var(--ink);font:17px/1.6 "DM Sans",system-ui,sans-serif}
a{color:inherit}
.wrap{max-width:1120px;margin:0 auto;padding:0 1.25rem}
.hero{padding:2.5rem 0 1rem}
.frame{border:3px dashed var(--acc);border-radius:6px;padding:2.2rem 2rem;text-align:center;background:transparent}
h1{font:700 clamp(2.1rem,6vw,3.4rem)/1.1 Lora,Georgia,serif;margin:0 0 .5rem}
.tag{font-size:1.15rem;color:var(--mut);margin:0}
.steps{display:grid;grid-template-columns:repeat(auto-fit,minmax(220px,1fr));gap:1rem;margin:1.5rem 0 0;padding:0;list-style:none;counter-reset:s;text-align:left}
.steps li{counter-increment:s;background:var(--paper);border:1px solid var(--line);border-radius:8px;padding:1rem 1.1rem 1rem 3.2rem;position:relative}
.steps li:before{content:counter(s);position:absolute;left:1rem;top:.85rem;width:1.7rem;height:1.7rem;border-radius:50%;background:var(--acc);color:#fff;font-weight:700;text-align:center;line-height:1.7rem;font-size:.95rem}
nav{display:flex;flex-wrap:wrap;gap:.5rem;margin:1.75rem 0 1.25rem}
nav button{font:inherit;font-size:.95rem;border:1px solid var(--line);background:var(--paper);color:var(--ink);border-radius:999px;padding:.4rem 1rem;cursor:pointer}
nav button.on{background:var(--ink);color:var(--bg);border-color:var(--ink)}
#grid{display:grid;grid-template-columns:repeat(auto-fill,minmax(250px,1fr));gap:1.25rem;padding-bottom:2rem}
.card{background:var(--paper);border:1px solid var(--line);border-radius:10px;overflow:hidden;display:flex;flex-direction:column}
.pic{display:flex;align-items:center;justify-content:center;background:#fff;height:240px;padding:.75rem;border-bottom:1px dashed var(--line)}
.pic img{max-width:100%;max-height:100%;object-fit:contain}
.body{padding:1rem 1.1rem 1.2rem;display:flex;flex-direction:column;flex:1}
.card h2{font:700 1.25rem/1.25 Lora,Georgia,serif;margin:0 0 .25rem}.card h2 a{text-decoration:none}
.meta{color:var(--mut);font-size:.88rem;margin:0 0 .5rem}.sum{font-size:.95rem;margin:0 0 1rem;flex:1}
.dl{display:flex;gap:.6rem;align-items:center;margin:0}
.btn{background:var(--acc);color:#fff;text-decoration:none;font-weight:700;font-size:.92rem;padding:.5rem .9rem;border-radius:6px}
.alt{font-size:.9rem;color:var(--mut)}
footer{border-top:3px dashed var(--line);padding:1.5rem 0 2.5rem;color:var(--mut);font-size:.9rem;text-align:center}
</style></head><body>
<header class="hero"><div class="wrap"><div class="frame">
<h1>Applique Template Library</h1>
<p class="tag">Free patterns to print at home. Trace, fuse, stitch.</p>
<ol class="steps">
<li><b>Pick a pattern.</b> Tap its Download the PDF button.</li>
<li><b>Print page 1 first</b> at Actual Size. The square should measure 2 inches.</li>
<li><b>Trace, fuse, stitch.</b> Page 1 walks you through every step.</li>
</ol></div></div></header>
<main class="wrap"><nav>%BUTTONS%</nav>
<div id="grid">%CARDS%</div></main>
<footer><div class="wrap">New to applique? Read <a href="docs/applique-basics.md">the basics</a> and the <a href="docs/printing-guide.md">printing guide</a>. Most designs are CC0. Designs marked personal use only are not.</div></footer>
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
