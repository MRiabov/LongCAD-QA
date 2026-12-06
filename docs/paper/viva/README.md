# Viva deck: example-task figure

The thesis figure ([`../figures/task-example.png`](../figures/task-example.png))
is 1890 x 680, a two-column spread that fits a report page. The viva deck's
content placeholder on the "Evaluate reasoning of LLMs via long-horizon geometry
tasks" slide is 6.75 x 5.33 in -- aspect 1.266, from the deck layout, not from
the dashed preview -- so the wide figure letterboxes to well under half of its
area: the 3D picture lands about 350 px tall on a 2000 px slide.

These figures are the same task, same render, same type, and same badges,
re-composed at the placeholder's aspect so they can be dropped into the box
without scaling.

| File | Layout |
|---|---|
| `task-example-stacked.png` | render on top, one caption band underneath, answer chip at the right; the picture is the hero (recommended) |
| `task-example-panel.png` | text column beside the render, closest to the thesis card |
| `slide-mock-task-example-stacked.png` | `stacked` dropped into the placeholder on a rendered slide |
| `slide-mock-task-example-panel.png` | `panel` in the same placeholder |
| `slide-mock-task-example.png` | the wide thesis figure in the same placeholder, for comparison |

All figures are 2025 x 1600 px, 300 dpi (6.75 x 5.33 in). The type is the paper
figure's: Noto Sans, the same ink and body greys, the same badge, dot, and
answer-chip shapes, so the slide and the thesis read as one artefact.

## Build

From the repository root:

```bash
uv run python docs/paper/viva/make_viva_figure.py --variant stacked
uv run python docs/paper/viva/make_viva_figure.py --variant panel
uv run python docs/paper/viva/make_slide_mock.py \
  docs/paper/viva/task-example-stacked.png \
  docs/paper/viva/task-example-panel.png \
  docs/paper/figures/task-example.png   # the "before" fit check
```

Neither CadQuery nor Blender is needed: `assets/` holds what the layout reads.

| Asset | What it is |
|---|---|
| `assets/render.png` | the Blender render of the final solid, 1400 x 1024 (`blender_render.py` output) |
| `assets/projection.json` | the target and clue anchors projected through the render camera |
| `assets/panel.json` | the eyebrow, question, clues, answer, and legend the thesis figure shows |
| `assets/slide3-blank.png` | the deck's third slide, empty, at 150 dpi, for the fit checks |

They are pinned rather than regenerated because the gold record moved under the
thesis figure. The record at
`docs/dataset/implementation/pipeline/testing/oracles/task-construction/box-with-hole-edge-length.json`
now describes a one-clue task: the seam rule added by `40e28f5` removed the
cylindrical seam edge, so the "face touching the top" clue is gone and the
remaining clue narrows 14 to 2. The thesis figure predates that and shows two
clues, so rebuilding from the current record would produce a different task,
while the thesis keeps the two-clue one. `panel.json` is what the figure
actually draws, extracted from the 2026-11-25 record, not retyped.

`status: verified` -- rebuilding `../figures/task-example.png` from that record
with `docs/paper/figures/task_figure.py` (Blender 5.3, CadQuery 2.8) produces a
byte-identical image to the committed one, which is where `assets/render.png`,
`assets/projection.json`, and `assets/panel.json` come from.

## Placing it

PowerPoint insets a picture 0.1 in inside a content placeholder, and the figures
are drawn to that inset box, so inserting one on the dashed placeholder fills it
with even margins. Do not scale it: at 6.75 in wide the question is about 11 pt,
which is as small as it should get on a projected slide; the whole point of the
re-composition is that the box is now filled instead of letterboxed.

The LibreOffice fit checks substitute the deck's title font; in PowerPoint the
title renders in the deck's own face. Everything inside the figure is drawn
here, so it is identical either way.
