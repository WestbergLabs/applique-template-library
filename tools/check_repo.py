#!/usr/bin/env python3
"""Check that the repo still follows its own rules. Exit code 1 if anything is off.

Usage (from the repo root):
    python tools/check_repo.py

Checks:
  1. No emojis in any .md, .html or .py file.
  2. Every design has its PDF, SVG, preview, README and design.json, and the README
     starts with the Download / Cut file / Back to the gallery line.
  3. README.md, GALLERY.md, templates/INDEX.md and index.html are up to date
     (running build_index.py would change nothing).
  4. The README does not list individual designs.
"""
import json, re, subprocess, sys
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
EMOJI = re.compile("[\U0001F300-\U0001FAFF\u2600-\u27BF\u2B50\u2B06\u2705\u274C\uFE0F]")
problems = []


def bad(msg):
    problems.append(msg)


for p in list(ROOT.rglob("*.md")) + list(ROOT.rglob("*.html")) + list(ROOT.rglob("*.py")):
    if ".git" in p.parts:
        continue
    for n, line in enumerate(p.read_text(errors="ignore").splitlines(), 1):
        if EMOJI.search(line):
            bad("emoji in %s line %d" % (p.relative_to(ROOT), n))

for f in sorted((ROOT / "templates").rglob("design.json")):
    d, slug = f.parent, f.parent.name
    for need in ("%s-template.pdf" % slug, "%s-pieces.svg" % slug, "preview.png", "README.md", "source/pattern.json"):
        if not (d / need).exists():
            bad("%s is missing %s" % (d.relative_to(ROOT), need))
    rd = d / "README.md"
    if rd.exists():
        text = rd.read_text()
        lines = text.splitlines()
        if len(lines) < 3 or "Download the PDF" not in lines[2] or "Back to the gallery" not in lines[2]:
            bad("%s README is missing the Download / Back to the gallery line" % d.relative_to(ROOT))
    meta = json.loads(f.read_text())
    label = re.sub(r"\s*/\s*", "/", meta.get("category", "")).lower().replace(" ", "-")
    if label and not d.relative_to(ROOT / "templates").as_posix().startswith(label + "/"):
        bad("%s category field does not match its folder" % d.relative_to(ROOT))

tracked = ["README.md", "GALLERY.md", "templates/INDEX.md", "index.html"]
before = {t: (ROOT / t).read_bytes() for t in tracked}
subprocess.run([sys.executable, str(ROOT / "tools" / "build_index.py")], check=True, stdout=subprocess.DEVNULL)
for t in tracked:
    if (ROOT / t).read_bytes() != before[t]:
        bad("%s was out of date (now rebuilt, please commit it)" % t)

readme = (ROOT / "README.md").read_text()
if len(re.findall(r"templates/[a-z0-9/-]+/[a-z0-9-]+/README\.md", readme)) > 12:
    bad("README.md lists individual designs; keep it to the category table")

if problems:
    print("\n".join(problems))
    sys.exit(1)
print("repo checks passed")
