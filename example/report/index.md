---
# title and summary are public (index card and lock screen); the rest is encrypted with the page.
title: Example report
summary: An example project page with every kind of element the site has.
subtitle: Every element of a page, each with the lines that write it, made-up data throughout
authors: [A. Author, B. Author]
tags: [example, DISPATCH]
# Every inline code span that is a commit hash, like `c95c7b3340`, links to this URL + the hash.
commits: https://github.com/ITA-Solar/Dispatch-Bifrost/commit/
# draft: true                 # list the project as "in preparation" and do not publish it
# updated: 2026-12-11         # the date on the index card; otherwise the newest file of the project
---

This page is an example: open `content/report/index.md` next to it to see how
each part is written. The figures are made up by `make_media.py` in the same
folder. Replace all of it with your own.

## Text

Plain markdown: **bold**, *italic*, `code`, [links](https://github.com),
lists, tables and HTML such as B<sub>z</sub>. A commit hash in backticks,
`c95c7b3340`, becomes a link to that commit because of `commits:` in the front matter.

| run | grid | what changed |
|---|---|---|
| example.base | 48 km | relaxed convection |
| example.run | 48 km, 24 km band | the band through the chromosphere |

## Figures

A paragraph that holds only an image becomes a numbered figure, and its alt text
becomes the caption, with markdown allowed:

![The vertical field B<sub>z</sub> at z = 0 Mm, *made-up data*.](media/bz.png)

Add `"wide"` after the file name for a figure the width of the page:

![Mean temperature against height in two runs.](media/profile.png "wide")

## Movies

A movie uses the same syntax. It plays muted in a loop while it is on screen; add
`"still"` after the file name to stop that. Movies other than H.264 MP4 are converted
when the site is built, which needs `ffmpeg`.

![B<sub>z</sub> at z = 0 Mm as the made-up field evolves.](media/bz.mp4)

## Comparisons

Two images (or two movies) of the same size, in one frame. Press 1 to 4 for the modes:
slider, blink, side by side, difference.

```compare
a: media/bz.coarse.png | coarse
b: media/bz.fine.png   | fine
mode: slider
caption: The same field on a coarse and a fine grid. Drag the slider.
```

Several comparisons in one row are blocks separated by a line of `---`:

```compare-row
a: media/bz.coarse.png | coarse
b: media/bz.fine.png   | fine
caption: Resolution.
---
a: media/bz.solver_a.png | solver A
b: media/bz.solver_b.png | solver B
mode: blink
caption: Solver. Press b to switch.
```

## A run card

A `run` block is a card with the setup of a run. Type it by hand, or, with the
`runspec.py` tool of Dispatch-Bifrost, `make spec RUN=<run>` writes it from the run's
namelists and snapshots. Empty values and hints after ` # ` are not shown, and
`[Section]` starts a box.

```run
name: example.run
status: running, snapshot 58, t = 18
machine: 8 nodes, 64 ranks
purpose: an example card; every value here is made up
collapsed: no                # yes folds the card

[Box]
size: 24 × 24 × 12 Mm
z range: −2 … 10 Mm
lateral: periodic in x, y

[Grid]
root resolution: 48 km
refinement: 24 km band for −1 ≤ z ≤ 4 Mm, from t = 12

[Numerics]
code: `develop` @ `c95c7b3340`
solver: hllx
time stepping: order 2, local time step per patch

[Physics]
conduction: Spitzer
radiation: LTE, 4 bins
```

## A run log

A `runlog` block shows `content/runlogs/<name>.md` as a card. Write it by hand, one
list item per event, or let `make runlog` add the restarts it finds in the snapshots.

```runlog
name: example.run
collapsed: yes
```
