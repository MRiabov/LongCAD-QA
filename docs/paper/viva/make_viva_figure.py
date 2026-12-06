"""Compose the viva deck's example-task figure at the placeholder's aspect.

The thesis figure ([`../figures/task-example.png`](../figures/task-example.png),
1890 x 680) is a two-column spread. The viva deck's content placeholder on the
"Evaluate reasoning ..." slide is 6.75 x 5.33 in -- aspect 1.266 -- so the wide
figure letterboxes to well under half of its area and the 3D picture ends up
about 350 px tall on a 2000 px slide.

This script rebuilds the same figure at the placeholder's aspect from pinned
assets: the Blender render, the badge anchors the render camera projected, and
the panel copy the thesis figure shows. Layout is the only thing that changes;
type, colours, badges, dots, and the answer chip are the paper figure's.

Two layouts:

``stacked``
    Render on top, one caption band underneath, answer chip at the right. The
    picture is the hero; recommended for the slide.

``panel``
    Text column beside the render, closest to the thesis card.

Run from the repository root::

    uv run python docs/paper/viva/make_viva_figure.py --variant stacked

Neither CadQuery nor Blender is needed: the assets are the pipeline's own
outputs, pinned in ``assets/`` (see the README for why they are pinned rather
than regenerated).
"""

from __future__ import annotations

import argparse
import json
from dataclasses import dataclass
from enum import StrEnum
from pathlib import Path

from PIL import Image, ImageChops, ImageDraw, ImageFilter, ImageFont
from pydantic import BaseModel, Field

HERE = Path(__file__).resolve().parent
ASSETS = HERE / "assets"
RENDER = ASSETS / "render.png"
PROJECTION = ASSETS / "projection.json"
PANEL = ASSETS / "panel.json"

FONT_DIR = Path("/usr/share/fonts/truetype")
SANS_REGULAR = FONT_DIR / "noto/NotoSans-Regular.ttf"
SANS_BOLD = FONT_DIR / "noto/NotoSans-Bold.ttf"

INK = (17, 24, 39)
BODY = (55, 65, 81)
MUTED = (107, 114, 128)
HAIRLINE = (229, 231, 235)
CHIP_FILL = (248, 249, 251)
WHITE = (255, 255, 255)
TRANSPARENT = (255, 255, 255, 0)

DPI = 300


class BadgeKind(StrEnum):
    TARGET = "target"
    CLUE = "clue"


class PanelClue(BaseModel):
    order: int = Field(ge=1)
    statement: str = Field(min_length=1)
    color: tuple[float, float, float]


class LegendEntry(BaseModel):
    label: str = Field(min_length=1)
    detail: str = Field(min_length=1)
    color: tuple[float, float, float]


class Panel(BaseModel):
    """The wording and colour key the thesis figure shows."""

    eyebrow: str = Field(min_length=1)
    question: str = Field(min_length=1)
    answer_label: str = Field(min_length=1)
    answer: str = Field(min_length=1)
    clues: list[PanelClue]
    legend: list[LegendEntry]


class Badge(BaseModel):
    """One projected anchor: where a numbered dot sits on the render."""

    text: str = Field(min_length=1)
    kind: BadgeKind
    color: tuple[float, float, float]
    x: float
    y: float


def rgb(color: tuple[float, float, float]) -> tuple[int, int, int]:
    return tuple(round(c * 255) for c in color)  # type: ignore[return-value]


# --------------------------------------------------------------------------- #
# Typography
# --------------------------------------------------------------------------- #


def font(path: Path, size: float) -> ImageFont.FreeTypeFont:
    return ImageFont.truetype(str(path), max(round(size), 1))


def wrap(
    draw: ImageDraw.ImageDraw, text: str, f: ImageFont.FreeTypeFont, width: int
) -> list[str]:
    lines: list[str] = []
    current = ""
    for word in text.split():
        candidate = word if not current else f"{current} {word}"
        if draw.textlength(candidate, font=f) <= width:
            current = candidate
        else:
            if current:
                lines.append(current)
            current = word
    if current:
        lines.append(current)
    return lines


def draw_tracked(
    draw: ImageDraw.ImageDraw,
    xy: tuple[int, int],
    text: str,
    f: ImageFont.FreeTypeFont,
    fill: tuple[int, int, int],
    tracking: int,
) -> None:
    x, y = xy
    for character in text:
        draw.text((x, y), character, font=f, fill=fill)
        x += int(draw.textlength(character, font=f)) + tracking


