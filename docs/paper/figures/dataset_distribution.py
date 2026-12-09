"""Write the report's dataset-distribution figures from the release counts.

Reads `dataset_distribution.json` beside this file and writes:
  dataset-distribution.png                 all charts, 6.25 in wide
  dataset-distribution-clue-operations.png left chart on its own
  dataset-distribution-target-by-step.png  middle chart on its own
  dataset-distribution-step-counts.png     right chart on its own

Every panel is drawn at 2x its placed size, so text stays sharp at the ~3 in
column width. Run from the repository root:

    uv run python docs/paper/figures/dataset_distribution.py

The checked-in JSON is extracted from a release with `--extract`; the figures
themselves only need the JSON:

    uv run python docs/paper/figures/dataset_distribution.py --extract \
      runs/manual_verification/p1-merge-2026-12-07/merged/publication/release.parquet
"""

from __future__ import annotations

import argparse
import collections
import datetime
from pathlib import Path

import matplotlib

matplotlib.use("Agg")
import matplotlib.pyplot as plt
from matplotlib.axes import Axes
from matplotlib.figure import Figure
from matplotlib.lines import Line2D
from matplotlib.patches import Patch
from matplotlib.ticker import FuncFormatter, MaxNLocator, PercentFormatter
from pydantic import BaseModel, Field

HERE = Path(__file__).resolve().parent
DATA_PATH = HERE / "dataset_distribution.json"
S = 2.0

# Category colour order. `solid_state` is written as two words in the report.
CAT_ORDER = ["face", "edge", "region", "vertex", "solid_state", "feature"]

plt.rcParams.update({
    "font.family": "Liberation Sans",
    "font.size": 7 * S,
    "axes.edgecolor": "#B0B0B0",
    "xtick.color": "#404040",
    "ytick.color": "#404040",
    "axes.labelcolor": "#595959",
    "figure.facecolor": "white",
})

BLUE = "#1F4E79"
PALETTE = ["#1F4E79", "#4A7FA5", "#7FA9C4", "#B0C9DA", "#C9A227", "#DCE6F1"]
FLOOR_GREY = "#8C8C8C"

# Configured per-operation targets; a share under half the target is a gap.
TARGET = {"centroid": 0.39, "area": 0.13, "length": 0.13, "angle": 0.13, "volume": 0.065,
          "has_edge": 0.039, "adjacent_to": 0.039, "provenance": 0.039, "categorical": 0.039}
FLOOR = {k: v / 2 for k, v in TARGET.items()}

HANDLES = [
    Patch(facecolor=BLUE, label="share of occurrences"),
    Line2D([], [], color="#3A3A3A", lw=1.0 * S, alpha=0.55, label="target"),
    Line2D([], [], color=FLOOR_GREY, lw=0.9 * S, ls=(0, (1.4, 1.4)), label="floor (½ target)"),
]


class FigureSource(BaseModel):
    """The release table the counts were extracted from, and what it held."""

    run: str = Field(min_length=1, description="release table path, repo-relative")
    tasks: int = Field(ge=0)
    distinct_programs: int = Field(ge=0)
    program_families: int = Field(ge=0)
    operation_occurrences: int = Field(ge=0)
    extracted: datetime.date


class FigureCounts(BaseModel):
    """The figure's input: release totals, per-operation and per-step counts."""

    note: str = Field(min_length=1)
    source: FigureSource
    ops: dict[str, int]
    steps: list[int]
    cats: list[str]
    step_cat: dict[str, int]

    def step_total(self, step: int) -> int:
        """Tasks at one reasoning step, summed over the target categories."""
        return sum(self.step_cat[f"{step}|{category}"] for category in self.cats)


