# Rebuild the trajectory bundle on one shared task sample

**Date:** 2026-12-10. **Status:** the corrected bundle is prepared locally;
the Hub still serves the 2026-12-09 bundle. Branch `eval-publish` awaits the
owner's squash-merge.

## Purpose

The 2026-12-09 upload
([`2026-12-09-publish-trajectories.md`](2026-12-09-publish-trajectories.md))
published 2,170 sessions while the paper reports 2,100 trials, 700 per LLM
model. This record explains the difference, changes the publisher so the same
mistake cannot be published again, and prepares the corrected bundle.

## What was wrong

`DeepSeek-V4.1-Flash-1017` was run as two arms: the `step10` canary (54 tasks)
and the `topsteps` canary (59 tasks, 56 after the `distance` exclusion). The
`step10` canary was screened before the 103-task sample was frozen, and ten of
its tasks never entered that sample. The publisher copied each named run's task
set, so those ten tasks were published as 70 DeepSeek sessions
(10 tasks × 7 sessions) that no other model ran:

| | Published 2026-12-09 | Paper's sample |
|---|---:|---:|
| `DeepSeek` sessions | 770 | 700 |
| `Hy4-flash` sessions | 700 | 700 |
| `MiMo-V2.6-Flash` sessions | 700 | 700 |
| **total** | **2,170** | **2,100** |

Hy4 and MiMo were clean: both ran the same 103 tasks across three modes, and
both lost the same three `distance` tasks.

## The change

`eval publish` now publishes only the tasks that **every** LLM model in the
bundle answered. The runs are read in full before anything is written, the
shared sample is the per-model intersection of their task sets (after the
answer-meaning filter), and a bundle whose arms share no task is refused. A
per-arm exclusion that already existed is reused, so the arms' reports and the
card are recomputed over the published tasks; `reports/publication.json` gains
`out_of_sample_task_count` (10 here) beside `excluded_task_count` (3
`distance`), and the card gains a bullet naming both.

Contract: [`publication.md` §3](../eval/implementation/publication.md),
decision `EV-21`. Tests: `eval/tests/test_publish.py` covers a task only one
measured model ran (it is published for neither) and the no-shared-task
refusal.

## The rebuilt bundle

Same twelve runs, same filters, rebuilt at
`runs/manual_verification/eval-publish/2026-12-10/`:

| LLM model | Sample | Arms | Sessions | Correct | Rate | Published cost |
|---|---|---:|---:|---:|---:|---:|
| `DeepSeek-V4.1-Flash-1017` | step10 | 3 | 308 | 243 | 78.9% | $2.96 |
| `DeepSeek-V4.1-Flash-1017` | topsteps | 3 | 392 | 372 | 94.9% | $1.48 |
| `Hy4-flash` | multimodel-103 | 3 | 700 | 586 | 83.7% | $3.06 |
| `MiMo-V2.6-Flash` | multimodel-103 | 3 | 700 | 515 | 73.6% | $6.41 |
| **total** | | **12** | **2,100** | **1,716** | **81.7%** | **$13.90** |

Every model now carries 100 tasks × 7 sessions = 700. The three DeepSeek
`step10` arms carry 44 tasks instead of 54; every other arm's counts are
unchanged. The 2,100 retained session files are byte-identical to the upload
(`sha256` compared file by file); 70 files were dropped and none were added.

## Commands

```bash
PYTHONPATH=.worktrees/eval-publish uv run python -m eval publish \
  --run step10=runs/manual_verification/canary-step10-2026-12-08/no_tools/eval \
  --run step10=runs/manual_verification/canary-step10-2026-12-08/numpy/eval \
  --run step10=runs/manual_verification/canary-step10-2026-12-08/cadquery/eval \
  --run topsteps=runs/manual_verification/canary-topsteps-2026-12-08/no_tools/eval \
  --run topsteps=runs/manual_verification/canary-topsteps-2026-12-08/numpy/eval \
  --run topsteps=runs/manual_verification/canary-topsteps-2026-12-08/cadquery/eval \
  --run multimodel-103=runs/manual_verification/multimodel-canary-103-2026-12-08/hy4-flash/no_tools/eval \
  --run multimodel-103=runs/manual_verification/multimodel-canary-103-2026-12-08/hy4-flash/numpy/eval \
  --run multimodel-103=runs/manual_verification/multimodel-canary-103-2026-12-08/hy4-flash/cadquery-rerun/eval \
  --run multimodel-103=runs/manual_verification/multimodel-canary-103-2026-12-08/mimo-v2.6-flash/no_tools/eval \
  --run multimodel-103=runs/manual_verification/multimodel-canary-103-2026-12-08/mimo-v2.6-flash/numpy/eval \
  --run multimodel-103=runs/manual_verification/multimodel-canary-103-2026-12-08/mimo-v2.6-flash/cadquery/eval \
  --out runs/manual_verification/eval-publish/2026-12-10 --force
```

`PYTHONPATH` points at the branch worktree because the tool's change is not on
`main` yet; the run directories live in the primary checkout's ignored `runs/`.

## Outcome

Prepared, not uploaded: the tool never uploads, and the Hub dataset
`MRiabov/LongCAD-QA-trajectories` still serves commit `70147c9` (2,170
sessions). Replacing it is one directory upload of
`runs/manual_verification/eval-publish/2026-12-10/`, which also replaces the
card and reports, so the published numbers follow the files.

## Artifacts

- Corrected bundle:
  `/home/maksym/Work/proj/Problemologist/CAD-QA/runs/manual_verification/eval-publish/2026-12-10/`
- Superseded bundle:
  `/home/maksym/Work/proj/Problemologist/CAD-QA/runs/manual_verification/eval-publish/2026-12-09/`
- Tool: `eval/publish.py`; tests: `eval/tests/test_publish.py`.
