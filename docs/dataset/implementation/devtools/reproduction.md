# Reproduction CLI

**Status:** `available`, 2026-12-07.

**Purpose:** run the dataset generator and the LLM model evaluation from a
short, defaulted command, or fetch a published release for a read-only review,
so a reviewer can reproduce or inspect the work without staging ten environment
variables or downloading the 508 MB CADEvolve cache.

The tool is
[`tools/manual-verification/reproduce.py`](../../../../tools/manual-verification/reproduce.py).
The step-by-step walkthrough is
[`tools/manual-verification/configuration-manual.md`](../../../../tools/manual-verification/configuration-manual.md).
This document owns the tool contract; the walkthrough owns the commands a
person types.

## Invocation

```bash
uv sync --extra cadquery --extra eval
uv run python tools/manual-verification/reproduce.py quickstart
uv run python tools/manual-verification/reproduce.py dev-sample
uv run python tools/manual-verification/reproduce.py fetch
uv run python tools/manual-verification/reproduce.py eval --release <release.parquet>
uv run python tools/manual-verification/reproduce.py eval-study --release <release.parquet>
uv run python tools/manual-verification/reproduce.py review --run <run_dir>
uv run python tools/manual-verification/reproduce.py review --release <release.parquet>
uv run python tools/manual-verification/reproduce.py verify --run <run_dir>
```

Every command has a default for every input. `--help` lists the overrides.

## Commands

| Command | What it does | Network | Wall time |
|---|---|---|---|
| `quickstart` | Runs `01a`–`05` on the committed three-program fixture pool, writes the prompt-only view, and runs the scripted LLM evaluation on five tasks. | none | about one minute |
| `dev-sample` | Runs `01a`–`05` in `--dev-sample` mode over the pinned 100-program CADEvolve slice and the 500-task target. | Hugging Face range reads, about 25 MB | about eight minutes on a 4-job host with a cold cache; about 16 minutes for the full-pool path with `03c` expansion rounds, or about 10 minutes with `02b`/`02c` warm |
| `fetch` | Downloads a published release, prompt-only view, manifest, card, and failures from a Hugging Face dataset repository, verifies the release table hash, and prints the review and evaluation commands. `--with-traces` also downloads the published evaluation traces. | Hugging Face download | seconds |
| `eval` | Runs the Python evaluation runner against a release. The scripted provider is the default; `--provider openai` uses an OpenAI-compatible endpoint and the key in the named environment variable. | none for scripted; the endpoint for openai | minutes for the scripted provider; the LLM model's latency for openai |
| `eval-study` | Runs the three harness modes over the same 20 tasks and three trials, then builds the cross-mode report. The provider is `openai` by default and the key is checked before the first mode starts. | the endpoint | the three modes' LLM latency and sandbox time |
| `review` | Serves a run or an exported release in the dataset browser, deriving the CAD graph, support table, ledgers, and the reproduction's evaluation runs from the input. | none | until stopped with Ctrl-C |
| `verify` | Reads a run or release and prints the counts, split, answer-format, and task-reasoning-step distributions. Exits 1 on an empty table, duplicate task ids, or a manifest count that disagrees with the table. | none | seconds |
| `prepare-pool` | Owner-only: slices a local CADEvolve cache to a run's selected programs, writes the pinned manifest and the small pool, and prints the Hugging Face upload command. | none | seconds after the cache is local |

## Inputs

The `quickstart` command reads only committed fixtures:

- [`pipeline-pool.json`](../pipeline/testing/fixtures/pipeline-pool.json), the
  three-program fixture pool;
- [`release-checks-skeleton.yaml`](../pipeline/testing/fixtures/release-checks-skeleton.yaml),
  the check policy with no check rows;
- [`coverage-fixtures.json`](../pipeline/testing/fixtures/coverage-fixtures.json),
  the coverage fixture set;
- the policy files under `generator/config/`.

