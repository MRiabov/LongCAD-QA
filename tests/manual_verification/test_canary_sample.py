"""Tests for the canary sample builder: cap, balance, split, determinism."""

from __future__ import annotations

import json
import sys
from collections import Counter
from pathlib import Path

import pyarrow as pa
import pyarrow.parquet as pq

TOOLS = Path(__file__).resolve().parents[2] / "tools" / "manual-verification"
sys.path.insert(0, str(TOOLS))

import canary_sample as sample

SCHEMA = pa.schema(
    [
        ("task_id", pa.string()),
        ("split", pa.string()),
        ("task_reasoning_step_count", pa.int64()),
        ("answer_meaning", pa.string()),
        ("target_category", pa.string()),
        ("clue_types", pa.list_(pa.string())),
        ("clue_operations", pa.list_(pa.string())),
        (
            "clue_reduction_form_profile",
            pa.list_(
                pa.struct(
                    [
                        ("clue_type", pa.string()),
                        ("clue_reduction_form", pa.string()),
                    ]
                )
            ),
        ),
        ("program_sha256", pa.string()),
    ]
)


def task(
    task_id: str,
    meaning: str,
    target: str,
    *,
    clue_types: list[str],
    clue_ops: list[str],
    reduction: str,
    step: int = 10,
    split: str = "train",
) -> dict[str, object]:
    return {
        "task_id": task_id,
        "split": split,
        "task_reasoning_step_count": step,
        "answer_meaning": meaning,
        "target_category": target,
        "clue_types": clue_types,
        "clue_operations": clue_ops,
        "clue_reduction_form_profile": [
            {"clue_type": clue_type, "clue_reduction_form": reduction}
            for clue_type in clue_types
        ],
        "program_sha256": f"program-{task_id}",
    }


def write_release(path: Path, rows: list[dict[str, object]]) -> None:
    pq.write_table(pa.Table.from_pylist(rows, schema=SCHEMA), path)


def run(tmp_path: Path, release: Path, *extra: str) -> Path:
    out = tmp_path / "out"
    code = sample.main(
        ["--release", str(release), "--out", str(out), "--seed", "7", *extra]
    )
    assert code == 0
    return out


# test_cap_and_all_of_supply
def test_cap_and_all_of_supply(tmp_path: Path) -> None:
    release = tmp_path / "release.parquet"
    rows = [
        task(
            f"angle-{index}",
            "angle",
            "face",
            clue_types=["property", "comparison"] if index % 2 else ["property"],
            clue_ops=["angle", "area"] if index % 3 else ["centroid"],
            reduction=f"profile-{index % 4}",
        )
        for index in range(12)
    ] + [
        task(
            f"volume-{index}",
            "volume",
            "region",
            clue_types=["comparison", "property"],
            clue_ops=["centroid", "volume"],
            reduction="profile-a",
        )
        for index in range(3)
    ]
    write_release(release, rows)

    out = run(tmp_path, release, "--per-meaning", "10")
    table = pq.read_table(out / "sample.parquet")
    meanings = Counter(table.column("answer_meaning").to_pylist())

    assert meanings == {"angle": 10, "volume": 3}
    assert table.num_rows == 13
    assert set(table.column("split").to_pylist()) == {"test"}
    assert len(table.column("task_id").unique()) == table.num_rows

    ids = (out / "task-ids.txt").read_text("utf-8").split()
    assert sorted(ids) == sorted(table.column("task_id").to_pylist())
    record = json.loads((out / "selection.json").read_text("utf-8"))
    assert record["total_selected"] == 13
    assert record["meanings"]["angle"]["available"] == 12
    assert record["meanings"]["volume"]["selected"] == 3


