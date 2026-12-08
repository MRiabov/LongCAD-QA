# Canary sample

**Status:** `available`, 2026-12-08.

**Purpose:** build a small, balanced canary task set from a release table: up to
a fixed number of tasks per answer meaning, taken from the highest reasoning
steps the release supplies, with clue structure spread as widely as the supply
allows. A canary screens task defects and prompt ambiguity; it is not a study
result, so a small set that covers every meaning at the hardest available steps
is more useful than a uniform random draw or a single-step slice.

The tool is
[`tools/manual-verification/canary_sample.py`](../../../../tools/manual-verification/canary_sample.py).

## Invocation

```bash
uv run python tools/manual-verification/canary_sample.py \
  --release <release.parquet> \
  --out runs/manual_verification/<canary>/ \
  --per-meaning 10 \
  --seed 20261208
```

`--step <n>` pins the sample to that one reasoning step. Without it, each
meaning is filled from its highest step downward.

`--keep-split` keeps the release split labels; without it every sampled row is
relabelled `test`, so one evaluation run can pool tasks the release split across
train, validation, and test.

## Inputs

A release Parquet table. The sampler reads `task_id`, `split`,
`task_reasoning_step_count`, `answer_meaning`, `target_category`, `clue_types`,
`clue_operations`, `clue_reduction_form_profile`, and `program_sha256`. The gold
answer and prompt are copied unchanged.

## Outputs

Under `--out` (a gitignored run directory):

- `sample.parquet` — the selected release rows;
- `task-ids.txt` — the selected ids, one per line;
- `selection.json` — the release table hash, rule, seed, and per-meaning
  counts, step mix, and diversity.

The tool prints the same selection record next to the output paths.

## Selection rule

For each answer meaning, take up to `--per-meaning` tasks, filling from the
highest `task_reasoning_step_count` downward.

- Take as many tasks as the highest step supplies. If the cap is not met, take
  the rest from the next lower step, and so on.
- If supply across every step is at or below the cap, take all of it.
- Inside each step, if a meaning mixes target categories (for example face and
  region), allocate that step's share across categories by the largest-remainder
  method first, so a minority category is not lost to a clue-diversity score.
- Inside each category, greedily pick the task that adds the most weighted new
  coverage of clue type, clue operation, their sets, and the clue reduction
  form, with program novelty and a seeded tie-break. The result is deterministic
  for a given release, cap, and seed.

For example, if `area` has 20 tasks at step 8, 18 at step 9, and 5 at step 10,
the sample takes 5 step-10 tasks and 5 step-9 tasks. An answer meaning whose
total supply is below the cap is reported as such; the sampler never pads it
from another meaning or invents tasks.

`--step` pins the sample to one step and is the older single-step behaviour: it
takes up to the cap from that step only.

## What it does not prove

- A canary sample is not a failure-rate estimate and not a release selection.
- The sample inherits the release's prompt, gold, and clue data; it does not
  check that a task is well-formed.
- Clue diversity is limited by supply. A meaning with one clue-operation set
  cannot be made diverse by sampling.
- The highest-step fill is a bias, not a random draw: results describe the
  hardest available tasks, not the release average.

## Test

[`tests/manual_verification/test_canary_sample.py`](../../../../tests/manual_verification/test_canary_sample.py)
covers the per-meaning cap, the all-of-supply case, the highest-step fill,
target-category balancing, split relabelling, determinism, and the written ids.