It is a real three-program run, not an oracle and not a release: it writes the
tasks the generator produced, and nothing in it is a hand-verified expected
record. An oracle is a checked-in expected record a checker compares against,
and the generator never reads it
([`oracles/README.md`](../pipeline/testing/oracles/README.md#what-an-oracle-is)).

The `dev-sample` command reads
[`dev-sample-pool.json`](../../../../tools/manual-verification/repro/dev-sample-pool.json),
which pins 100 programs to the CADEvolve Parquet cache at Hugging Face revision
`8add14c5e069c73a1aa5c1449ae24c00278d3e0f`. Each row names its Parquet row
group, so the tool fetches only the 93 row groups that hold the selection
instead of the whole file. The selected program text is checked against the
pinned `normalized_source_code_hash`; a moved upstream revision stops the run
instead of producing a different sample. A reviewer can pass a local pool with
`--pool`, or a small uploaded pool with `--pool-repo`.

The `fetch` command reads a published Hugging Face dataset repository. The
default is `MRiabov/cadqa-repro`; `--repo` names another repository,
`--revision` pins a commit or tag, and `--prefix` reads the release files from a
subdirectory. The required files are `release.parquet` and `manifest.json`;
`prompt-only.parquet`, `dataset-card.md`, `failures.parquet`,
`family-split-registry.parquet`, `absence-ledger.parquet`,
`residual-ledger.parquet`, and `task-provenance.parquet` are downloaded when
present. `--with-traces` downloads every file under the `eval-traces/` prefix,
and `--traces-prefix` names another prefix.

The command checks the downloaded `release.parquet` against the manifest's
`release_table_sha256` or `release_table_file_sha256` and stops on a mismatch,
on a manifest with neither field, or on a missing required file.

## Outputs

Every command writes under
`runs/manual_verification/reproduction/<command>/` unless `--out` names another
directory:

```text
quickstart/
  generator                  built generator binary
  inputs/
    cadevolve_sources.parquet
    selection-policy.yaml
    coverage-fixtures.json
  runs/run0001/              the run directory
  prompt-only.parquet
  eval/                      the evaluation run, grades, and report
dev-sample/
  generator
  inputs/cadevolve_sources.parquet
  runs/run0001/
fetch/
  release.parquet
  prompt-only.parquet
  manifest.json
  dataset-card.md
  failures.parquet
  family-split-registry.parquet
  absence-ledger.parquet
  residual-ledger.parquet
  task-provenance.parquet
  eval-traces/
eval/
  generator
  prompt-only.parquet
  eval/
eval-study/
  generator
  prompt-only.parquet
  no_tools/eval/             one mode's attempts, grades, and report
  numpy/eval/
  cadquery/eval/
  report.json                the cross-mode report
```

An optional file a published release does not carry is absent from `fetch/`,
and `eval-traces/` is present only with `--with-traces`.

The dev sample uses the shared cache under `runs/cache/`; `--no-cache` disables
it. `runs/` is gitignored; the tool never writes an artifact into the tracked
tree.

## Evaluation study

`eval-study` runs one LLM model over the same task selection in the three
harness modes and then builds the report that pairs the modes by `task_id`.
The default is 20 tasks and three trials: 180 attempts in total. `--trials`
and `--limit` change the size, and `--split` pins the split; the default split
rule is the same as `eval`.

```bash
export DEEPINFRA_API_KEY=...
uv run python tools/manual-verification/reproduce.py eval-study \
  --release <release.parquet> \
  --model-config eval/configs/example.toml
```

The default provider is `openai`, because a scripted study cannot produce a
result. Before it builds the generator or starts a mode, the command checks
that the API-key variable named by the model configuration is set. A missing
key, a missing release table, or a missing `numpy`/`cadquery` environment stops
the command with a message naming the missing input; no mode runs first. The
mode environments default to `~/.local/share/cadqa/envs/<mode>` and can be
moved with `--mode-env-root`, `--numpy-mode-env`, and `--cadquery-mode-env`.

The command builds the generator and the prompt-only view once, then runs
`no_tools`, `numpy`, and `cadquery` in that order. It asserts that the three
runs selected the same `task_ids` and stops if they did not, so the cross-mode
report never compares different tasks. Each mode writes its own `eval/`
directory; the combined report is `<out>/report.json`.

`--max-cost-usd` is a per-mode cap, so the study's total cap is the sum of the
three. The combined report's `cost_usd` is the measured total. Three trials per
task is a demonstration, not the ten-trial study default; use `--trials 10` for
a result that follows the canary rule.

The printed summary attaches all three runs to the browser:

```bash
uv run python tools/manual-verification/reproduce.py review \
  --release <release.parquet> \
  --eval-run <out>/no_tools/eval \
  --eval-run <out>/numpy/eval \
  --eval-run <out>/cadquery/eval
```

## Fetch

`fetch` is the read-only path for a reviewer who does not regenerate the
dataset. It downloads the published release bundle into
`runs/manual_verification/reproduction/fetch/`, verifies the release table hash
against the manifest, and prints one JSON summary with the downloaded paths and
the `review`, `verify`, and `eval` commands.

The published repository is a Hugging Face dataset repository. `--repo` names
it, `--revision` pins a commit or tag, `--prefix` reads the release files from a
subdirectory, and `--out` moves the local output. `--with-traces` downloads the
published evaluation traces; `--traces-prefix` names the prefix, which defaults
to `eval-traces`.

`fetch` does not download the run-sidecar tables the browser uses for the
review queue, the support table, or clue colours. Those are run artifacts, not
release files. A fetched release therefore opens the Tasks and Distribution
views with a neutral scene and no review queue; human review is the owner's
local run workflow, not a reviewer path.

The published evaluation traces are the evaluation trace export, not the
evaluation runner's run directory. Read them with the Hugging Face evaluation
trace viewer or as files. `review --eval-run` expects the runner's manifest,
attempts, transcripts, and grades, which the release bundle does not carry.

## Review

`review` is the reading surface for every other command's output. It starts the
[dataset browser](dataset-browser.md) on a run or an exported release and prints
the URL. Both inputs carry release tasks; a gold record is not a review input,
and the browser's own `--oracles` mode serves the oracle workflow instead.

A fetched release is read-only: the browser serves its Tasks and Distribution
views, a neutral scene, and no review queue. The run-derived views stay
available only for a run directory or a release inside a run.

`review` defaults to reviewer mode. The browser shows Tasks, Distribution, and
any configured evaluation traces, and hides the review queue, review coverage,
support table, and ledger views. Pass `--no-reviewer` for the owner's full view;
`--reviewer-name` names the reviewer recorded in the task review ledger. The
`quickstart`, `dev-sample`, and `eval` summaries print the owner command with
`--no-reviewer`; the `fetch` summary prints the reviewer command.

```bash
uv run python tools/manual-verification/reproduce.py review --run <run_dir>
uv run python tools/manual-verification/reproduce.py review --release <release_dir>
```

Without an input flag it opens the most recently written run under
`runs/manual_verification/reproduction/`. `quickstart`, `dev-sample`, and `eval`
therefore print a ready-to-paste `review_command` in their JSON summary, so the
path from a finished command to the review is one copy. `--open` opens the URL
once the server is listening, and `--port` moves it off the default 8765.

The command derives the paths the browser otherwise asks for:

- `--graph` from `<run_dir>/02c-build-cad-graph/parts`, so a run with a CAD
  graph colours the clue-bound entities and labels the clues;
- `--eval-run` from the `<output>/eval` directory and its one-level
  subdirectories that the same reproduction output wrote, plus the shared
  `runs/manual_verification/reproduction/eval/eval` directory that the default
  `eval` output writes, so the eval trace pane opens beside the tasks;
- the definitions, support table, absence and residual ledgers, target ledger,
  and release selection from the run directory, through the browser's own
  defaults. A run or release outside a reproduction output opens with only the
  input; the browser's direct flags add those paths when they live elsewhere.

`--eval-run` adds or overrides evaluation runs. `--web-dist` and `--cache-dir`
move the built app and the scene cache. When `dataset-browser/dist` is missing,
the command installs the app's dependencies when they are absent and builds it
with `pnpm`; `--no-build` serves the API without building, and a missing `pnpm`
stops with the build command to run.

The browser runs no pipeline stage and no evaluation. It reads the row set,
executes the served program to tessellate its final solid state, caches one
scene per program and definition, and appends a release row's verdict to the
run's task review ledger. The evaluation run stays the `eval` command's output;
the eval trace pane only reads it. The browser's own document owns the views and
the ledger rule.

## What it does not prove

- A fetched release is not a run. It carries no CAD graph, task definitions,
  support table, or task review ledger, so the browser's review queue, support
  view, and clue colours are unavailable.
- The fetched evaluation traces are the evaluation trace export. They are not
  the evaluation runner's run directory and are not a `review --eval-run` input.
- A dev sample is not a release. Its manifest mode is `dev_sample`, its check
  policy is the dev policy, and the release counts are far below a release.
- A sliced pool is not the full CADEvolve pool. The initial selection is the
  same 100 programs, but `03a` spreads the task target over those 100 instead of
  the full pool, and `03c` has no supplemental programs to request. The pinned
  sample is a self-contained 100-program dev sample; its plan, task counts,
  external dataset manifest hash, `run_id`, and `release_id` differ from the
  recorded full-pool run. The selected programs and the dataset pipeline stages
  are the reproducible claim. Pass the full cache with `--pool` for the exact
  run.
- The scripted provider does not answer the questions. It proves the runner,
  the ledger, the responses file, the grader handoff, and the report writer.
  A real score needs `--provider openai`.
- The tool does not train or fine-tune an LLM model.

## Test

[`tests/manual_verification/test_reproduce.py`](../../../../tests/manual_verification/test_reproduce.py)
covers the fixture input builder, the split choice, the pinned manifest, the
command-line defaults, the fetch URL and path planning, the release hash check,
one local HTTP download of a published bundle, and the review target and
browser argument derivation.
[`tests/manual_verification/test_reproduce_eval.py`](../../../../tests/manual_verification/test_reproduce_eval.py)
covers the study's key and environment preflight, the matched-task assertion,
the three per-mode outputs, and the combined report. The tests do not run
CadQuery or reach the public network; the quickstart command is the end-to-end
check.
