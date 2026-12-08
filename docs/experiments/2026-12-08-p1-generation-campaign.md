# P1 generation campaign, 2026-12-06 to 2026-12-08

Date: 2026-12-08 · Status: in progress. Every count below is read at
2026-12-08T06:07Z, the moment the last merge ran; the runs keep appending
accepted definitions between readings.

## Purpose

Record where the P1 campaign stands, and what its cost curve says about how the
next campaign should size its program pool. The campaign runs three generator
processes at once on one 8-thread machine: a mixed-steps run (T), a cheap-steps
run (B), and one focused single-step run at a time. Their releases are unioned
into one dataset by `task_id`.

## Question

Does the rising cost of a tail task come from the search (`03b` cover
expansion), or from the pool being too small to hold the programs the tail
steps need? The answer decides whether the next campaign should search harder
or select more programs up front.

## Dataset and splits

- External dataset revision
  `sha256:957313d5bfd1320b393ef458046d2f5308875131c6b593311fe05119b7e14a44`.
- Program pool: `active_count 1,500`, reserve 300–450, `family_cap 2`,
  `collection_minimum 300`, `usable_floor 1,000`. `01b` selected 1,804 rows
  (1,500 active + 304 reserve); `02c` built 1,459 graphs for T.
- Candidate target: 20,000 for a 10,000 release target (oversampling 2). The
  run names' "10k" is the release task target, not the program count: every run
  used the same 1,500-program selection policy.
- Splits: train/validation/test 0.70/0.15/0.15 planned per release. The merge
  re-derives a family's split from `sha256(release_seed:family)`, because the
  per-release assignment is composition dependent and changes as runs join.

Tail-run targets differ only in the step share and the release size:

| Run | Steps | Release target | Candidate target |
|---|---|---|---|
| step 10 | 10 | 500 | 1,000 |
| step 9 | 9 | 1,000 | 2,000 |
| step 8 | 8 | 1,500 | 3,000 |

## Runs

| Run | Steps | Started (UTC) | Last `03b` write | Definitions | Failure rows | Productive programs | Release |
|---|---|---|---|---|---|---|---|
| T mixed | 1–10 | 12-06 08:52 | 12-08 05:51 | 2,352 | 1,090 | 1,189 | none |
| B base | 1–5 | 12-06 18:55 | 12-07 14:03 | 4,956 | 2,933 | 1,346 | none |
| step 10 | 10 | 12-07 12:01 | 12-07 12:20 | 205 | 928 | 205 | 138 |
| step 9 | 9 | 12-07 18:21 | 12-07 21:31 | 322 | 813 | 288 | 270 |
| step 8 | 8 | 12-07 21:37 | 12-08 06:06 | 578 | 907 | 467 | none yet |
| step 6, step 7 | 6, 7 | queued | — | 0 | 0 | 0 | none |

"Definitions" is the row count of `03b` candidate parts; "failure rows" is the
`03b` failure parts; "productive programs" is the distinct `program_sha256` in
the accepted parts. B's last accepted definition landed 16.1 h before the
reading while its process stayed alive; it has written nothing since.

The parts are rewritten on the flush cadence (`--flush-interval 60s
--flush-rows 2000`), so a definition can land without a round boundary. A jump
in a run's count mid-round is fill progress, not a new expansion round.

## Merged release

The union of the two finished tail releases is 408 tasks, written
`2026-12-08T06:07:18Z`:

| Run | Release | Tasks |
|---|---|---|
| step 10 | `cadqarel:f56ac33d…98d6` | 138 |
| step 9 | `cadqarel:4793a281…d9ec` | 270 |

Zero duplicate `task_id`s collapsed, 218 distinct answers, 336 distinct
programs, 312 program families. T, B, and step 8 have no release manifest yet,
so the union grows as each run releases; a run boundary is not a merge
boundary.

## Where the compute goes

`03b` records every cover search sample in `costs.json`. A sample is one
(program, target) search; it stops at the `search_budget` of 20,000 expansions.

| Run | Samples | Expansions | On cap-hitting searches | Share of work at cap | Expansions per accepted definition |
|---|---|---|---|---|---|
| B (steps 1–5) | 6,401 | 26,383,322 | 15,463,306 | 58.6% | 5,324 |
| T (steps 1–10) | 5,668 | 66,784,488 | 58,238,404 | 87.2% | 28,395 |
| step 8 | 3,370 | 43,735,188 | 41,733,485 | 95.4% | 75,666 |
| step 9 | 2,681 | 33,534,346 | 32,271,417 | 96.2% | 104,144 |
| step 10 | 2,388 | 28,276,411 | 27,049,909 | 95.7% | 137,934 |

A step-10 definition costs 26× a cheap-step definition, and in the tail runs
almost all of that spend is searches that exhaust the budget and define
nothing. The cap rate rises with the step, in T:

| Step | 1–2 | 3 | 4 | 5 | 6 | 7 | 8 | 9 | 10 |
|---|---|---|---|---|---|---|---|---|---|
| Samples at cap | 0% | 1.2% | 13.1% | 27.5% | 39.4% | 68.3% | 71.6% | 78.8% | 86.4% |

That is the observed "exponential" shape: each step up the ladder converts a
larger share of the search budget into work that yields no definition.

## Pool coverage

T turned 1,189 of its 1,459 graphs into at least one definition (81%); B 1,346
(92%); step 8 467 (32%). The cheap steps therefore consume nearly every
program the pool can make productive, and the tail then re-searches the same
graphs to the cap. The tail runs are not short of untried programs; they are
short of programs whose graph supports the step.

