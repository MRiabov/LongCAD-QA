"""Build a balanced canary sample from a release table.

The canary screen needs a small task set that covers every answer meaning, with
clue structure spread as widely as the supply allows and the most demanding
tasks represented. For each answer meaning this tool fills up to
``--per-meaning`` tasks from the highest reasoning step downward: it takes as
many tasks as the highest step supplies, then continues at the next lower step,
until the cap is met or the supply runs out. Inside each step it balances the
target categories when a meaning mixes them, then greedily maximizes coverage of
weighted clue features inside each category.

``--step`` pins the sample to one reasoning step and restores the older
single-step behaviour.

All sampled rows are relabelled ``split=test`` by default, so one evaluation
run can pool tasks that a release split across train, validation, and test. No
other column changes; the gold answer and prompt are untouched.

The contract is ``docs/dataset/implementation/devtools/canary-sample.md``.

This is a manual-verification devtool. The generator never imports it.
"""

from __future__ import annotations

import argparse
import hashlib
import json
from collections import Counter, defaultdict
from pathlib import Path
from typing import Any

import pyarrow as pa
import pyarrow.compute as pc
import pyarrow.parquet as pq
from pydantic import BaseModel, ConfigDict, Field

DEFAULT_PER_MEANING = 10
DEFAULT_SEED = 20261208


class Row(BaseModel):
    """The release columns the sampler reads."""

    model_config = ConfigDict(arbitrary_types_allowed=True, extra="allow")

    task_id: str = Field(min_length=1)
    answer_meaning: str = Field(min_length=1)
    task_reasoning_step_count: int = Field(ge=1)
    target_category: str = Field(min_length=1)
    clue_types: list[str | None]
    clue_operations: list[str | None]
    clue_reduction_form_profile: list[dict[str, Any]]
    program_sha256: str = Field(min_length=1)


class MeaningSelection(BaseModel):
    """The selection record for one answer meaning."""

    model_config = ConfigDict(extra="forbid")

    available: int = Field(ge=0)
    selected: int = Field(ge=0)
    steps: dict[int, int]
    target_categories: dict[str, int]
    distinct_programs: int = Field(ge=0)
    distinct_clue_type_sets: int = Field(ge=0)
    distinct_clue_operation_sets: int = Field(ge=0)
    distinct_reduction_profiles: int = Field(ge=0)
    distinct_clue_operations: list[str]


class SelectionRecord(BaseModel):
    """The canary sample's selection record."""

    model_config = ConfigDict(extra="forbid")

    release: str
    release_sha256: str
    step: int | None = Field(default=None, ge=1)
    per_meaning_cap: int = Field(ge=1)
    seed: int = Field(ge=0)
    rule: str
    total_selected: int = Field(ge=0)
    meanings: dict[str, MeaningSelection]


def sha256(path: Path) -> str:
    """Hash a file's bytes."""

    return hashlib.sha256(path.read_bytes()).hexdigest()


def read_release(release: Path) -> tuple[pa.Table, list[Row]]:
    """Read every task in a release table."""

    table = pq.read_table(release)
    if "task_reasoning_step_count" not in table.column_names:
        raise SystemExit(f"{release} has no task_reasoning_step_count column")
    rows = [Row.model_validate(row) for row in table.to_pylist()]
    if not rows:
        raise SystemExit(f"{release} has no rows")
    return table, rows


def _stable_order(seed: int, meaning: str, task_id: str) -> str:
    return hashlib.sha256(f"{seed}:{meaning}:{task_id}".encode()).hexdigest()


def features(row: Row) -> dict[str, float]:
    """Weighted diversity features; clue structure dominates program novelty."""

    clue_types = sorted({value for value in row.clue_types if value})
    clue_ops = sorted({value for value in row.clue_operations if value})
    found: dict[str, float] = {
        f"target:{row.target_category}": 2.0,
        f"type_set:{','.join(clue_types)}": 2.0,
        f"op_set:{','.join(clue_ops)}": 2.0,
    }
    for value in clue_types:
        found[f"clue_type:{value}"] = 3.0
    for value in clue_ops:
        found[f"clue_op:{value}"] = 3.0
    for reduction_entry in row.clue_reduction_form_profile:
        clue_type = reduction_entry.get("clue_type") or ""
        reduction = reduction_entry.get("clue_reduction_form") or ""
        found[f"reduction:{clue_type}/{reduction}"] = 1.5
    found[f"program:{row.program_sha256}"] = 0.5
    return found


