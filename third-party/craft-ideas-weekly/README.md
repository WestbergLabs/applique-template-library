# Craft Ideas Weekly free Christmas sheet

Personal use only. Not CC0. Read [NOTICE.md](NOTICE.md) first.

Seventeen shapes from the four-page free sheet, filed in `templates/seasonal/winter-holidays/` (the flower is in `templates/florals-and-nature/`). Each is rebuilt as a Mara-format pattern (instructions and test square, placement guide, mirrored tracing tile, PDF plus SVG cut file). Sizes are as printed on the sheet.

| Page | Designs |
|---|---|
| 1 | christmas-tree-tiers, star-patchwork, stencil-tree, ornament-small, ornament-large |
| 2 | bow-a, bow-b, circle-with-center, scalloped-flower, gift-stack |
| 3 | candy-cane-a, candy-cane-b, santa-hat-a, santa-hat-b |
| 4 | reindeer-front, reindeer-profile-a, reindeer-profile-b |

## Rebuilding
`python third-party/craft-ideas-weekly/source/build_from_sheet.py` regenerates every design from `source/original-sheet.pdf`. Change names, stacking order or tuck-under rules in the `DESIGNS` list at the top of that script.

## Judgment calls
- The sheet has outlines only. I set the stacking order from the artwork (caps over balls, cuffs over hats, heads over bodies and antlers).
- Candy canes, the star and the gift stack are pieced from butted panels, so nothing tucks under. Add 1/4 in under any edge you want to overlap.
- The small circle and flower centers are treated as separate pieces on top, and the outer shape runs under them.
- Piece names for ears, tails and chest patches are my reading of the artwork.
