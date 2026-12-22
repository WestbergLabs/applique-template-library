# Applique Template Library

Print-ready fusible applique patterns for shirts, sweaters and quilts, from WestbergLabs.

Every design ships as:
- a PDF with instructions, a placement guide, full-size mirrored tracing tiles and an optional small size
- an SVG cut file at true size for cutting machines
- a preview image and a README with fabrics, finished size and notes

Browse the gallery on the GitHub Pages site for this repo, pick a category below, or see the [full list](templates/INDEX.md).

## Designs

<!-- INDEX:START -->
| Category | Designs | Examples |
|---|---|---|
| [Florals and nature](templates/florals-and-nature/) | 1 | Scalloped Flower |
| [Seasonal / Winter holidays](templates/seasonal/winter-holidays/) | 19 | Bow A, Bow B, Candy Cane A, ... |

20 designs in total. Full list with sizes and files: [templates/INDEX.md](templates/INDEX.md).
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
third-party/           source sheets, notices and rebuild scripts for patterns that are not CC0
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

**Exception:** 17 designs traced from the Craft Ideas Weekly free sheet are personal use only and not CC0. They are listed in [third-party/craft-ideas-weekly](third-party/craft-ideas-weekly/README.md). Keep this repository private while they are present.