def quotas(rows: list[Row], limit: int) -> dict[str, int]:
    """Allocate the cap across target categories, largest remainder method."""

    by_category: dict[str, list[Row]] = defaultdict(list)
    for row in rows:
        by_category[row.target_category].append(row)
    categories = sorted(by_category)
    if limit >= len(rows):
        return {category: len(by_category[category]) for category in categories}

    total = len(rows)
    raw = {
        category: len(by_category[category]) * limit / total for category in categories
    }
    allocated = {
        category: min(len(by_category[category]), int(raw[category]))
        for category in categories
    }
    # A mixed target set keeps at least one task per category when the cap allows.
    if limit >= len(categories):
        for category in categories:
            if allocated[category] == 0:
                donor = max(
                    categories, key=lambda name: (allocated[name], raw[name], name)
                )
                if allocated[donor] > 1:
                    allocated[donor] -= 1
                    allocated[category] += 1

    assigned = sum(allocated.values())
    order = sorted(
        categories,
        key=lambda name: (
            -(raw[name] - int(raw[name])),
            -len(by_category[name]),
            name,
        ),
    )
    while assigned < limit:
        progressed = False
        for category in order:
            if assigned >= limit:
                break
            if allocated[category] < len(by_category[category]):
                allocated[category] += 1
                assigned += 1
                progressed = True
        if not progressed:
            break
    return allocated


def select_diverse(rows: list[Row], meaning: str, limit: int, seed: int) -> list[Row]:
    """Greedy max-coverage pick, deterministic at every tie."""

    if len(rows) <= limit:
        return list(rows)
    remaining = list(rows)
    chosen: list[Row] = []
    covered: set[str] = set()
    program_uses: Counter[str] = Counter()
    while remaining and len(chosen) < limit:
        best: Row | None = None
        best_key: tuple[float, int, str] | None = None
        for row in remaining:
            gain = sum(
                weight
                for feature, weight in features(row).items()
                if feature not in covered
            )
            key = (gain, program_uses[row.program_sha256], _stable_order(seed, meaning, row.task_id))
            if best_key is None or (-key[0], key[1], key[2]) < (
                -best_key[0],
                best_key[1],
                best_key[2],
            ):
                best = row
                best_key = key
        assert best is not None
        chosen.append(best)
        covered.update(features(best))
        program_uses[best.program_sha256] += 1
        remaining.remove(best)
    return chosen


def select_balanced(rows: list[Row], meaning: str, limit: int, seed: int) -> list[Row]:
    """Balance target categories, then maximize clue diversity inside each."""

    by_category: dict[str, list[Row]] = defaultdict(list)
    for row in rows:
        by_category[row.target_category].append(row)
    allocated = quotas(rows, limit)
    chosen: list[Row] = []
    for category in sorted(by_category):
        chosen.extend(
            select_diverse(by_category[category], meaning, allocated[category], seed)
        )
    if len(chosen) < limit:
        taken = {row.task_id for row in chosen}
        leftovers = [row for row in rows if row.task_id not in taken]
        chosen.extend(select_diverse(leftovers, meaning, limit - len(chosen), seed))
    return chosen


def summarize(available: int, rows: list[Row]) -> MeaningSelection:
    """Describe one selected meaning."""

    return MeaningSelection(
        available=available,
        selected=len(rows),
        steps=dict(Counter(row.task_reasoning_step_count for row in rows)),
        target_categories=dict(Counter(row.target_category for row in rows)),
        distinct_programs=len({row.program_sha256 for row in rows}),
        distinct_clue_type_sets=len(
            {tuple(sorted({value for value in row.clue_types if value})) for row in rows}
        ),
        distinct_clue_operation_sets=len(
            {
                tuple(sorted({value for value in row.clue_operations if value}))
                for row in rows
            }
        ),
        distinct_reduction_profiles=len(
            {
                tuple(
                    sorted(
                        (
                            reduction_entry.get("clue_type") or "",
                            reduction_entry.get("clue_reduction_form") or "",
                        )
                        for reduction_entry in row.clue_reduction_form_profile
                    )
                )
                for row in rows
            }
        ),
        distinct_clue_operations=sorted(
            {value for row in rows for value in row.clue_operations if value}
        ),
    )


