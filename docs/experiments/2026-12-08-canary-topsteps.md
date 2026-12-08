# Highest-step canary sample, 2026-12-08

Date: 2026-12-08 · Status: completed sample. This record describes a canary
task set built from the merged P1 release. It does not run an LLM model and does
not change the release.

## Purpose

The 2026-12-08 step-10 canary sampled only tasks at reasoning step 10
([`2026-12-08-step10-canary.md`](2026-12-08-step10-canary.md)). A much larger
merged release now exists, so the canary is rebuilt from it under a
highest-step-first rule: each answer meaning contributes up to ten tasks taken
from the highest reasoning steps the release supplies. The change keeps the
screen at the hard end of the dataset while covering every answer meaning the
larger release carries, including meanings that have little or no step-10
supply.

## Dataset

| Field | Value |
|---|---|
| Release table | `runs/manual_verification/p1-merge-2026-12-07/merged/release.parquet` |
| Release SHA-256 | `ba38dc06cb9b650385673f52fb06c3f8fb2663089348826f7cca7246699920b2` |
| Release rows | 7601 |
| Merged runs | seven run releases merged on 2026-12-08T16:18:24Z; see the merged `dataset-card.md` |
| Selected tasks | 103 |
| Sample SHA-256 | `e1cb7f8f7f81b25eaa8402c501afe64814b6e4388f29761d4c8853299ec7f95d` |
| Prompt-only SHA-256 | `d4f3c8a30de5e513045dbc9db03798418d5d9cc51105aac57cefcdc55f23344c` |
| Task-set SHA-256 | `a4a317c6297f769f7b483908222cf0572831a5d41dda863d44b754cf6618c02c` |

## Rule

For each answer meaning, fill up to ten tasks from the highest
`task_reasoning_step_count` downward. Take as many tasks as the highest step
supplies, then continue at the next lower step. If the meaning's total supply is
below ten, take all of it. Inside each step, balance target categories by
largest remainder, then greedily maximize clue-type, clue-operation, set, and
clue reduction form coverage with program novelty and a seeded tie-break
(`seed=20261208`). Every sampled row is relabelled `split=test`.

For example, if `area` had 20 tasks at step 8, 18 at step 9, and 5 at step 10,
the sample would take the five step-10 tasks and five step-9 tasks. The sampler
implements this in
[`tools/manual-verification/canary_sample.py`](../../tools/manual-verification/canary_sample.py);
the contract is
[`canary-sample.md`](../dataset/implementation/devtools/canary-sample.md).

## Selection

| Answer meaning | Available | Selected | Steps |
|---|---:|---:|---|
| angle | 117 | 10 | 10: 10 |
| area | 133 | 10 | 10: 10 |
| count | 150 | 10 | 10: 10 |
| distance | 3 | 3 | 9: 2, 8: 1 |
| extent | 18 | 10 | 1: 10 |
| identity | 1179 | 10 | 6: 9, 5: 1 |
| length | 233 | 10 | 9: 10 |
| membership | 18 | 10 | 1: 10 |
| position | 3850 | 10 | 10: 10 |
| rank | 1194 | 10 | 10: 10 |
| volume | 706 | 10 | 10: 4, 9: 6 |
| **total** | **7601** | **103** | |

`distance` has only three tasks in the whole release, so it is included in
full. `extent` and `membership` exist only at step 1 in this release, so their
highest available step is 1. The step mix of the sample is step 10: 54, step 9:
18, step 6: 9, step 1: 20, step 5: 1, step 8: 1. Target categories are face 58,
solid state 20, region 15, edge 10.

## Reuse of the step-10 canary

The step-10 canary already measured 54 tasks. The new sample shares 44 of them;
all 44 are step-10 tasks, because the step-10 sample covered only that step.