def draw_badge(
    canvas: Image.Image,
    centre: tuple[int, int],
    text: str,
    color: tuple[int, int, int],
    radius: int,
    f: ImageFont.FreeTypeFont,
) -> None:
    """A numbered dot with the soft drop shadow the paper figure uses."""

    x, y = centre
    shadow = Image.new("RGBA", canvas.size, TRANSPARENT)
    ImageDraw.Draw(shadow).ellipse(
        (x - radius, y - radius + 5, x + radius, y + radius + 5),
        fill=(17, 24, 39, 70),
    )
    canvas.alpha_composite(shadow.filter(ImageFilter.GaussianBlur(radius * 0.16)))

    draw = ImageDraw.Draw(canvas, "RGBA")
    draw.ellipse(
        (x - radius, y - radius, x + radius, y + radius),
        fill=color + (255,),
        outline=WHITE + (255,),
        width=max(3, round(radius / 4.5)),
    )
    draw.text((x, y), text, font=f, fill=WHITE, anchor="mm")


# --------------------------------------------------------------------------- #
# Content blocks
# --------------------------------------------------------------------------- #


def question_block(data: Panel, width: int, s: float) -> Image.Image:
    """Eyebrow, question, and clue list, cropped to the rectangle it uses."""

    pad = round(40 * s)
    canvas = Image.new("RGBA", (width + pad * 2, round(1600 * s)), TRANSPARENT)
    draw = ImageDraw.Draw(canvas, "RGBA")

    eyebrow_f = font(SANS_BOLD, 24 * s)
    question_f = font(SANS_BOLD, 52 * s)
    clue_f = font(SANS_REGULAR, 48 * s)
    badge_f = font(SANS_BOLD, 21 * s)

    x = pad
    y = pad
    draw_tracked(draw, (x, y), data.eyebrow.upper(), eyebrow_f, MUTED, round(4 * s))
    y += round(56 * s)

    for line in wrap(draw, data.question, question_f, width):
        draw.text((x, y), line, font=question_f, fill=INK)
        y += round(62 * s)
    y += round(34 * s)

    for clue in data.clues:
        radius = round(25 * s)
        draw_badge(
            canvas,
            (x + radius, y + round(31 * s)),
            str(clue.order),
            rgb(clue.color),
            radius,
            badge_f,
        )
        text_left = x + radius * 2 + round(22 * s)
        for line in wrap(draw, clue.statement, clue_f, x + width - text_left):
            draw.text((text_left, y), line, font=clue_f, fill=BODY)
            y += round(60 * s)
        y += round(28 * s)

    return canvas.crop(canvas.getbbox())