def select_meaning(
    available: list[Row],
    meaning: str,
    limit: int,
    seed: int,
    step: int | None,
) -> list[Row]:
    """Select one meaning, filling from the highest step when no step is pinned."""

    if step is not None:
        at_step = [row for row in available if row.task_reasoning_step_count == step]
        return select_balanced(at_step, meaning, limit, seed)

    by_step: dict[int, list[Row]] = defaultdict(list)
    for row in available:
        by_step[row.task_reasoning_step_count].append(row)
    chosen: list[Row] = []
    for step_count in sorted(by_step, reverse=True):
        if len(chosen) >= limit:
            break
        take = min(limit - len(chosen), len(by_step[step_count]))
        chosen.extend(select_balanced(by_step[step_count], meaning, take, seed))
    return chosen


def build_selection(
    rows: list[Row], *, per_meaning: int, seed: int, step: int | None = None
) -> tuple[list[Row], dict[str, MeaningSelection]]:
    """Select up to ``per_meaning`` tasks per answer meaning."""

    by_meaning: dict[str, list[Row]] = defaultdict(list)
    for row in rows:
        by_meaning[row.answer_meaning].append(row)
    selected: list[Row] = []
    meanings: dict[str, MeaningSelection] = {}
    for meaning in sorted(by_meaning):
        available = by_meaning[meaning]
        picked = select_meaning(available, meaning, per_meaning, seed, step)
        picked.sort(key=lambda row: row.task_id)
        selected.extend(picked)
        meanings[meaning] = summarize(len(available), picked)
    return selected, meanings


def write_sample(
    table: pa.Table,
    selected_ids: set[str],
    out: Path,
    *,
    relabel_test: bool,
) -> pa.Table:
    """Write the release subset and return it."""

    sample = table.filter(
        pc.is_in(  # pyrefly: ignore[missing-attribute]
            table["task_id"], value_set=pa.array(sorted(selected_ids))
        )
    )
    if relabel_test:
        split_index = sample.schema.get_field_index("split")
        sample = sample.set_column(
            split_index,
            "split",
            pa.array(["test"] * sample.num_rows, type=sample.schema.field(split_index).type),
        )
    pq.write_table(sample, out / "sample.parquet")
    return sample


def main(argv: list[str] | None = None) -> int:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--release", type=Path, required=True)
    parser.add_argument("--out", type=Path, required=True)
    parser.add_argument(
        "--step",
        type=int,
        default=None,
        help=(
            "pin the sample to one reasoning step; by default each meaning is "
            "filled from its highest step downward"
        ),
    )
    parser.add_argument("--per-meaning", type=int, default=DEFAULT_PER_MEANING)
    parser.add_argument("--seed", type=int, default=DEFAULT_SEED)
    parser.add_argument(
        "--keep-split",
        action="store_true",
        help="keep the release split labels instead of relabelling every row test",
    )
    args = parser.parse_args(argv)

    args.out.mkdir(parents=True, exist_ok=True)
    table, rows = read_release(args.release)
    selected, meanings = build_selection(
        rows, per_meaning=args.per_meaning, seed=args.seed, step=args.step
    )
    selected_ids = {row.task_id for row in selected}
    write_sample(table, selected_ids, args.out, relabel_test=not args.keep_split)
    (args.out / "task-ids.txt").write_text(
        "\n".join(sorted(selected_ids)) + "\n", encoding="utf-8"
    )

    if args.step is None:
        rule = (
            "For each answer meaning, fill up to the cap from the highest "
            "reasoning step downward: take as many tasks as the step supplies, "
            "then continue at the next lower step. Inside each step, allocate "
            "target categories by largest remainder, then greedily maximize "
            "coverage of weighted clue features (clue type, clue operation, "
            "their sets, clue reduction form) with program novelty and a seeded "
            "tie-break."
        )
    else:
        rule = (
            f"For each answer meaning at step {args.step}, take up to the cap. "
            "Allocate target categories by largest remainder, then greedily "
            "maximize coverage of weighted clue features (clue type, clue "
            "operation, their sets, clue reduction form) with program novelty "
            "and a seeded tie-break."
        )

    record = SelectionRecord(
        release=str(args.release),
        release_sha256=sha256(args.release),
        step=args.step,
        per_meaning_cap=args.per_meaning,
        seed=args.seed,
        rule=rule,
        total_selected=len(selected_ids),
        meanings=meanings,
    )
    (args.out / "selection.json").write_text(
        json.dumps(record.model_dump(mode="json"), indent=2, sort_keys=True) + "\n",
        encoding="utf-8",
    )
    print(json.dumps(record.model_dump(mode="json"), indent=2, sort_keys=True))
    print(f"wrote {args.out / 'sample.parquet'} ({len(selected_ids)} rows)")
    print(f"wrote {args.out / 'task-ids.txt'} ({len(selected_ids)} ids)")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