def extract(source: Path) -> FigureCounts:
    """Build the checked-in counts from one release table."""
    import pyarrow.parquet as pq

    columns = [
        "task_id",
        "task_reasoning_step_count",
        "target_category",
        "clue_operations",
        "program_id",
        "cadevolve_program_family_id",
    ]
    rows = pq.read_table(source, columns=columns).to_pydict()

    ops: collections.Counter[str] = collections.Counter()
    step_cat: collections.Counter[tuple[int, str]] = collections.Counter()
    steps: set[int] = set()
    categories: set[str] = set()
    for step, category, operations in zip(
        rows["task_reasoning_step_count"], rows["target_category"], rows["clue_operations"]
    ):
        steps.add(step)
        categories.add(category)
        step_cat[(step, category)] += 1
        # One entry is one clue operation occurrence. A task that applies the
        # same operation through two clues counts twice, as the release check
        # defines the row.
        ops.update(operations)

    unknown = categories - set(CAT_ORDER)
    if unknown:
        raise SystemExit(f"unknown target categories in {source}: {sorted(unknown)}")

    ordered_steps = sorted(steps)
    cats = [c for c in CAT_ORDER if c in categories]
    source_text = source.as_posix()
    try:
        source_text = Path(source_text).resolve().relative_to(Path.cwd()).as_posix()
    except ValueError:
        pass

    programs: set[str] = set(rows["program_id"])
    families: set[str] = set(rows["cadevolve_program_family_id"])

    return FigureCounts(
        note=(
            "Distribution of the merged P1 release used by the report's "
            "dataset-balance paragraph. Regenerate with `--extract` from the "
            "release table; `ops` counts clue-operation occurrences, so a task "
            "that applies the same operation through two clues counts twice."
        ),
        source=FigureSource(
            run=source_text,
            tasks=len(rows["task_id"]),
            distinct_programs=len(programs),
            program_families=len(families),
            operation_occurrences=sum(ops.values()),
            extracted=datetime.date.today(),
        ),
        ops=dict(sorted(ops.items(), key=lambda item: (-item[1], item[0]))),
        steps=ordered_steps,
        cats=cats,
        step_cat={
            f"{step}|{category}": step_cat[(step, category)]
            for step in ordered_steps
            for category in cats
        },
    )


def load_data() -> FigureCounts:
    return FigureCounts.model_validate_json(DATA_PATH.read_text())


def clue_ops(ax: Axes, counts: FigureCounts) -> None:
    total = sum(counts.ops.values())
    order = sorted(counts.ops, key=lambda name: -counts.ops[name])
    ys = range(len(order))
    shares = [counts.ops[name] / total for name in order]
    ax.barh(list(ys), shares, height=0.58, color=BLUE, edgecolor="none", zorder=3)
    ax.set_yticks(list(ys))
    ax.set_yticklabels(order, fontsize=7 * S)
    ax.invert_yaxis()
    for y, key, share in zip(ys, order, shares):
        ax.plot([TARGET[key]] * 2, [y - 0.32, y + 0.32], color="#3A3A3A", lw=1.0 * S,
                alpha=0.55, zorder=4)
        ax.plot([FLOOR[key]] * 2, [y - 0.32, y + 0.32], color=FLOOR_GREY, lw=0.9 * S,
                ls=(0, (1.4, 1.4)), zorder=4)
        ax.text(max(share, TARGET[key], FLOOR[key]) + 0.012, y, f"{share * 100:.1f}%",
                va="center", fontsize=6.8 * S, color="#2B2B2B", zorder=5)
    ax.set_xlim(0, 0.52)
    ax.xaxis.set_major_formatter(PercentFormatter(1.0, decimals=0))
    ax.set_xticks([0, 0.1, 0.2, 0.3, 0.4, 0.5])
    ax.tick_params(axis="both", length=0, labelsize=6.8 * S)
    ax.grid(axis="x", color="#ECECEC", lw=0.8 * S, zorder=0)
    ax.set_axisbelow(True)
    for side in ("top", "right", "left"):
        ax.spines[side].set_visible(False)
    ax.spines["bottom"].set_color("#C8C8C8")


def target_steps(ax: Axes, counts: FigureCounts) -> None:
    steps, cats = counts.steps, counts.cats
    totals = [counts.step_total(step) for step in steps]
    bottom = [0.0] * len(steps)
    xs = list(range(len(steps)))
    for i, category in enumerate(cats):
        values = [
            counts.step_cat[f"{step}|{category}"] / total
            for step, total in zip(steps, totals)
        ]
        ax.bar(xs, values, bottom=bottom, width=0.62, color=PALETTE[i], edgecolor="white",
               linewidth=0.7 * S, label=category.replace("_", " "), zorder=3)
        bottom = [b + v for b, v in zip(bottom, values)]
    ax.set_xticks(xs)
    ax.set_xticklabels([str(step) for step in steps], fontsize=6.8 * S)
    ax.set_ylim(0, 1)
    ax.yaxis.set_major_formatter(PercentFormatter(1.0, decimals=0))
    ax.set_yticks([0, 0.25, 0.5, 0.75, 1.0])
    ax.tick_params(axis="both", length=0, labelsize=6.8 * S)
    ax.grid(axis="y", color="#ECECEC", lw=0.8 * S, zorder=0)
    ax.set_axisbelow(True)
    for side in ("top", "right"):
        ax.spines[side].set_visible(False)
    ax.spines["left"].set_color("#C8C8C8")
    ax.spines["bottom"].set_color("#C8C8C8")


def _thousands(value: float, _position: int) -> str:
    return f"{int(value):,}"


