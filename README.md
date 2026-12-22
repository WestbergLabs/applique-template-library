# Applique Template Library

Print-ready fusible applique patterns for shirts, sweaters and quilts, from WestbergLabs.

Every design ships as:
- a PDF with instructions, a placement guide, full-size mirrored tracing tiles and an optional small size
- an SVG cut file at true size for cutting machines
- a preview image and a README with fabrics, finished size and notes

Browse the gallery at the GitHub Pages site for this repo, or the index below.

## Designs

<!-- INDEX:START -->
| Design | Category | Size (in) | Pieces | Difficulty | Files |
|---|---|---|---|---|---|
| [Christmas Tree with Star](templates/seasonal/winter-holidays/christmas-tree-with-star/) | Seasonal / Winter holidays | 9.2 x 12.0 | 7 | Medium | [PDF](templates/seasonal/winter-holidays/christmas-tree-with-star/christmas-tree-with-star-template.pdf) / [SVG](templates/seasonal/winter-holidays/christmas-tree-with-star/christmas-tree-with-star-pieces.svg) |
| [Reindeer Face](templates/seasonal/winter-holidays/reindeer-face/) | Seasonal / Winter holidays | 10.1 x 12.0 | 4 | Easy | [PDF](templates/seasonal/winter-holidays/reindeer-face/reindeer-face-template.pdf) / [SVG](templates/seasonal/winter-holidays/reindeer-face/reindeer-face-pieces.svg) |
| [Santa Hat and Beard](templates/seasonal/winter-holidays/santa-hat-and-beard/) | Seasonal / Winter holidays | 11.3 x 14.3 | 5 | Easy to medium | [PDF](templates/seasonal/winter-holidays/santa-hat-and-beard/santa-hat-and-beard-template.pdf) / [SVG](templates/seasonal/winter-holidays/santa-hat-and-beard/santa-hat-and-beard-pieces.svg) |
<!-- INDEX:END -->

## Folder map

```
templates/
  seasonal/
    winter-holidays/   Christmas, snowmen, Santa
    valentines/
    spring-easter/
    summer-patriotic/
    fall-halloween-thanksgiving/
  animals/
  florals-and-nature/
  sports-and-hobbies/
  kids/
  lettering/
  everyday/            designs that suit any time of year
docs/                  printing, applique basics, cardboard templates, adding a design
tools/                 renderer and index builder
studio/                persona and rules backup (redeploy on any machine or AI account)
```

Each design lives in its own folder named for the design:

```
santa-hat-and-beard/
  santa-hat-and-beard-template.pdf
  santa-hat-and-beard-pieces.svg
  preview.png
  design.json          name, category, size, tags (feeds the index)
  README.md            fabrics, notes, status
  source/pattern.json  traced outlines in inches (the build input)
```

## Quick start

1. Open the design's PDF. Print page 1 alone at Actual Size and measure the 2 in square.
2. Print the remaining pages, trim and tape the tiles, then trace each piece onto fusible web.
3. Follow the instructions on page 1 of the PDF.

More detail is in [docs/printing-guide.md](docs/printing-guide.md) and [docs/applique-basics.md](docs/applique-basics.md).

## Redeploying the assistant

The applique mentor persona and all rules used to build these templates are saved in [studio/](studio/README.md), so the workflow can be restored on any machine or AI account.

## Adding a design

See [docs/adding-a-design.md](docs/adding-a-design.md). The short version: put traced outlines in `source/pattern.json`, run `python tools/render_template.py <path to pattern.json>`, add a `design.json`, then run `python tools/build_index.py`.

## Publishing the gallery

In the repo settings, open Pages and publish from the `main` branch, root folder. The gallery is `index.html`.

## License

Released under CC0 1.0 Universal, a public domain dedication. Use the patterns however you like. See [LICENSE](LICENSE).