Supply is not the constraint on a larger pool. In-scope C metadata:

| Collection | Rows | Distinct code hashes | Family keys |
|---|---|---|---|
| ABC-C | 763,062 | 635,129 | 474,363 |
| CADEvolve-C-core | 60,896 | 60,176 | 7,046 |
| ShapeNet-C | 105,200 | 94,263 | 26,993 |

Family keys are `01b`'s `DeriveFamily` output, recomputed over the metadata;
code hashes are `normalized_source_code_hash`. With `family_cap 2`,
CADEvolve-C-core alone can seat at most 14,092 active programs from its 7,046
families; the other two collections are far larger. A 10,000-program selection
is feasible on supply.

## The expansion stop

At `2026-12-07T18:35:44Z` the owner stopped T's program expansion by bumping
the ledger from expansion round 2 to 3 (the plan budget), so the next `03c`
pass refuses further program expansion and the run proceeds to `03d`/`04`/`05`
to export. Backup:
`03a-allocate-task-quotas/target-ledger.json.before-stop-expansion`.

## Hindsight: size the pool before spending the search budget

The pool cost is linear and cached; the search cost is per search and not
cached. `02b` recomputed 1,092 units and reused 383 from the shared cache, in
2,642,775 ms (44.0 min), at `--jobs 4` while three runs competed for 8 threads.
A 10,000-program pool extrapolates to about 6.7 h of `02b` once, paid into the
shared cache and reused by every later run — against tail runs that spend 95%+
of tens of millions of expansions on budget-exhausted searches, every time.

The recommendation is to raise `active_count` before the next campaign instead
of leaning on expansion rounds and a larger `search_budget`. It is not applied
here: the pool-size contract is
[`01b`](../dataset/implementation/pipeline/01b-select-program-pool.md#pool-sizing-and-expansion)
and the expansion budget is
[`03c`](../dataset/implementation/pipeline/03-task-generation/03c-resolve-deficits.md),
so the change is decided in those docs, not in this record.

Two things a larger pool makes worse and should be measured, not assumed:

- **Wall time moves to the pool build.** 10,000 programs at ~2.4 s each at these
  settings is hours of `02b`, and it must run before `03` starts.
- **Only 67% of step-10's accepted definitions reached its release** (138 of
  205), and 84% for step 9 (270 of 322), so the pool multiplier is spent before
  the release checks have their say.

`[unverified — needs a run]` both the 6.7 h extrapolation on a cold pool and
the cache-hit rate on a 10,000-program selection; only the cap shares, the
expansions per definition, the coverage, and the supply counts are measured.

## Failures

Failures are rows, not aborts. The leading reason in each run is `no_cover`
(T 733 of 1,090; B 1,345 of 2,933; step 8 606 of 907), followed by
`choice_set_shortcut` and `predicate_margin`. B's 16-hour silence with a live
process is worth a look at its log before it is called a stall;
`[unverified — needs the B log]`.

## Artifacts

| Path | Content |
|---|---|
| `/home/maksym/Work/proj/Problemologist/CAD-QA/runs/manual_verification/p1-full-10k-rebalanced-2026-12-06/` | T run root, launcher, balance policy |
| `/home/maksym/Work/proj/Problemologist/CAD-QA/runs/manual_verification/p1-base-1-5-2026-12-06/` | B run root |
| `/home/maksym/Work/proj/Problemologist/CAD-QA/runs/manual_verification/p1-tail-focused-2026-12-07/` | focused-step roots, launcher |
| `/home/maksym/Work/proj/Problemologist/CAD-QA/runs/manual_verification/p1-merge-2026-12-07/merged/` | union release and manifest |
| `/home/maksym/Work/proj/Problemologist/CAD-QA/runs/cache/` | shared cache for `02b` and the dev cache |

## Reproduce

Each run's launcher is `run.sh` in its root. All share this flag set; per run
only `--runs-root`, the balance file, seeds, shard count, and jobs differ:

```bash
/tmp/opencode/cadqa-generator-10k run --scope p1 \
  --balance <run>/balance.yaml \
  --checks <repo>/generator/config/release-checks-dev.yaml \
  --scope-constants <repo>/generator/config/p1/scope-constants.yaml \
  --invalidations <repo>/generator/config/invalidations \
  --coverage-fixtures <repo>/docs/dataset/implementation/pipeline/testing/fixtures/coverage-fixtures.json \
  --runs-root <run>/runs \
  --external-dataset <primary>/data/cadevolve_sources.parquet \
  --external-dataset-revision sha256:957313d5bfd1320b393ef458046d2f5308875131c6b593311fe05119b7e14a44 \
  --selection-policy <run>/selection.yaml \
  --plan-seed 20261128 --release-seed 20261128 \
  --shard-count 16 --jobs 8 --flush-interval 60s --flush-rows 2000 \
  --cache-dir <primary>/runs/cache --log-level info
```

T used `--jobs 4`, B `--jobs 8 --shard-count 16`, the focused runs
`--jobs 8 --shard-count 32`. The counts above come from reading
`03b-construct-task-definitions/parts` and `failures` row counts with
`pyarrow.parquet`, and summing `expansions` over `costs.json`
`plans[].samples[]`; the merge is
`runs/manual_verification/p1-merge-2026-12-07/merge_releases.py`.

## What this does not cover

- No release-check verdict for the union: the manifest's `checks` are the
  runs' own, not re-derived for the merged set.
- No quality read of the 408 merged tasks; that is the canary study's job.
- The pool-size recommendation is a projection, not a measured run.