# test_fill_from_highest_step
def test_fill_from_highest_step(tmp_path: Path) -> None:
    release = tmp_path / "release.parquet"
    rows = [
        task(
            f"area-{step}-{index}",
            "area",
            "face",
            clue_types=["property", "comparison"],
            clue_ops=["area", "centroid"],
            reduction=f"profile-{index % 3}",
            step=step,
        )
        for step, count in ((10, 5), (9, 18), (8, 20))
        for index in range(count)
    ]
    write_release(release, rows)

    out = run(tmp_path, release, "--per-meaning", "10")
    table = pq.read_table(out / "sample.parquet")
    steps = Counter(table.column("task_reasoning_step_count").to_pylist())

    assert table.num_rows == 10
    assert steps == {10: 5, 9: 5}
    record = json.loads((out / "selection.json").read_text("utf-8"))
    assert record["step"] is None
    assert record["meanings"]["area"]["steps"] == {"10": 5, "9": 5}


# test_all_supply_below_cap_across_steps
def test_all_supply_below_cap_across_steps(tmp_path: Path) -> None:
    release = tmp_path / "release.parquet"
    rows = [
        task(
            f"distance-{index}",
            "distance",
            "face",
            clue_types=["property"],
            clue_ops=["centroid"],
            reduction="profile-a",
            step=step,
        )
        for step, count in ((3, 2), (2, 1))
        for index in range(count)
    ]
    write_release(release, rows)

    out = run(tmp_path, release, "--per-meaning", "10")
    table = pq.read_table(out / "sample.parquet")

    assert table.num_rows == 3
    assert Counter(table.column("task_reasoning_step_count").to_pylist()) == {
        3: 2,
        2: 1,
    }


# test_step_pin_keeps_single_step_behaviour
def test_step_pin_keeps_single_step_behaviour(tmp_path: Path) -> None:
    release = tmp_path / "release.parquet"
    rows = [
        task(
            f"area-{step}-{index}",
            "area",
            "face",
            clue_types=["property"],
            clue_ops=["area"],
            reduction="profile-a",
            step=step,
        )
        for step, count in ((10, 12), (9, 12))
        for index in range(count)
    ]
    write_release(release, rows)

    out = run(tmp_path, release, "--per-meaning", "10", "--step", "9")
    table = pq.read_table(out / "sample.parquet")

    assert table.num_rows == 10
    assert set(table.column("task_reasoning_step_count").to_pylist()) == {9}


# test_target_categories_are_balanced
def test_target_categories_are_balanced(tmp_path: Path) -> None:
    release = tmp_path / "release.parquet"
    rows = [
        task(
            f"position-face-{index}",
            "position",
            "face",
            clue_types=["property", "comparison"],
            clue_ops=["centroid", "area"],
            reduction=f"face-{index % 3}",
        )
        for index in range(6)
    ] + [
        task(
            f"position-region-{index}",
            "position",
            "region",
            clue_types=["property", "comparison"],
            clue_ops=["centroid", "volume"],
            reduction=f"region-{index % 3}",
        )
        for index in range(6)
    ]
    write_release(release, rows)

    out = run(tmp_path, release, "--per-meaning", "10")
    table = pq.read_table(out / "sample.parquet")

    assert Counter(table.column("target_category").to_pylist()) == {
        "face": 5,
        "region": 5,
    }


# test_selection_is_deterministic_and_keep_split_works
def test_selection_is_deterministic_and_keep_split_works(tmp_path: Path) -> None:
    release = tmp_path / "release.parquet"
    rows = [
        task(
            f"rank-{index}",
            "rank",
            "face",
            clue_types=["property", "relation"],
            clue_ops=["centroid", "angle"],
            reduction=f"rank-{index % 2}",
            split="validation",
        )
        for index in range(15)
    ]
    write_release(release, rows)

    first = run(tmp_path, release, "--per-meaning", "8")
    first_ids = sorted(pq.read_table(first / "sample.parquet").column("task_id").to_pylist())
    second = tmp_path / "second"
    assert sample.main(
        [
            "--release",
            str(release),
            "--out",
            str(second),
            "--seed",
            "7",
            "--per-meaning",
            "8",
            "--keep-split",
        ]
    ) == 0
    second_table = pq.read_table(second / "sample.parquet")
    assert sorted(second_table.column("task_id").to_pylist()) == first_ids
    assert set(second_table.column("split").to_pylist()) == {"validation"}
