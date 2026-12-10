# LongCAD-QA configuration manual

**Status:** working reference, 2026-12-07. This is the human walkthrough for
reproducing the LongCAD-QA dataset and the LLM model evaluation. It is written
for a reviewer who has the repository and wants the shortest path from a clean
checkout to the artifacts. The tool contract is
[`docs/dataset/implementation/devtools/reproduction.md`](../../docs/dataset/implementation/devtools/reproduction.md);
the run contract is
[`docs/dataset/implementation/run-contract.md`](../../docs/dataset/implementation/run-contract.md).

Everything below is one command. Run every command from the repository root.
The tool fills in the policy paths, seeds, shard count, fixture paths, and
output directories, and prints the artifacts it wrote. Generation and evaluation
are command-line steps; the read-only reading surface for their output is the
[dataset browser](../../docs/dataset/implementation/devtools/dataset-browser.md),
started with `review`.

---

## 0. What you can reproduce

| Path | What it runs | Needs | Time |
|---|---|---|---|
| Quickstart | A real three-program run of the whole pipeline, then the scripted LLM evaluation on five tasks. Not an oracle and not a release. | Nothing beyond the install. No network, no API key. | About one minute. |
| Dev sample | The production scheduler and task constructor on a pinned 100-program slice, 500-task target. | About 25 MB from Hugging Face. | About 8 minutes on a 4-job host with a cold cache; about 16 minutes for the full-pool path. |
| Fetch | Downloads the published release, verifies its release hash, and opens the read-only viewer. | The published repository and revision. | Seconds for the download; the viewer runs until stopped. |
| LLM model evaluation | The Python evaluation runner on a release, with the scripted provider or a real OpenAI-compatible endpoint. | A release; for a real LLM model, an API key. | Minutes for the scripted provider; the LLM model's latency for a real run. |
| Three-mode study | The three harness modes over the same 20 tasks and three trials, then the cross-mode report. | A release, an API key, and the two mode environments. | The three modes' LLM latency and sandbox time. |
| Review | The dataset browser on a run or an exported release. | A run or release from one of the paths above. | Until stopped with Ctrl-C. |
| Verify | A read-only structural summary of a run or release. | A run or release directory. | Seconds. |

