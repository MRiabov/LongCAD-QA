# P1 release attempt — 2026-12-03

Prepared 2026-12-03, not started. Everything here is non-destructive until
`start.sh` runs; the run directory already holds the completed `01a`–`02a`
stages and the `02b` reuse plan from the preflight.

## What will run

`command.sh` runs the **full release mode** (no `--dev-sample`): `--scope p1`,
the P1 release balance (`task_reasoning_step_share` for steps 1–10, 10,000-task
floor, candidate oversampling 2), the P1 scope constants (version 6, 1,024
construction facts), the stable 1,500-program slice, seeds `20261128`, 16
shards, 4 jobs, and the shared `runs/cache`.

The binary is built from the current `main` checkout:

```bash
(cd generator && go build -o /tmp/opencode/generator-release .)
```

Two unmerged worktrees change prompt copy (`preamble-conventions`,
`prompt-require-submit-tool`) and one changes a support-probe comment
(`p1-fill-budget`). None is on `main`, so this run uses the `main` prompt set
(`cadqa_prompt_v19`) and `main`'s constructor.

## Preflight result (2026-12-03 20:45)

`run0001` exists and has `01a`–`02a` complete, `02b`–`05` missing. The 02b
reuse plan says:

```text
reuse 99, recompute 1,376, undeclared 0, miss 1,376
```

of 1,475 programs that survived `02a` (25 of 1,500 were rejected). So 02b is
mostly cold: it will execute 1,376 CadQuery programs, then 02c builds 1,475 P1
graphs. Both caches are cold for this scope and program set.

## Expected timing and outcome

Measured per-program execution on cold P1 runs is a mean of ~4–7 s and a p90 of
~13–21 s with a 60 s timeout; at 4 concurrent children that is roughly 30–75
minutes for 02b. 02c is a ~1-core stage; the P0 full pool measured 17.5 minutes
for 1,311 graphs, so expect roughly 15–40 minutes for the larger P1 graphs. 03a
should hit the support-table cache. 03b is the unknown: a cold 500-task dev fill
took about 6.5 minutes, and this run plans 20,000 candidate definitions
(10,000 × oversampling 2), so expect several hours with multiple fill rounds.

**05 is expected to refuse the export.** Under the full release policy it reads
the task review ledger and the geometry residual ledger (neither exists for this
fresh run) and every enforced check is live. Its error names every enforced miss
in one message, and the `04` parts remain the reviewable dataset. A short
`03b` fill or the known `operation`/answer-meaning coverage gaps will surface as
`release_task_count` or coverage misses.

## Start, stop, status

```bash
runs/release/p1-2026-12-03/start.sh    # background, logs to /tmp/opencode/jobs/release-run.log
runs/release/p1-2026-12-03/status.sh   # process, exit code, stage table, last log lines
runs/release/p1-2026-12-03/stop.sh     # SIGINT, exit 130, resumable
```

The run resumes: rerunning `start.sh` continues `run0001` and reuses every
committed part and cache hit. Disk headroom before the start is ~32 GB; the run
and cache share hardlinks on the same filesystem.

## Morning sequence after the run stops

1. `status.sh` — read the stage table. If 03b is short, the deficit ledger is
   `run0001/03b-construct-task-definitions/deficit-ledger.json`; the accepted
   count is the 03b `row_count`.
2. Carry reviewed rows from an earlier run, when any content matches:
   `uv run python tools/manual-verification/carry_review_ledger.py --from <earlier-ledger> --run-dir runs/release/p1-2026-12-03/run0001`
   (defaults to this run's `05-.../review-ledger.parquet`).
3. Review the rendered tasks:
   `uv run python tools/manual-verification/dataset_browser.py --run runs/release/p1-2026-12-03/run0001`
4. Draw the geometry residual sample:
   `uv run python tools/manual-verification/residual_sample.py --run-dir runs/release/p1-2026-12-03/run0001 --sample-size 300 --output runs/release/p1-2026-12-03/run0001/05-validate-and-export-release`
   (the contract is `min(pool_size, 300)` at `bound_p = 0.01`).
5. Accept the derived `extractor_gap` absence rows in an accepted-absences
   document, if any, and accept enforced misses in a known-misses document.
6. Resume with the ledgers, e.g. the same flags as `command.sh` plus
   `--from 05 --residual-ledger <path>/residual-ledger.parquet --accepted-absences <path> --known-misses <path>`.
   The review ledger is read from its default run path.
7. On a clean export, write the evaluation material:
   `generator eval prompt-only --release runs/release/p1-2026-12-03/run0001/05-validate-and-export-release/current/release.parquet --out <prompt-only.parquet>`.