def step_counts(ax: Axes, counts: FigureCounts, annotate: bool = True) -> None:
    values = [counts.step_total(step) for step in counts.steps]
    xs = list(range(len(counts.steps)))
    ax.bar(xs, values, width=0.62, color=BLUE, edgecolor="none", zorder=3)
    ax.set_xticks(xs)
    ax.set_xticklabels([str(step) for step in counts.steps], fontsize=6.8 * S)
    top = max(values)
    ax.set_ylim(0, top * 1.18)
    ax.yaxis.set_major_locator(MaxNLocator(4, integer=True))
    ax.yaxis.set_major_formatter(FuncFormatter(_thousands))
    ax.tick_params(axis="both", length=0, labelsize=6.8 * S)
    ax.grid(axis="y", color="#ECECEC", lw=0.8 * S, zorder=0)
    ax.set_axisbelow(True)
    if annotate:
        for x, value in zip(xs, values):
            ax.text(x, value + top * 0.02, f"{value:,}", ha="center", va="bottom",
                    fontsize=6.4 * S, color="#2B2B2B", zorder=5)
    for side in ("top", "right"):
        ax.spines[side].set_visible(False)
    ax.spines["left"].set_color("#C8C8C8")
    ax.spines["bottom"].set_color("#C8C8C8")


def title(ax: Axes, text: str) -> None:
    ax.set_title(text, fontsize=7.8 * S, fontweight="bold", color="#262626", pad=7 * S)


def save(fig: Figure, name: str) -> None:
    fig.savefig(HERE / name, dpi=200, bbox_inches="tight", pad_inches=0.04, facecolor="white")
    plt.close(fig)
    print("wrote", HERE / name)


def main() -> None:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--extract", type=Path, metavar="RELEASE_PARQUET",
                        help="rebuild dataset_distribution.json from a release table")
    args = parser.parse_args()
    if args.extract:
        payload = extract(args.extract)
        DATA_PATH.write_text(payload.model_dump_json(indent=2) + "\n")
        print("wrote", DATA_PATH)
        return

    data = load_data()

    fig, ax = plt.subplots(figsize=(3.05 * S, 2.45 * S))
    clue_ops(ax, data)
    title(ax, "Clue operations, share of occurrences")
    ax.legend(handles=HANDLES, loc="upper center", bbox_to_anchor=(0.45, -0.105), frameon=False,
              fontsize=6.4 * S, handlelength=1.4 * S, ncol=2, columnspacing=1.0 * S)
    fig.tight_layout(pad=0.3 * S)
    save(fig, "dataset-distribution-clue-operations.png")

    fig, ax = plt.subplots(figsize=(3.05 * S, 2.45 * S))
    target_steps(ax, data)
    title(ax, "Target category by reasoning step")
    ax.legend(loc="upper center", bbox_to_anchor=(0.5, -0.13), ncol=3, frameon=False,
              fontsize=6.4 * S, handlelength=1.1 * S, columnspacing=1.2 * S, handletextpad=0.5 * S)
    fig.tight_layout(pad=0.3 * S)
    save(fig, "dataset-distribution-target-by-step.png")

    fig, ax = plt.subplots(figsize=(3.05 * S, 2.45 * S))
    step_counts(ax, data)
    title(ax, "Task count by reasoning step")
    fig.tight_layout(pad=0.3 * S)
    save(fig, "dataset-distribution-step-counts.png")

    fig = plt.figure(figsize=(6.25 * S, 4.6 * S))
    grid = fig.add_gridspec(2, 2, height_ratios=[1.0, 0.9], hspace=0.58, wspace=0.42)
    ax1 = fig.add_subplot(grid[0, 0])
    ax2 = fig.add_subplot(grid[0, 1])
    ax3 = fig.add_subplot(grid[1, :])
    clue_ops(ax1, data)
    target_steps(ax2, data)
    step_counts(ax3, data)
    title(ax1, "Clue operations, share of occurrences")
    title(ax2, "Target category by reasoning step")
    title(ax3, "Task count by reasoning step")
    ax1.legend(handles=HANDLES, loc="upper center", bbox_to_anchor=(0.45, -0.11), frameon=False,
               fontsize=6.2 * S, handlelength=1.4 * S, ncol=2, columnspacing=1.0 * S)
    ax2.legend(loc="upper center", bbox_to_anchor=(0.5, -0.13), ncol=3, frameon=False,
               fontsize=6.2 * S, handlelength=1.1 * S, columnspacing=1.0 * S, handletextpad=0.5 * S)
    fig.subplots_adjust(left=0.09, right=0.985, top=0.94, bottom=0.07)
    save(fig, "dataset-distribution.png")


if __name__ == "__main__":
    main()
