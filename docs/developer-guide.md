# Developer guide

Technical notes for people maintaining or extending the library. Sewing instructions are in the [printing guide](printing-guide.md) and [applique basics](applique-basics.md).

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

## Adding a design

See [adding-a-design.md](adding-a-design.md). The short version: put traced outlines in `source/pattern.json`, run `python tools/render_template.py <path to pattern.json>`, add a `design.json`, then run `python tools/build_index.py`. That rebuilds the README category table, `templates/INDEX.md`, `GALLERY.md` and `index.html`.

## Redeploying the assistant

The applique mentor persona and all rules used to build these templates are saved in [studio/](../studio/README.md), so the workflow can be restored on any machine or AI account.

## Keeping the front door consistent

The home page is written for sewists. Rules are in `studio/HOUSE-RULES.md` under "Look and voice". Two scripts keep it from drifting:

- `python tools/build_banner.py` rebuilds `docs/images/banner.png` (edit `FEATURED` to change the three designs shown).
- `python tools/check_repo.py` fails on emojis, missing design files, a design README without its top line, and generated pages that are out of date. Run it before every push.

## Publishing the interactive gallery

In the repo settings, open Pages and publish from the `main` branch, root folder. The gallery is `index.html`. Pages on a private repo needs a paid GitHub plan. `GALLERY.md` works without Pages.

## License

Released under CC0 1.0 Universal, a public domain dedication. See [LICENSE](../LICENSE).

**Exception:** 17 designs traced from the Craft Ideas Weekly free sheet are personal use only and not CC0. They are listed in [third-party/craft-ideas-weekly](../third-party/craft-ideas-weekly/README.md). Keep this repository private while they are present.
