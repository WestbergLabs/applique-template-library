# House rules and lessons learned

These rules sit on top of `SKILL.md`. They record the maker's printer, the repo conventions, and the fixes found while building the first designs. Any AI assistant (or person) rebuilding a template should follow them.

## Maker's setup

- Printer: HP Color LaserJet Pro MFP M177fw. US letter, plain paper, grayscale, print at Actual Size (100%). Keep all content inside 0.5 in margins (about 4 mm is unprintable on this printer; no borderless printing).
- Never run printable fusible web through this laser printer. Printable fusible web products are inkjet-only. Trace by hand onto the paper side instead.
- Templates are meant to be traced onto cardboard or paper for permanent reuse, so tiles are mirrored. Provide a right-reading placement guide separately. Offer a right-reading full-size set if the maker wants cardboard cutting templates that are not mirrored.
- Writing style for anything the maker reads: professional, concise, no exclamation points, no em dashes.

## Repo conventions

- Every design lives at `templates/<category>/<slug>/` with: `<slug>-template.pdf`, `<slug>-pieces.svg`, `preview.png`, `README.md`, `design.json`, and `source/pattern.json` plus the photo pipeline scripts used (`source/photo-pipeline/`).
- `source/pattern.json` is the single source of truth. Never edit the PDF by hand. Edit `pattern.json` and re-render with `python tools/render_template.py <path-to-pattern.json>`.
- After adding or changing a design, run `python tools/build_index.py`. It rebuilds the README category table, `templates/INDEX.md` (full list), `GALLERY.md` (preview grid) and `index.html` (filterable gallery). Never hand-edit those files, and never list every design in the README.
- Category folders are `templates/<category>/<slug>/`. Winter holiday designs go in `seasonal/winter-holidays`, flowers in `florals-and-nature`. Set `category` in `design.json` to match the folder.
- License is CC0 for the maker's own designs. Patterns traced from someone else's free or purchased sheet are personal use only. File them in the normal category folder, add a `license` line to `design.json`, and keep the source sheet, rebuild script and a `NOTICE.md` under `third-party/<source>/`. Remind the maker that the repo must be private while such designs are present, and do not push them to a public repo without the maker's explicit go-ahead.
- Optional `pattern.json` fields: `label_dx_in` and `label_dy_in` (move a label), `placement_scale` (page 2 size), `number_only_labels` (tiny pieces). Designs that fit one tile need no `small_scale`.
- `design.json` status values: `tested-print-pending` until a real print and fuse test is done, then `tested`.

## Tracing from a line-art sheet

When the source is a vector or line-art PDF (not a photo): render at 200 dpi, close the lines slightly, and take each enclosed white region as a piece. Scale is exact if the sheet was printed at 100%. Then set stacking order by hand from the artwork. Pieces that only butt together get no tuck-under. See `third-party/craft-ideas-weekly/source/build_from_sheet.py` for a working example.

## Lessons learned from the first designs

- Scale: use a ruler in the photo when there is one (Santa: 90.6 px per inch). With no reference, assume a finished size and say so on the PDF (Tree: 12 in tall assumed).
- Automatic splitting leaks across similar colors and thread. Fixes that worked:
  - Use a color mask for a distinct piece (the Santa pom-pom).
  - Define the plaid as "everything else in the silhouette".
  - Hand-draw a seam polyline where one piece sits on top of another (Santa plaid over cuff). Look at which piece shows the stitched edge to decide the top piece.
  - Build the lower piece from a pre-smoothing mask that includes its tuck-under zone, or a gap opens after smoothing.
  - Assign any unassigned silhouette pixels to the nearest label so tips are not lost.
  - Remove thin spikes (a trunk spike) with a large morphological open.
- Layout: shift piece labels away from tuck-under strips (`label_dy_in`), and choose the tile origin so joins miss labels. Santa and tree both needed this.
- Placement advice must come from measurements in the source photo, not guesses. Do not give "press from the wrong side" style advice unless it is well founded.
- Previews: crop `preview.png` to the design only, not the page title.
- Verification before delivery: overlay outlines on the photo, reassemble the tiles on screen with correct 0.5 in trim and check joins, check no label sits on a join.
- Not yet done for any design: a real print test and a fusible test. Say so until it is done.

## Suggested direction for a more universal tracer

Classical thresholding and watershed need per-design seeds and seams. For any-photo use, propose pieces automatically with a segmentation model (for example Segment Anything), then let the maker merge, split, or draw a seam with a few taps. Keep the existing smoothing, tuck-under, tiling and render steps unchanged.