| Meaning | Step-10 run | New sample | Shared | New-only |
|---|---:|---:|---:|---:|
| angle | 10 | 10 | 7 | 3 |
| area | 10 | 10 | 8 | 2 |
| count | 10 | 10 | 6 | 4 |
| distance | 0 | 3 | 0 | 3 |
| extent | 0 | 10 | 0 | 10 |
| identity | 0 | 10 | 0 | 10 |
| length | 0 | 10 | 0 | 10 |
| membership | 0 | 10 | 0 | 10 |
| position | 10 | 10 | 9 | 1 |
| rank | 10 | 10 | 10 | 0 |
| volume | 4 | 10 | 4 | 6 |
| **total** | **54** | **103** | **44** | **59** |

`task-ids-new.txt` holds the 59 new-only ids. A run over that list reuses the
44 measured tasks and adds only the 59 new ones. At the step-10 canary's
per-attempt cost, the new-only set is about 413 attempts and roughly $3.8; the
44 repeats would be about $2.9. The three modes keep the same 3/2/2
distribution.

## Two persisted datasets

Both subsets are materialized as Parquet so a run can point at the one it
needs. The remainder is the full sample filtered to `task-ids-new.txt`; it is a
strict subset of the full sample, not a separate draw.

| Dataset | Rows | Sample SHA-256 | Prompt-only SHA-256 |
|---|---:|---|---|
| Full highest-step sample | 103 | `e1cb7f8f7f81b25eaa8402c501afe64814b6e4388f29761d4c8853299ec7f95d` | `d4f3c8a30de5e513045dbc9db03798418d5d9cc51105aac57cefcdc55f23344c` |
| Remainder (new-only) | 59 | `ec935e7b5f002c241d39d447aef409ec22055d07d041fe850fbf8622285e5b84` | `227882f00e4bb4a0c3d74aa89f8a8fbdbb1481485e3a943eb0cd355b372065e7` |

The full set is for LLM models that have not measured any of these tasks. The
remainder is for the LLM model that already measured the 44 shared step-10
tasks and must not repeat them. The old and new run directories can be read
separately; the report builder treats each run directory as one mode, so a
single pooled 103-task report needs either a report-side pooling change or a
task-level merge.

## Commands

```bash
cd <repository root>

uv run python tools/manual-verification/canary_sample.py \
  --release runs/manual_verification/p1-merge-2026-12-07/merged/release.parquet \
  --out runs/manual_verification/canary-topsteps-2026-12-08 \
  --per-meaning 10 \
  --seed 20261208

/tmp/opencode/cadqa-generator-canary eval prompt-only \
  --release runs/manual_verification/canary-topsteps-2026-12-08/sample.parquet \
  --out runs/manual_verification/canary-topsteps-2026-12-08/prompt-only.parquet
```

The prompt-only view has 103 rows and the seven columns the eval runner
expects. The sampler was run from branch `canary-sample` at commit `29a65f2`;
the generator binary is the 2026-12-08 build used by the step-10 canary.

## Artifacts

- `runs/manual_verification/canary-topsteps-2026-12-08/sample.parquet`
- `runs/manual_verification/canary-topsteps-2026-12-08/prompt-only.parquet`
- `runs/manual_verification/canary-topsteps-2026-12-08/sample-remainder.parquet`
- `runs/manual_verification/canary-topsteps-2026-12-08/prompt-only-remainder.parquet`
- `runs/manual_verification/canary-topsteps-2026-12-08/task-ids.txt`
- `runs/manual_verification/canary-topsteps-2026-12-08/task-ids-new.txt`
- `runs/manual_verification/canary-topsteps-2026-12-08/selection.json`
- `runs/manual_verification/canary-topsteps-2026-12-08/run-new-only.sh`

The step-10 sample and its run stay under
`runs/manual_verification/canary-step10-2026-12-08/` for comparison.

## Limitations

- This is a canary sample, not a failure-rate estimate and not a release
  selection.
- The highest-step-first fill is a deliberate bias: results describe the hardest
  available tasks, not the release average. The 2026-12-08 step-10 canary and
  this sample are not directly comparable because the release tables differ.
- The merged release's runs do not yet include the step-8/9/10 tail run that was
  still executing when the sample was built. A later merge can change the
  supply and therefore the sample.