The full 10,000-task release is a production run, not a reviewer run. It is
described in [section 8](#8-the-production-release) and is not part of the
one-command path.

---

## 1. Requirements

| Component | Version | Why |
|---|---|---|
| Python | 3.12 | The worker and the evaluation runner. |
| Go | 1.27.4 | The generator binary. The tool builds it. |
| CadQuery | 2.8.0 | `02b` execute CadQuery. |
| OCP | 7.8.0 | CadQuery's kernel. |
| `uv` | current | The repository's Python environment. |

The repository's `uv.lock` pins the Python packages. The tool records the
versions it observed in the run manifest; a different CadQuery or OCP version is
a different `02b` execution environment, and the run recomputes those units.

## 2. Install

From the repository root:

```bash
uv sync --extra cadquery --extra eval
```

`cadquery` installs the CAD kernel. `eval` installs the evaluation runner's
client and sandbox. The default install has neither, so a run without this step
stops at the first `02b` worker request with an import error.

The tool builds the generator with `go build` on its first run and caches the
binary under the output directory. If Go is not on `PATH`, build once and pass
`--generator`:

```bash
(cd generator && go build -o /tmp/cadqa-generator .)
uv run python tools/manual-verification/reproduce.py quickstart --generator /tmp/cadqa-generator
```

The generator starts its Python worker with `LONGCADQA_PYTHON` when it is set,
and otherwise with the repository virtual environment. The tool sets
`LONGCADQA_PYTHON` to the interpreter that runs it, so a worktree without its
own `.venv` still uses the environment you installed.

---

## 2a. Choose a path

There are two reviewer paths. They share the installer, the evaluation runner,
and the browser; they differ in where the release comes from.

| Path | Commands | What you get |
|---|---|---|
| Regenerate | `quickstart` or `dev-sample`, then `eval`, `review`, `verify` | A local run. The browser carries the run's CAD graph, task definitions, support table, and review ledger, so the full review workflow and clue colours are available. |
| Fetch | `fetch`, then `eval`, `review`, `verify` | The published release. The browser is read-only: Tasks and Distribution work, the scene is neutral, and the review queue and support table are unavailable. |

Regeneration is the longer path and proves the dataset pipeline. Fetching is the
short path and proves that a reviewer can read the released tasks and answers.
Human review of task quality is the owner's local run workflow, not a reviewer
path; a fetched release has no review queue by design.

---

## 2b. Fetch a ready dataset

```bash
uv run python tools/manual-verification/reproduce.py fetch \
  --repo MRiabov/LongCAD-QA \
  --revision <commit-or-tag>
```

`fetch` downloads only the release bundle. `release.parquet` and `manifest.json`
are required. `prompt-only.parquet`, `dataset-card.md`, `failures.parquet`,
`family-split-registry.parquet`, `absence-ledger.parquet`,
`residual-ledger.parquet`, and `task-provenance.parquet` are downloaded when the
repository carries them. `--prefix` reads the release files from a
subdirectory, and `--out` moves the local output. The default output is
`runs/manual_verification/reproduction/fetch/`.

The command checks the downloaded `release.parquet` against
`release_table_sha256` or `release_table_file_sha256` in the manifest. A
mismatch, a manifest with neither field, or a missing required file stops the
command. The published `release.parquet` and `manifest.json` must be uploaded as
a pair; a re-uploaded table with an old manifest is a mismatch, not a fetch
retry.

For the trajectory dataset, add `--with-traces`. It downloads every file under
the published `eval-traces/` prefix:

```bash
uv run python tools/manual-verification/reproduce.py fetch \
  --repo MRiabov/LongCAD-QA \
  --revision <commit-or-tag> \
  --with-traces
```

The evaluation traces are the evaluation trace export, not the evaluation
runner's run directory. Read them with the Hugging Face evaluation trace viewer
or as files. They are not a `review --eval-run` input.

The fetch command prints one JSON summary with the downloaded paths and the
ready `review` and `verify` commands. The viewer is read-only, and
`reproduce.py review` already defaults to reviewer mode, so no extra flag is
needed:

```bash
uv run python tools/manual-verification/reproduce.py review \
  --release runs/manual_verification/reproduction/fetch/release.parquet
```

It shows the Tasks and Distribution views with a neutral scene. It does not
show the review queue, the support table, or clue colours, because those are
run artifacts and the release bundle does not carry them. Use a regenerated run
for the full browser experience.

---

## 3. Step 1 — quickstart run

```bash
uv run python tools/manual-verification/reproduce.py quickstart
```

This is the first command to run after the install. It runs the whole pipeline
on three real CADEvolve programs, writes the prompt-only view, and runs the
scripted LLM evaluation on five tasks.

It is a trial run, not an oracle and not a release. An oracle is a checked-in
expected record that a person verifies and a checker compares against; the
generator never reads one. The quickstart produces the tasks itself, live, from
the committed three-program fixture pool, so it shows that every pipeline stage
runs and gives a real task set to open in the browser. Whether the tasks are
good is what the gold oracles and the dev sample are for.

What it produces under `runs/manual_verification/reproduction/quickstart/`:

```text
generator
inputs/cadevolve_sources.parquet
inputs/selection-policy.yaml
inputs/coverage-fixtures.json
runs/run0001/                      the run directory
prompt-only.parquet                49 rows
eval/                              attempts, responses, grades, report.json
```

The quickstart's release has 49 rows and 5 failure rows. All 49 rows are in the
`train` split: the program families in the exported rows landed there, and the
split rule keeps a family in one split. The scripted provider submits a fixed
answer, so the report is `underpowered` with a 0.0 pass rate; that is expected.
The point of the quickstart is that the runner, the ledger, the responses file,
the grader, and the report writer all complete.

The quickstart uses the skeleton check policy
([`release-checks-skeleton.yaml`](../../docs/dataset/implementation/pipeline/testing/fixtures/release-checks-skeleton.yaml)),
which has no check rows. It exports a release table without running the
production release checks. That is deliberate: three programs cannot meet a
10,000-task release, and the quickstart proves the mechanics, not the release
contract.

If the command prints a JSON summary with `"row_count": 49` and
`"eval_report"`, the quickstart passed. Keep the printed paths; they are the
artifacts to inspect. The summary's `review_command` opens the quickstart run in
the dataset browser:

```bash
uv run python tools/manual-verification/reproduce.py review --no-reviewer --run \
  runs/manual_verification/reproduction/quickstart/runs/run0001
```

`--no-reviewer` opens the owner's full view. Without it, `reproduce.py review`
uses the reviewer view, which hides the review queue, support table, and
ledgers. The quickstart's tasks, the review queue, the distribution counts, and
the five scripted attempts are then readable as one view;
[section 6](#6-step-4--review-in-the-dataset-browser) describes what each view
answers.

---

## 4. Step 2 — pinned dev sample

```bash
uv run python tools/manual-verification/reproduce.py dev-sample
```

This is the production path with the dev thresholds: the same selection, task
quota plan, task constructor, prompt renderer, and release exporter, with a
500-task target over 100 programs. The manifest mode is `dev_sample`; the output
is never a release.

### The input slice

The command does not download the 508 MB CADEvolve cache. It reads
[`tools/manual-verification/repro/dev-sample-pool.json`](repro/dev-sample-pool.json),
which pins 100 programs to the CADEvolve Parquet file at Hugging Face revision
`8add14c5e069c73a1aa5c1449ae24c00278d3e0f`. Each program records its Parquet
row group, so the tool issues HTTP range requests for the 93 row groups that
contain the selection (about 25 MB) and reads no other row group.

The selected program text is verified against the pinned
`normalized_source_code_hash`. If the upstream file or revision moves, the
tool stops and names the drifted program instead of silently sampling different
program text.

If the owner publishes the small pool as a dataset file, pass `--pool-repo
<repo>` (and `--pool-revision <revision>` when it is not the default branch) to
download that one file instead of fetching row groups. The pinned manifest names
the expected pool file.

The selection policy is
[`tools/manual-verification/repro/dev-sample-selection.yaml`](repro/dev-sample-selection.yaml).
Its six `required_ids` are the committed coverage fixture set, so the support
table is derived over the same CAD graphs in every run.

### What it produces

Under `runs/manual_verification/reproduction/dev-sample/`:

```text
generator
inputs/cadevolve_sources.parquet  100 programs
runs/run0001/                     the run directory
```

The run uses the shared cache under `runs/cache/`; pass `--no-cache` for a cold
run.

The command ends with a JSON summary of the release: `release_id`, `task_count`,
`failure_count`, `row_count`, `distinct_task_count`, the split counts, the
answer-format counts, and the task-reasoning-step counts. The full release table
is at `runs/run0001/release/current/release.parquet`. The summary's
`review_command` opens the same run in the dataset browser, with the support
table, the derived ledgers, and the run's CAD graph already attached:

```bash
uv run python tools/manual-verification/reproduce.py review --no-reviewer --run \
  runs/manual_verification/reproduction/dev-sample/runs/run0001
```

`--no-reviewer` restores the owner's full view. That is the pass to read the
dataset rather than its counts: the review queue orders the uncovered
predicates and answer values, Distribution shows the composition at every task
reasoning step count, and opening a task shows the prompt, the answer, and the
final solid state with the target and the clue-bound
entities in colour.

### Expected size and timing

On 2026-12-03 the pinned 100-program sample exported 434 rows from 452
constructed definitions, with 142 failure rows, in about seven minutes on a
4-job host with a cold cache. The split counts were 302 train, 69 validation,
and 63 test. The task-reasoning-step counts were 19 / 57 / 154 / 133 / 71 at
steps 1–5. The command prints the same summary.

On 2026-12-04 the full-pool path (`--pool data/cadevolve_sources.parquet`,
P0, 4 jobs) reached `05` in 15m51s on a shared cache whose `02b` entries covered
only 14 of the 98 executable programs. The initial pass took 8m12s; the rest
was `03c` running three expansion rounds and adding 57 programs. The dominant
stages were `02b` execute CadQuery (2m27s for 84 executions), `03a` allocate
task quotas (2m47s), and `03b` construct task definitions (2m0s, plus 32s in
its first re-entry). The per-round `03c` stages cost another 5m30s. A pinned
100-program run has no supplemental programs to fetch, so it stops after the
initial pass and keeps the roughly eight-minute time above.

A second full-pool pass on the same host, with the 100-program slice's `02b`
and `02c` entries warm and `03b` recomputed, reached `05` in 9m43s. `02b`
reused 98 units in 7.7s and `02c` reused 83 in 1.1s; `03b` still spent 2m12s
constructing definitions, and the three `03c` expansion rounds made up the
remaining 5m40s.

The recorded full-pool dev sample at `runs/dev-condition-count/run0003` exported
352 rows from 362 definitions. Its selection parts name 156 programs: the 100
initial programs plus 56 supplemental programs that `03c` added to fill
deficits. The pinned slice holds only its pinned programs, so `03a` spreads the
500-task target over those programs and `03c` can only ask for programs the
slice contains. Pass `--pool data/cadevolve_sources.parquet` to let `03c`
expand from the full cache. The pinned default is a fast path, not a
self-contained release: if the selection policy or the coverage fixtures have
moved, `01b` stops because a required program is not in the pinned file, and
the pin must be refreshed with `prepare-pool`. The pinned sample reproduces the
selected programs and every pipeline stage; its plan and task counts are its
own.

To reproduce the recorded full-pool run, pass the full cache and let `03c`
expand the pool:

```bash
uv run python tools/manual-verification/reproduce.py dev-sample \
  --pool data/cadevolve_sources.parquet
```

That run reads the 508 MB cache and takes longer. It is the exact path; the
pinned slice is the fast path. Check the cache's SHA-256 against the pin in
[section 11](#11-provenance-pins): the published cache carries no revision
metadata, so the generator cannot check that file for you.

### If the run stops

The run directory is resumable. Run the same command with `--keep`; the
generator skips every completed unit and continues from the first incomplete
pipeline stage.

```bash
uv run python tools/manual-verification/reproduce.py dev-sample --keep
```

The shared cache under `runs/cache/` is safe to delete. A lost cache entry is
a recomputation, not a failure.

---

## 5. Step 3 — LLM model evaluation

The evaluation runner invokes an LLM model on the answer-free prompt-only view
and writes the responses the grader reads. Its contract is
[`docs/eval/implementation/runner.md`](../../docs/eval/implementation/runner.md)
and its own quickstart is [`eval/README.md`](../../eval/README.md).

### Scripted provider

The quickstart already runs the scripted provider on five tasks. To run it on
another release:

```bash
uv run python tools/manual-verification/reproduce.py eval \
  --release <release.parquet> \
  --provider scripted --trials 1 --limit 5
```

This needs no network and no API key. It proves the run directory, the attempt
ledger, the responses file, the grader, and the report. It is not a score: the
scripted provider returns a fixed answer.

### A real OpenAI-compatible endpoint

```bash
export OPENAI_API_KEY=...
uv run python tools/manual-verification/reproduce.py eval \
  --release <release.parquet> \
  --provider openai \
  --base-url https://api.openai.com/v1 \
  --model-name <model-id> \
  --api-key-env OPENAI_API_KEY \
  --trials 10 --limit 72 --max-cost-usd 40
```

`--base-url` and `--model-name` write a temporary model configuration under the
output directory. The key is read from the named environment variable and is
never written to the run directory. A documented endpoint and decoding
configuration is
[`eval/configs/example.toml`](../../eval/configs/example.toml); pass it with
`--model-config` instead of the endpoint flags when the study pins reasoning
effort or a service tier.

The default split is `test` when the release has one, otherwise the split with
the most rows. Pass `--split train`, `--split validation`, or `--split test` to
pin it. The default mode is `no_tools`, which matches the P0 setting: the LLM
model reads the program text and has no CadQuery access. The `numpy` and
`cadquery` LLM harness modes need a prepared read-only mode environment; see
[`eval/README.md`](../../eval/README.md#mode-environments).

### Three-mode study

`eval-study` is the real-run command. It runs the same LLM model over the same
task selection in the three harness modes and builds the cross-mode report:

```bash
export OPENAI_API_KEY=...
uv run python tools/manual-verification/reproduce.py eval-study \
  --release <release.parquet> \
  --model-config eval/configs/example.toml
```

Build the two mode environments once (from `eval/README.md`):

```bash
ENVS=~/.local/share/cadqa/envs
uv venv --python 3.12 "$ENVS/numpy"
uv pip install --python "$ENVS/numpy/bin/python" 'numpy==2.5.5'
UV_PROJECT_ENVIRONMENT="$ENVS/cadquery" uv sync --no-install-project \
  --no-default-groups --extra cadquery --python 3.12
```

The default is 20 tasks and three trials: 180 attempts across `no_tools`,
`numpy`, and `cadquery`. The provider is `openai` by default. Before it builds
anything, the command checks the API-key variable named by the model
configuration and stops with that variable's name when it is unset. It also
stops before the first mode when the release is missing or when the
`numpy`/`cadquery` environment under `~/.local/share/cadqa/envs/` is missing.

The command builds the generator and prompt-only view once, then writes
`no_tools/eval/`, `numpy/eval/`, and `cadquery/eval/` under
`runs/manual_verification/reproduction/eval-study/`, followed by `report.json`
with the mode-transition table. It stops if the three runs selected different
task ids, so the report never compares different tasks. Three trials is a
demonstration; `--trials 10` follows the study's canary rule. `--max-cost-usd`
is per mode, so the total cap is the sum of the three.

The run writes under `runs/manual_verification/reproduction/eval/`:

```text
generator
prompt-only.parquet
eval/
  manifest.json
  attempts.jsonl
  responses/trial-000.jsonl
  transcripts/<task_id>/000.jsonl
  grades/trial-000.parquet
  report.json
```

`report.json` holds the pass-rate cells. The transcripts hold the LLM model's
messages, its tool calls, and each tool result; export them to the Hub session
trace format with `python -m eval traces --run <eval-run>` when a run is to be
published.

The summary's `review_command` opens the release in the dataset browser with
this evaluation run attached:

```bash
uv run python tools/manual-verification/reproduce.py review \
  --release <release.parquet> --eval-run <eval-run>
```

The task list then marks the tasks the run attempted, and the `Traces` pane
shows one session per attempt: the system prompt, the task prompt, the LLM
model's reasoning, each tool call and its output, and the grade. A pass or fail
is the projection of the grade, not a second score. This is the fastest way to
read why a scripted run is `underpowered` or which task a real model failed.

### Fetched release

A reviewer who does not want to regenerate the dataset uses
[section 2b](#2b-fetch-a-ready-dataset). The fetch command downloads the
release, prompt-only view, manifest, card, and failures and verifies the
release hash. The published bundle is the presentation bundle: it is for
review, not for the runner, because its identifiers are text rather than the
typed release's UUID columns. To evaluate, regenerate a typed release with
`quickstart` or `dev-sample` and run the evaluation against that release.

The published session trace directory is the record of a completed evaluation
run. It is not an input to the runner or to `review --eval-run`; it is the
evidence a reviewer reads beside the report. Fetch it with `--with-traces`.

---

## 6. Step 4 — review in the dataset browser

The browser is the reading surface for every artifact above. It reads a run's
rendered rows or an exported release and never the checked-in gold records, and
it never runs the generator or the evaluation. Its own contract is
[`dataset-browser.md`](../../docs/dataset/implementation/devtools/dataset-browser.md).

```bash
uv run python tools/manual-verification/reproduce.py review --no-reviewer
```

With no input flag the command opens the newest reproduction run. Pass `--run`
or `--release` to choose one, `--open` to open the URL when the server is
listening, and `--port` to move it off 8765. It prints the URL before it starts
serving; Ctrl-C stops it.

`reproduce.py review` defaults to reviewer mode. It shows Tasks, Distribution,
and any configured evaluation traces, and hides the review queue, review
coverage, support table, ledger views, review-state filter and status badges,
and the task detail's `Other` group. A gold record keeps only its `Full prompt`
and `Answer` panels. Pass `--no-reviewer` for the owner's full view.
`--reviewer-name` names the reviewer recorded in the task review ledger; it is
only used when reviewer mode is off.

The command derives the browser flags the run already answers: the `02c` CAD
graph for the clue colours, the `03a` support table and the derived ledgers, the
`03a` target ledger and the `03d` release selection, and the `<output>/eval`
directory the same reproduction wrote plus the shared
`reproduction/eval/eval` directory the default `eval` output writes, for the
eval trace pane. `--eval-run` adds another evaluation run, `--web-dist` and
`--cache-dir` move the built app and the scene cache, and `--no-build` serves
the API without building the app.

For a fetched release, none of those run-sidecars exist. The browser opens the
release table with the Tasks and Distribution views, a neutral scene, and no
review queue or support table. That is the read-only fetch path in
[section 2b](#2b-fetch-a-ready-dataset). In reviewer mode, the queue, coverage,
support table, and `Other` views are hidden even when a regenerated run carries
their sidecars; `--no-reviewer` restores them.

The views answer different questions:

| View | Read it for |
|---|---|
| Tasks | The prompt, the gold answer, and the final solid state with the target in the target colour and the clue-bound entities in theirs. The `solution` toggle hides the answer overlay, so the prompt can be read without the answer. A fetched release shows a neutral scene. |
| Review queue | The next task to review, ordered by uncovered review predicate and then by uncovered answer type. Owner's full view only (`--no-reviewer`). |
| Review coverage | How much review work is left: one row per review predicate, answer meaning, and answer format, its verdicts, and the current defect tasks. Owner's full view only. |
| Distribution | What the input contains, counted along every filter dimension and at every task reasoning step count. It copies the counts as a Markdown message for an agent. |
| Support table | What the generator can construct at every dimension value and step count, with the reason each unsupported cell carries. Owner's full view only. |
| Eval traces | The configured evaluation run's attempts: grade, reasoning, tool calls, and output, beside the task. |
| Other | The absence ledger, geometry residual ledger, live target ledger, and release selection. These are read-only. Owner's full view only. |

A release row's verdict is `pass`, `pending`, or `defect`, and a `defect` needs
a note. The browser appends each verdict to the run's task review ledger under
`05-validate-and-export-release/review-ledger.parquet`, which is the ledger `05`
reads; `--reviewer-name` names the reviewer. A `pending` row records that the
task was looked at without a decision, and it never covers a predicate or answer
value. This is the owner's review workflow: a fetched release has no ledger and
is read-only.

For a first pass on the quickstart or dev sample, open the review queue, work
the uncovered predicates and answer values, and use Distribution to see which
composition the release actually carries. The scene cache is under
`runs/manual_verification/dataset_browser/cache/`; deleting it costs a
re-tessellation, not a run.

---

## 7. Step 5 — verify a run

```bash
uv run python tools/manual-verification/reproduce.py verify \
  --run runs/manual_verification/reproduction/dev-sample/runs/run0001
```

For a fetched release, use `--release`:

```bash
uv run python tools/manual-verification/reproduce.py verify \
  --release runs/manual_verification/reproduction/fetch/release.parquet
```

The command prints the release identity, the task and failure counts, the number
of distinct task ids, and the split, answer-format, and task-reasoning-step
distributions. It exits 1 when the release table is empty, when a task id
appears twice, or when the release manifest's `task_count` disagrees with the
table. A zero exit code is a structural check, not a release verdict: the
release checks are the `05` pipeline stage's report.

The same summary is at the end of `quickstart`, `dev-sample`, and `fetch`, so a
separate `verify` is only needed when inspecting an existing artifact. It is a
structural gate, not the reading pass: open the artifact with `review` to read
the tasks.

---

## 8. The production release

The production release is one `generator run` with the release policies, the
full active pool, and the review and residual ledgers that the release check
policy requires. It is not a reviewer run: the release target is 10,000 tasks
over at least 1,000 programs, and the wall time is dominated by `02b` CadQuery
execution.

The release path is:

```bash
(cd generator && go build -o /tmp/cadqa-generator .)
/tmp/cadqa-generator run \
  --external-dataset <cadevolve_sources.parquet> \
  --external-dataset-revision sha256:957313d5bfd1320b393ef458046d2f5308875131c6b593311fe05119b7e14a44 \
  --selection-policy <release-selection.yaml> \
  --plan-seed <seed> --release-seed <seed> \
  --scope p0 \
  --runs-root runs/release \
  --cache-dir runs/cache \
  --review-ledger <review-ledger.parquet> \
  --residual-ledger <residual-ledger.parquet> \
  --jobs 8 \
  --cadquery-jobs 4
```

`--jobs` is the logic-pass bound and defaults to the host's logical CPU count,
which counts SMT threads; `--cadquery-jobs` is the `02b` child bound and
defaults to four, capped at `--jobs`. The example is the 4-core, 8-thread
development host: eight logic passes on the logical CPUs and four CadQuery
children on the physical cores. Do not lower `--jobs` to
throttle CadQuery: that also throttles every logic stage, including `03b`; lower
`--cadquery-jobs` instead.

The run-contract document owns every flag and the exit codes
([`run-contract.md` §9.1](../../docs/dataset/implementation/run-contract.md#91-run)).
The production selection policy, the review ledger, and the residual ledger are
owner inputs; they are not committed fixtures. A release without them stops at
`05` on the review gate, by design.

The dev sample is the right place to test a policy or a constructor change. A
full release is the certification pass, recorded once per extraction revision.

---

## 9. What is deterministic, and what is not

A rerun with the same inputs, declared versions, and `journal_shard_count`
produces byte-identical parts and the same `run_id`
([`run-contract.md` §1](../../docs/dataset/implementation/run-contract.md#1-principle-a-run-is-incremental)).
A second `quickstart --keep` run on 2026-12-03 skipped every pipeline stage and
left `release.parquet` at the same SHA-256. The following are expected to differ
across the reviewer paths:

| Difference | Why |
|---|---|
| `run_id` between a sliced-pool run and a full-pool run | `run_id` covers the declared external dataset manifest, and the slice covers 100 programs. |
| `release_id` between the two | It covers the release table and its manifest, including the external dataset manifest hash. |
| Wall time | The cache state, the host's CPU count, and CadQuery's execution time. |
| `02b` units on a different CadQuery, OCP, or Python version | The execution environment is part of the `02b` unit identity. |

The same pinned slice, seeds, and policy files produce the same task rows. The
`dev-sample` command prints the counts to compare; the release table is the
artifact to diff.

A fresh recompute is not always bitwise identical. Two fresh pinned-slice runs
on 2026-12-03 agreed on all 434 task ids, prompts, and gold answers, but six
rows carried a different `definition_sha256`: the measured volume of one solid
state differed in the last decimal place and the shape hash changed with it. The
difference is below the tolerance policy and does not change the question or the
answer. A `--keep` resume reuses the committed parts and is byte-identical; a
forced recompute of the same program can differ in its provenance hash.

The cache is not part of `run_id` or `release_id`. A cache hit is an
optimization; a miss is a recomputation.

---

## 10. Troubleshooting

| Symptom | Cause | Fix |
|---|---|---|
| `cannot find the Go toolchain` or `go: command not found` | Go is not installed or not on `PATH`. | Install Go 1.27.4, or pass `--generator <prebuilt>`. |
| `ModuleNotFoundError: cadquery` | The environment was synced without the CAD extra. | `uv sync --extra cadquery --extra eval`. |
| `set OPENAI_API_KEY` | The endpoint's key variable is not set. | Export the variable named by `--api-key-env`, or pass a model configuration that names its own. |
| `the selection produced no tasks` | The requested split has no rows. | Pass `--split` with a split the release has; the tool prints the split it chose. |
| `pinned source code hash drifted` | The Hugging Face revision moved or the cache file changed. | Use the pinned revision in `dev-sample-pool.json`, or regenerate the pinned manifest with `prepare-pool`. |
| The run stops at `02b` | CadQuery or OCP failed to import, or memory is short. | Check the worker stderr in the log; lower `--cadquery-jobs` (the CadQuery child bound), not `--jobs` (the logic bound); the run resumes with `--keep`. |
| `Address already in use` when `review` starts | Another dataset browser is on the port. | Keep it and open its URL, or pass `--port <n>`. |
| The browser's task list shows a neutral scene | No CAD graph was attached, so no entity can carry a clue colour. | Pass `--graph <run>/02c-build-cad-graph/parts`; `review --run` does this from the run directory. A fetched release has no graph and is expected to be neutral. |
| `Web app ... (not built)` in the `review` banner | `dataset-browser/dist` is missing and the command could not build it, or `--no-build` was passed. | `cd tools/manual-verification/dataset-browser && pnpm install && pnpm build`, or drop `--no-build`. |
| The `Traces` pane is absent in `review` | The browser started without `--eval-run`. | Pass `--eval-run <eval-run>`; a reproduction output's own `eval/` directory is added automatically. |
| `release hash mismatch` from `fetch` | The downloaded release is not the file the manifest names. | Re-run `fetch` with the pinned `--revision`; do not keep a partial or hand-edited release. |
| `the manifest names no release hash` from `fetch` | The published manifest is not a release manifest. | Publish the `05` manifest, which carries `release_table_sha256`. |
| `Review queue: unavailable` for a fetched release | The release bundle has no task definitions or review ledger. | Expected. Use a regenerated run for human review. |
| `Support table: unavailable` for a fetched release | The release bundle has no `03a` support table. | Expected. Use Distribution for the release composition; the support table is a run artifact. |

---

## 11. Provenance pins

| Pin | Value | Home |
|---|---|---|
| CADEvolve dataset repository | `MRiabov/cadevolve-parquet` | Hugging Face |
| CADEvolve revision | `8add14c5e069c73a1aa5c1449ae24c00278d3e0f` | [`dev-sample-pool.json`](repro/dev-sample-pool.json) |
| CADEvolve file SHA-256 | `957313d5bfd1320b393ef458046d2f5308875131c6b593311fe05119b7e14a44` | [`dev-sample-pool.json`](repro/dev-sample-pool.json) |
| Generator version | `cadqa-generator/0.1.0` | `generator/internal/run/cli.go` |
| Python | 3.12 | `pyproject.toml` |
| CadQuery | 2.8.0 | `uv.lock` |
| OCP | 7.8.0 | `uv.lock` |
| Prompt template | `cadqa_prompt_v21` | `generator/config/prompts.yaml` |
| Balance policy | version 1 | `generator/config/balance.yaml` |
| Scope constants | version 5 | `generator/config/scope-constants.yaml` |
| Tolerance policy | version 1 | `generator/config/tolerance.yaml` |

The run manifest records the hashes it observed, so a release names the policy
files and component versions that produced it. A fetched release adds one pin
of its own: the `fetch` command verifies the downloaded `release.parquet`
against `release_table_sha256` in the published manifest, so pin the published
repository revision the dataset card records.

---

## Appendix A — output map

```text
runs/manual_verification/reproduction/
  quickstart/
    generator
    inputs/
    runs/run0001/
    prompt-only.parquet
    eval/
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
```

An optional file a published release does not carry is absent from `fetch/`,
and `eval-traces/` is present only with `--with-traces`.

Every path is gitignored. The tracked inputs are the fixture pool, the pinned
pool manifest, the selection policy, and the policy files under
`generator/config/`.

## Appendix B — owner: refresh the pinned pool

When the selection policy or the selected programs change, regenerate the pinned
manifest and the small pool from a local CADEvolve cache and a run's `01b`
initial selection part:

```bash
uv run python tools/manual-verification/reproduce.py prepare-pool \
  --full-cache data/cadevolve_sources.parquet \
  --selection runs/<run>/01b-select-program-pool/parts/program-selection-initial.parquet \
  --manifest tools/manual-verification/repro/dev-sample-pool.json \
  --pool /tmp/cadqa/dev-sample-pool.parquet
```

The command prints the `hf upload` command for the small pool. `dev-sample`
uses the pinned manifest's row groups by default; pass `--pool-repo` to use an
uploaded pool instead.
