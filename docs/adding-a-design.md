# Adding a design

## 1. Make the folder
Pick the category folder under `templates/`, then create a folder named for the design in lowercase with hyphens:

```
templates/seasonal/fall-halloween-thanksgiving/pumpkin-patch/
  source/pattern.json
```

## 2. Write pattern.json
The file holds the finished size and the traced outlines in inches. Use `templates/seasonal/winter-holidays/santa-hat-and-beard/source/pattern.json` as the model.

Top-level fields:
- `title`, `slug`, `subtitle`
- `width_in`, `height_in`: overall design size at 100%
- `tile_origin_in`: `[x, y]` offset of the design on the tiled sheet. Choose values that keep labels and small pieces off the tile joins.
- `placement_scale`: optional, size of the page 2 guide (default `0.6`)
- `number_only_labels`: optional, `true` for tiny pieces so only the piece number is printed
- `small_scale`: optional, for example `0.6` to add a one-sheet small size
- `placement_note`, `footer_note`
- `pieces`: one entry per piece, in stacking order (bottom layer first), with `key`, `number`, `name`, `fabric`, `note`, `fill` (hex), `light_text`, `label_dx_in` and `label_dy_in` (optional label offsets), `qty`
- `outlines`: for each piece key, `fin` (finished edge) and `cut` (cut line including 1/4 in tuck-under), as lists of `[x, y]` points in inches from the top left of the design

## 3. Render
```
pip install -r tools/requirements.txt
python tools/render_template.py templates/<category>/<slug>/source/pattern.json
```
This writes the PDF, the SVG and `preview.png` next to the design folder contents.

## 4. Add design.json
Copy the Santa `design.json` and edit it: name, category, summary, tags, sizes, piece count, difficulty.

## 5. Add a README
Copy the Santa design README. Keep its first line (Download the PDF, Cut file, Back to the gallery) and write in plain words for sewists: no emojis, no technical terms. Record fabrics, finished size and any notes.

## 6. Rebuild the index
```
python tools/build_index.py
```
This updates the README category table, `templates/INDEX.md`, `GALLERY.md` and `index.html`. Do not edit them by hand.

Designs traced from someone else's sheet are personal use only. Put the source sheet, the rebuild script and a notice under `third-party/`, add a `license` line to the design's `design.json`, and keep the repo private. See `third-party/craft-ideas-weekly/`.

## Tracing a design from a photo
`templates/seasonal/winter-holidays/santa-hat-and-beard/source/photo-pipeline/` holds the scripts used for the Santa design. They are reference code: file paths are hardcoded and need editing for a new photo. The steps are:
1. Find a ruler or other known length in the photo and compute pixels per inch.
2. Segment the design from the garment by color and brightness.
3. Split it into pieces with a seeded watershed, correcting seams by hand where thread confuses it.
4. Smooth each piece outline, then add the 1/4 in tuck-under extension to pieces that sit beneath a neighbor.
5. Convert to inches and write pattern.json.

## Before publishing a design
- Print page 1 alone and confirm the 2 in square.
- Print one tile and check the outlines against the real piece.
- Fuse a test shape on scrap fabric.
- Set `status` in design.json to `tested` once all three are done.

## 7. Check
```
python tools/check_repo.py
```
This fails if a design is missing a file or its README top line, if an emoji slipped in, or if the generated pages are out of date. Fix what it lists, then commit.
