# Published evaluation traces

**Status:** `available`, 2026-12-09. The bundle that is uploaded to the Hugging
Face Hub as the LongCAD-QA trajectory dataset.

Parent: [`runner.md`](runner.md) §6.1, which defines one run's session trace
export. This document defines the multi-run publication that wraps it.

## 1 — Why the run export is not the published dataset

`python -m eval traces --run <dir>` exports one evaluation run: one LLM model,
one LLM harness mode, one task sample. A published trajectory dataset is
larger than that in three ways, and each is a decision rather than a copy:

- **Several arms.** The same tasks are run under `no_tools`, `numpy`, and
  `cadquery`, and across LLM models. A reader needs them side by side.
- **A filter.** A run's ledger contains every terminal attempt, including
  infrastructure failures that are not LLM model outcomes. It may also contain
  tasks whose answer meaning the release no longer carries. Neither belongs in a
  published LLM model behaviour record.
- **Numbers that match the files.** A run's own report counts attempts the
  bundle does not carry. The published card and reports must be recomputed over
  exactly the attempts that were uploaded.

The one-run export stays the primitive. `eval publish` calls it per arm and
wraps the result.

## 2 — Layout

```text
<out>/
  README.md
  eval-traces/
    <model>/<sample>/<mode>/<task_id>/trial-NNN.jsonl
    <model>/<sample>/<mode>/<task_id>/trial-NNN.retry-N.jsonl
  reports/
    publication.json
    <model>/<sample>/report.json
    <model>/<sample>/<mode>/report.json
    <model>/<sample>/<mode>/manifest.json
```

- `<model>` is the LLM model id's last path segment, slugged to
  `[A-Za-z0-9._-]` (`deepseek-ai/DeepSeek-V4.1-Flash-1017` →
  `DeepSeek-V4.1-Flash-1017`).
- `<sample>` is the caller's label for the task sample (`step10`, `topsteps`,
  `multimodal-103`), so two samples of one LLM model do not collide.
- `<mode>` is `no_tools`, `numpy`, or `cadquery`.
- One file per published attempt. A retried attempt is
  `trial-NNN.retry-N.jsonl`, exactly as the run export writes it.
- `reports/<model>/<sample>/report.json` is the failure-rule report over that
  sample's modes, recomputed over the published task set. The per-arm report and
  the arm's `manifest.json` sit beside it under `<mode>/`.
- `reports/publication.json` is the bundle summary the card is generated from:
  per arm, the tasks, attempts, correct count, cost, and run identity.

`README.md` is a Hub dataset card. Its frontmatter declares one config with a
glob over `**/*.jsonl`; the body is generated from the summary, so the numbers
and the files cannot drift.

## 3 — What is published

An arm is selected by naming a run directory. The tool publishes:

- only an attempt that is the latest attempt for its `(task, trial)` key,
- only a terminal attempt that is **not** an infrastructure failure,
- only an attempt whose task's answer meaning is not excluded,
- only a task that **every** LLM model in the bundle answered.

The last rule keeps the bundle comparable: the published rates answer "how does
one model do on these tasks against the others", so a task that one run never
carried is not published for the runs that did carry it. The runs are read in
full before anything is written, the shared sample is their per-model
intersection, and a bundle whose arms share no task is refused. The shared
sample is what `reports/publication.json` records as
`out_of_sample_task_count`: the tasks these runs hold that fall outside it.

`no_submission` is kept: the LLM model ran, spent tokens, and failed to submit,
which is an LLM model outcome, not a broken run. A failed stream that still
produced output is kept with its partial content, as `EV-14` requires.

The excluded answer meanings default to `distance`, which `DS-REQ-57` withdrew
from the active vocabulary. The filter is explicit (`--exclude-answer-meaning`)
and defaulted, so a new withdrawn meaning is a one-line change here and in the
invocation, not a silent omission.

A run is refused when its manifest status is not `complete`. Superseded starts,
partial runs, sanity samples, and review copies are never selected
automatically: the caller names the run it means, and a repeated
`(model, sample, mode)` key is refused rather than merged.

## 4 — What is recomputed

The failure-rule report is rebuilt with the excluded task ids, so its cells,
totals, and transitions describe the published tasks. The card's per-arm counts
are computed from the published attempts and their grades:

| Field | Meaning |
|---|---|
| `tasks` | Distinct tasks with at least one published attempt. |
| `attempts` | Published session files. |
| `correct` | Published attempts graded `correct`. |
| `rate` | `correct / attempts`. |
| `cost_usd` | Sum of the published attempts' recorded cost. |
| `excluded_task_count` | Tasks dropped because their answer meaning is excluded. |
| `out_of_sample_task_count` | Tasks dropped because another LLM model did not run them. |

The run's total cost, including excluded attempts, is reported separately as
`total_cost_usd` so the filter's effect is visible rather than hidden.

## 5 — Determinism

The session trace files are the run export's bytes: the same transcript and
ledger produce the same file, and publishing twice produces the same
`eval-traces/` tree. `README.md` and the reports are regenerated metadata; the
report carries its generation time, so byte equality is not promised for them.

## 6 — Refusals

The tool stops instead of writing a bundle that misstates a run:

- a run directory has no `manifest.json`;
- the manifest status is not `complete`;
- two runs share one `(model, sample, mode)` key;
- an excluded answer meaning has no matching task (a typo in the flag);
- an arm has no published attempts;
- the arms share no task, so no sample can be compared across LLM models;
- the output directory is not empty and `--force` was not passed.

## 7 — What the bundle does not prove

That an answer is right or a run is reproducible. The grader owns the score
(`E-R5`), and the run identity and manifest record what would be re-run. The
bundle proves what a reader can see: which attempts were published, what the
the LLM model reasoned and did, and what the published rates are.

## 8 — Invocation

```bash
uv run python -m eval publish \
  --run step10=runs/manual_verification/canary-step10-2026-12-08/no_tools/eval \
  --run step10=runs/manual_verification/canary-step10-2026-12-08/numpy/eval \
  --run step10=runs/manual_verification/canary-step10-2026-12-08/cadquery/eval \
  --out runs/manual_verification/eval-publish/2026-12-09
```

The tool never uploads and holds no credentials. Publishing is one directory
upload of `<out>` to the dataset repository.

## 9 — Test

`eval/tests/test_publish.py` builds scripted runs and asserts the layout, the
distance exclusion, the infrastructure-failure exclusion, the duplicate-arm and
stopped-run refusals, the recomputed card numbers, and the session trace bytes'
determinism. Two more tests cover the shared sample: a task that only one model
ran is not published for either, and runs with no common task are refused. The
run export's own contract is [`runner.md`](runner.md) §6.1.