def answer_block(data: Panel, width: int, s: float) -> Image.Image:
    """The answer chip and the colour legend, cropped to the rectangle it uses."""

    pad = round(40 * s)
    chip_h = round(110 * s)
    legend_h = round(96 * s)
    canvas = Image.new(
        "RGBA", (width + pad * 2, chip_h + legend_h + pad * 2), TRANSPARENT
    )
    draw = ImageDraw.Draw(canvas, "RGBA")

    label_f = font(SANS_BOLD, 23 * s)
    answer_f = font(SANS_BOLD, 56 * s)
    legend_f = font(SANS_BOLD, 25 * s)
    detail_f = font(SANS_REGULAR, 23 * s)

    x = pad
    draw.rounded_rectangle(
        (x, pad, x + width, pad + chip_h),
        radius=round(12 * s),
        fill=CHIP_FILL + (255,),
        outline=HAIRLINE + (255,),
        width=2,
    )
    draw.text(
        (x + round(26 * s), pad + chip_h // 2),
        data.answer_label.upper(),
        font=label_f,
        fill=MUTED,
        anchor="lm",
    )
    draw.text(
        (x + width - round(26 * s), pad + chip_h // 2),
        data.answer,
        font=answer_f,
        fill=INK,
        anchor="rm",
    )

    y = pad + chip_h + round(30 * s)
    cx = x
    dot = round(9 * s)
    for entry in data.legend:
        draw.ellipse(
            (cx, y + round(10 * s), cx + dot * 2, y + round(10 * s) + dot * 2),
            fill=rgb(entry.color) + (255,),
        )
        text_x = cx + dot * 2 + round(16 * s)
        draw.text((text_x, y), entry.label, font=legend_f, fill=INK)
        draw.text((text_x, y + round(32 * s)), entry.detail, font=detail_f, fill=MUTED)
        cx = (
            text_x
            + max(
                draw.textlength(entry.label, font=legend_f),
                draw.textlength(entry.detail, font=detail_f),
            )
            + round(40 * s)
        )

    return canvas.crop(canvas.getbbox())


# --------------------------------------------------------------------------- #
# Render and badges
# --------------------------------------------------------------------------- #


def render_crop() -> tuple[Image.Image, int, int]:
    """Crop the white margin off the Blender render, keeping a breathing edge."""

    render = Image.open(RENDER).convert("RGB")
    diff = ImageChops.difference(render, Image.new("RGB", render.size, WHITE))
    bbox = diff.convert("L").point(lambda p: 255 if p > 8 else 0).getbbox()
    assert bbox is not None, "render is blank"
    pad = 26
    box = (
        max(bbox[0] - pad, 0),
        max(bbox[1] - pad, 0),
        min(bbox[2] + pad, render.width),
        min(bbox[3] + pad, render.height),
    )
    return render.crop(box), box[0], box[1]


def fit(
    size: tuple[int, int], box: tuple[int, int, int, int]
) -> tuple[int, int, int, int]:
    """Fit ``size`` inside ``box`` preserving aspect; return the placed box."""

    left, top, right, bottom = box
    scale = min((right - left) / size[0], (bottom - top) / size[1])
    w, h = round(size[0] * scale), round(size[1] * scale)
    x = left + (right - left - w) // 2
    y = top + (bottom - top - h) // 2
    return x, y, x + w, y + h


def place_render(
    canvas: Image.Image, box: tuple[int, int, int, int], badge_scale: float
) -> None:
    crop, crop_x, crop_y = render_crop()
    placed = fit(crop.size, box)
    picture = crop.resize(
        (placed[2] - placed[0], placed[3] - placed[1]), Image.Resampling.LANCZOS
    )
    canvas.paste(picture, placed[:2])

    scale = (placed[2] - placed[0]) / crop.size[0]
    raw = json.loads(PROJECTION.read_text(encoding="utf-8"))
    for projection in (Badge.model_validate(entry) for entry in raw):
        is_target = projection.kind is BadgeKind.TARGET
        draw_badge(
            canvas,
            (
                placed[0] + round((projection.x - crop_x) * scale),
                placed[1] + round((projection.y - crop_y) * scale),
            ),
            projection.text,
            rgb(projection.color),
            round((30 if is_target else 28) * badge_scale),
            font(SANS_BOLD, 21 * badge_scale),
        )


# --------------------------------------------------------------------------- #
# Layouts
# --------------------------------------------------------------------------- #


@dataclass(frozen=True)
class Layout:
    name: str
    width: int
    height: int
    text_width: int
    text_scale: float
    mode: str  # "side" or "top"
    margin: int = 72
    gap: int = 44
    divider: bool = False


#: 6.75 x 5.33 in at 300 dpi: the deck's content placeholder, aspect 1.266.
VARIANTS = {
    "stacked": Layout(
        name="stacked",
        width=2025,
        height=1600,
        text_width=1180,
        text_scale=0.92,
        mode="top",
        gap=52,
    ),
    "panel": Layout(
        name="panel",
        width=2025,
        height=1600,
        text_width=600,
        text_scale=1.12,
        mode="side",
        divider=True,
    ),
}


def compose(layout: Layout, out_path: Path) -> None:
    data = Panel.model_validate_json(PANEL.read_text(encoding="utf-8"))
    canvas = Image.new("RGBA", (layout.width, layout.height), WHITE + (255,))
    s = layout.text_scale
    m = layout.margin

    if layout.mode == "side":
        place_render(
            canvas,
            (m + layout.text_width + layout.gap + 20, m, layout.width - m, layout.height - m),
            badge_scale=1.0,
        )
        top = question_block(data, layout.text_width, s)
        bottom = answer_block(data, layout.text_width, s)
        slack = layout.height - 2 * m - top.height - bottom.height
        assert slack > 0, f"{layout.name}: the text does not fit ({slack} px)"
        # The breathing space goes to one gap above the answer chip, as the
        # paper card has it, capped so the column never looks torn apart.
        gap = min(max(slack - round(40 * s), 0), round(150 * s))
        block_h = top.height + gap + bottom.height
        y = m + (layout.height - 2 * m - block_h) // 2
        canvas.alpha_composite(top, (m - round(40 * s), y))
        canvas.alpha_composite(bottom, (m - round(40 * s), y + top.height + gap))
        if layout.divider:
            line_x = m + layout.text_width + layout.gap // 2
            ImageDraw.Draw(canvas).line(
                ((line_x, m), (line_x, layout.height - m)), fill=HAIRLINE, width=2
            )
    else:
        top = question_block(data, layout.text_width, s)
        bottom = answer_block(data, 620, s)
        band_h = max(top.height, bottom.height)
        place_render(
            canvas,
            (m, m, layout.width - m, layout.height - m - band_h - layout.gap),
            badge_scale=0.9,
        )
        y = layout.height - m - band_h
        canvas.alpha_composite(top, (m - round(40 * s), y))
        canvas.alpha_composite(
            bottom,
            (layout.width - m - bottom.width + round(40 * s), y + band_h - bottom.height),
        )

    out_path.parent.mkdir(parents=True, exist_ok=True)
    canvas.convert("RGB").save(out_path, dpi=(DPI, DPI))


def main(argv: list[str] | None = None) -> int:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--variant", default="stacked", choices=sorted(VARIANTS))
    parser.add_argument("--out", type=Path)
    args = parser.parse_args(argv)
    layout = VARIANTS[args.variant]
    out = args.out or HERE / f"task-example-{layout.name}.png"
    compose(layout, out)
    print(out)
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
