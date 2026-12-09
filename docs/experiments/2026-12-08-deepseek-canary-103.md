# DeepSeek 103-task canary, 2026-12-08

Date: 2026-12-08 · Status: completed run. The run extends the step-10 canary to
the full highest-step sample without re-measuring the tasks the step-10 canary
already graded. The sample itself is in
[`2026-12-08-canary-topsteps.md`](2026-12-08-canary-topsteps.md).

## Purpose

The 103-task highest-step sample mixes 44 tasks shared with the step-10 canary
and 59 new tasks. DeepSeek had already measured the 44, so this run evaluated
only the 59-task remainder and reused the existing grades for the rest. The
result is a complete 103-task view for one LLM model at the same 3/2/2 trial
distribution.

## Datasets

| Dataset | Rows | Sample SHA-256 | Prompt-only SHA-256 |
|---|---:|---|---|
| Full highest-step sample | 103 | `e1cb7f8f7f81b25eaa8402c501afe64814b6e4388f29761d4c8853299ec7f95d` | `d4f3c8a30de5e513045dbc9db03798418d5d9cc51105aac57cefcdc55f23344c` |
| Remainder (new-only) | 59 | `ec935e7b5f002c241d39d447aef409ec22055d07d041fe850fbf8622285e5b84` | `227882f00e4bb4a0c3d74aa89f8a8fbdbb1481485e3a943eb0cd355b372065e7` |

The remainder is the full sample filtered to `task-ids-new.txt`. Both are
`split=test` and keep the release columns unchanged.

## Configuration

| Field | Value |
|---|---|
| LLM model | `deepseek-ai/DeepSeek-V4.1-Flash-1017` on DeepInfra |
| Decoding | temperature `1.0`, seed `7`, streaming, reasoning effort `low` |
| `no_tools` | 3 trials, flex tier, `eval/configs/canary-low-flex.toml` |
| `cadquery` | 2 trials, flex tier, `eval/configs/canary-low-flex.toml` |
| `numpy` | 2 trials, default tier, `eval/configs/canary-low-default.toml` |
| Concurrency | 30 `no_tools`, 30 `cadquery`, 50 `numpy` |
| Mode environments | `~/.local/share/cadqa/envs/{cadquery,numpy}` |
| Generator | `/tmp/opencode/cadqa-generator-canary-fixed` (built from `c2fb90a`) |
| Run directory | `runs/manual_verification/canary-topsteps-2026-12-08/` |

The first launch used the worktree virtual environment, which has no `openai`
package; all three modes exited before writing a manifest or an attempt, so the
relaunch used the primary checkout's interpreter and cost nothing.

## Outcomes

Remainder, 59 tasks:

| Mode | Tier | Trials | Attempts | Correct | Rate | Cost |
|---|---:|---:|---:|---:|---:|---:|
| `no_tools` | flex | 3 | 177 | 161 | 91.0% | `$0.50` |
| `cadquery` | flex | 2 | 118 | 111 | 94.1% | `$0.24` |
| `numpy` | default | 2 | 118 | 107 | 90.7% | `$0.84` |
| **total** | | **7** | **413** | **379** | **91.8%** | **`$1.58`** |

Combined 103-task sample (44 step-10 grades + 59 remainder grades):

| Mode | Attempts | Correct | Rate |
|---|---:|---:|---:|
| `no_tools` | 309 | 262 | 84.8% |
| `cadquery` | 206 | 187 | 90.8% |
| `numpy` | 206 | 173 | 84.0% |

Combined rate by answer meaning:

| Meaning | Tasks | `no_tools` | `cadquery` | `numpy` |
|---|---:|---:|---:|---:|
| angle | 10 | 26/30 | 20/20 | 18/20 |
| area | 10 | 21/30 | 20/20 | 14/20 |
| count | 10 | 18/30 | 20/20 | 13/20 |
| distance | 3 | 3/9 | 2/6 | 2/6 |
| extent | 10 | 30/30 | 20/20 | 20/20 |
| identity | 10 | 30/30 | 20/20 | 20/20 |
| length | 10 | 30/30 | 19/20 | 20/20 |
| membership | 10 | 30/30 | 20/20 | 20/20 |
| position | 10 | 24/30 | 16/20 | 13/20 |
| rank | 10 | 24/30 | 12/20 | 16/20 |
| volume | 10 | 26/30 | 18/20 | 17/20 |

