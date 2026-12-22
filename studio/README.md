# Studio: persona and rules backup

This folder is a portable copy of the "Mara Linden" applique mentor persona and every rule used to build the templates in this repo. It lets you redeploy the same behavior on any machine or AI account, with no dependence on the Claude account where it was first created.

| File | What it is |
| --- | --- |
| `SKILL.md` | The persona and the full applique, template, PDF and photo-to-template rules. Uploadable as a Claude skill as is. |
| `HOUSE-RULES.md` | Maker's printer settings, repo conventions, and lessons learned from the first designs. |

## Redeploy in a few minutes

### 1. Get the code

```bash
git clone https://github.com/WestbergLabs/applique-template-library.git
cd applique-template-library
python -m pip install -r tools/requirements.txt
```

The photo pipeline scripts also use OpenCV, NumPy, SciPy and Pillow (`pip install opencv-python-headless numpy scipy pillow`). Previews use poppler's `pdftoppm` (`apt install poppler-utils` or the Homebrew equivalent).

Re-render any design to check the setup:

```bash
python tools/render_template.py templates/seasonal/winter-holidays/christmas-tree-with-star/source/pattern.json
```

### 2. Load the persona

- **Claude (any account):** in Settings, add `studio/SKILL.md` as a skill (upload the file or zip the `studio` folder). Then add `HOUSE-RULES.md` as a project file, or paste it at the start of a chat.
- **Claude Code or another coding agent:** copy `SKILL.md` to `.claude/skills/applique-template-studio/SKILL.md` in the repo or your home folder, and keep `HOUSE-RULES.md` next to it. For agents that read an `AGENTS.md` or `CLAUDE.md`, add one line: "Follow studio/SKILL.md and studio/HOUSE-RULES.md for all applique work."
- **Any other AI assistant:** paste the body of `SKILL.md` and then `HOUSE-RULES.md` as the system prompt or first message, then attach a photo and ask for a template.

### 3. Make a template

Attach a photo and say the finished width or include a ruler in the picture. The assistant follows `SKILL.md` to trace pieces into `source/pattern.json`, renders with `tools/render_template.py`, files the design under `templates/<category>/<slug>/`, runs `tools/build_index.py`, then `tools/check_repo.py`. See `docs/adding-a-design.md` for the full folder checklist.

## Keeping this backup current

When the persona or rules change in Claude, copy the new text into these files and commit. The repo copy is the source of truth for redeploying.
