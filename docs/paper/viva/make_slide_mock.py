"""Drop a figure into slide 3's content placeholder, as a fit check.

The slide comes from `assets/slide3-blank.png`: a 150 dpi LibreOffice render of
the viva deck's third slide (the "Evaluate reasoning ..." slide), taken from the
deck before the figure was placed. The placeholder geometry is the deck's own
layout entry: 6.75 x 5.33 in at 5.67 in from the left and 1.08 in from the top,
on a 13.333 x 7.5 in slide. PowerPoint insets a picture 0.1 in inside a content
placeholder, which `INSET` reproduces.

The point is to see the figure at the size it will actually be shown, not one
scaled to a chat window.

Run from the repository root::

    uv run python docs/paper/viva/make_slide_mock.py docs/paper/viva/*.png
"""

from __future__ import annotations

import sys
from pathlib import Path

from PIL import Image

HERE = Path(__file__).resolve().parent
SLIDE = HERE / "assets/slide3-blank.png"
DPI = 150
PLACEHOLDER = tuple(round(v * DPI) for v in (5.67, 1.08, 12.42, 6.41))
INSET = 15


def place(slide: Image.Image, figure: Image.Image) -> Image.Image:
    left, top, right, bottom = PLACEHOLDER
    left, top, right, bottom = left + INSET, top + INSET, right - INSET, bottom - INSET
    box_w, box_h = right - left, bottom - top
    scale = min(box_w / figure.width, box_h / figure.height)
    w, h = round(figure.width * scale), round(figure.height * scale)
    resized = figure.resize((w, h), Image.Resampling.LANCZOS)
    out = slide.copy()
    out.paste(resized, (left + (box_w - w) // 2, top + (box_h - h) // 2))
    return out


def main(argv: list[str]) -> int:
    slide = Image.open(SLIDE).convert("RGB")
    for figure_path in argv:
        figure = Image.open(figure_path).convert("RGB")
        name = Path(figure_path).stem
        out = HERE / f"slide-mock-{name}.png"
        place(slide, figure).save(out)
        print(out)
    return 0


if __name__ == "__main__":
    raise SystemExit(main(sys.argv[1:]))