The remainder is easier than the step-10 slice: `extent`, `identity`, `length`,
and `membership` are saturated in every mode, and only `distance` fails across
all three modes (2 of 6 or 3 of 9). The step-10 `count`, `position`, and `rank`
failures still carry the combined rates down. `distance` has three tasks in the
whole release and is the only meaning the sample cannot fill to ten; the owner
has since withdrawn the meaning, so its two step-9 and one step-8 tasks are
disabled rather than review candidates.

The deep failure review of the 59-task remainder is in
[`2026-12-08-canary-103-failure-analysis.md`](2026-12-08-canary-103-failure-analysis.md).
It finds that 16 of the 34 wrong remainder trials are task defects, not LLM
model failures: two `distance` tasks have a wrong gold, and one `count` task
counts a
seam edge against the glossary. The paper analysis drops the three `distance`
tasks; the owner has also decided to disable the meaning permanently, and the
distance defect is recorded for the release fix.

## Grading defect found and fixed

The first grade pass failed on every arm:

```text
task <id>: gold label "G" is not in choices
```

PyArrow writes `choices` with the standard three-level `list.element` layout,
while the generator writes the legacy repeated-group layout. `parquet-go` read
the standard layout as an empty list, so every multiple-choice row looked like a
release defect. The fix in `c2fb90a` detects the layout and reads the standard
one with an explicit list schema. The responses were already complete, so the
runs were regraded with the fixed generator; no LLM request was repeated.

## Reproduce

```bash
cd <repository root>
bash runs/manual_verification/canary-topsteps-2026-12-08/run-new-only.sh
```

The script runs the three modes against `sample-remainder.parquet` and writes
`report-new-only.json`. Regrading one mode after a reader change:

```bash
python -m eval grade \
  --run runs/manual_verification/canary-topsteps-2026-12-08/no_tools/eval \
  --release runs/manual_verification/canary-topsteps-2026-12-08/sample-remainder.parquet \
  --generator /tmp/opencode/cadqa-generator-canary-fixed
```

## Review artifacts

The combined review copy joins the step-10 and remainder runs under unique run
ids, so one browser reads all DeepSeek rollouts against the 103-task release:

```text
runs/manual_verification/deepseek-canary-103-2026-12-08/
  step10-{no_tools,cadquery,numpy}/eval
  remainder-{no_tools,cadquery,numpy}/eval
```

Start the browser:

```bash
uv run python tools/manual-verification/dataset_browser.py \
  --release runs/manual_verification/canary-topsteps-2026-12-08/sample.parquet \
  --eval-run runs/manual_verification/deepseek-canary-103-2026-12-08/step10-no_tools/eval \
  --eval-run runs/manual_verification/deepseek-canary-103-2026-12-08/step10-cadquery/eval \
  --eval-run runs/manual_verification/deepseek-canary-103-2026-12-08/step10-numpy/eval \
  --eval-run runs/manual_verification/deepseek-canary-103-2026-12-08/remainder-no_tools/eval \
  --eval-run runs/manual_verification/deepseek-canary-103-2026-12-08/remainder-cadquery/eval \
  --eval-run runs/manual_verification/deepseek-canary-103-2026-12-08/remainder-numpy/eval
```

Open `http://127.0.0.1:8765`. The eval trace pane switches the six runs, filters
by mode, and shows the transcripts and grades beside each task.

## Limitations

- This is a canary, not a failure-rate estimate; 3/2/2 trials per task give wide
  intervals.
- The step-10 and remainder runs are separate invocations with the same model
  configuration but different code commits and prompt-only views.
- The combined 103-task numbers are pooled from task outcomes; the report tool
  still treats each run directory as one mode, so `report.json` is per subset.
- The `distance` meaning is under-sampled by release supply, not by the sampler.
