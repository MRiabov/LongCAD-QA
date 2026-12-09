<!-- dont-say: allow-file -- historical analysis record. -->
# Step-10 canary failure modes by harness, 2026-12-08

Date: 2026-12-08 · Status: completed, read-only analysis. This record turns the
per-task findings of
[`2026-12-08-step10-canary-failure-analysis.md`](2026-12-08-step10-canary-failure-analysis.md)
into the three-way failure-mode table used in the paper. It does not change the
dataset, the release, or the canary run.

## Purpose

The paper needs a harness-by-harness split of the canary's wrong trials into
three causes: a wrong entity, failed math, and wrong CadQuery logic. This
record fixes the bucketing rule, the counts, the per-trial audit, and the
sensitivity of the split to the one ambiguous case, so the table is
reproducible and can be checked against the underlying grades.

The parent analysis already names the cause of every failing task. This record
adds the per-trial classification that the task-level verdicts do not expose.

## Data

- Canary: `runs/manual_verification/canary-step10-2026-12-08/`.
- Source release:
  `cadqarel:f56ac33d0e31256b006ab0504a76c09f32f0f58359389d5bc82e95052fa498d6`
  from
  `runs/manual_verification/p1-tail-focused-2026-12-07/step10/runs/run0001/`.
- 54 tasks, 10 reasoning steps, three modes, 378 trials, 310 correct.
- Wrong trials: `no_tools` 33 of 162, `numpy` 23 of 108, `cadquery` 12 of
  108, 68 in total.

## Bucketing rule

Each wrong trial is assigned to exactly one bucket by its root cause, using the
transcript and the executed geometry, not the submitted answer alone.

- **Wrong entity** — the trial picked or fabricated the wrong face, edge,
  region, or candidate set. This includes answering a rank over the whole final
  solid instead of the penultimate set, and answering a different operation's
  region. The submitted value can be a real but eliminated entity, or an entity
  that does not exist in the executed solid.
- **Failed math** — the trial identified the right entity but produced a wrong
  numeric value: arithmetic, a measurement formula, a precision or rounding
  rule, or a floating-point comparison at an exact-equality boundary.
- **Wrong CAD logic** — the trial misread a CadQuery operation's semantics.
  Examples: `extrude(..., both=True)` read as a total distance instead of
  `+/-distance`; an in-plane `transformed(rotate=...)` ignored; a positive
  `cutBlind` treated as removing material when it removes none; a seam edge
  counted or excluded against the answer contract.

A trial that is wrong for more than one reason is placed by the root cause
that explains its submitted value. The two known task defects (the `9b496a7b`
seam contract and the `f7dc4021` angle convention) are counted as model
failures in the primary table and removed in the sensitivity below.

## Table 2 — composition of failures

Each row sums to 100% of that harness's wrong trials.

| Harness | % wrong entity | % failed math | % wrong CAD logic | Wrong trials |
|---|---:|---:|---:|---:|
| No tools | 66.7% (22) | 9.1% (3) | 24.2% (8) | 33 |
| NumPy | 69.6% (16) | 13.0% (3) | 17.4% (4) | 23 |
| CadQuery | 66.7% (8) | 33.3% (4) | 0.0% (0) | 12 |
| **All** | **67.6% (46)** | **14.7% (10)** | **17.6% (12)** | **68** |

## Table 3 — failure rate per trial

Each cell is the bucket count over all trials in that harness, so a row sums to
the harness error rate. Denominators: `no_tools` 162, `numpy` 108, `cadquery`
108.

| Harness | wrong entity | failed math | wrong CAD logic | Total error rate |
|---|---:|---:|---:|---:|
| No tools | 13.6% | 1.9% | 4.9% | 20.4% |
| NumPy | 14.8% | 2.8% | 3.7% | 21.3% |
| CadQuery | 7.4% | 3.7% | 0.0% | 11.1% |

The two views answer different questions. Table 2 is the composition of the
failures and is the paper's "failure modes by harness". Table 3 says how often
each mode costs a trial.

## Audit trail

Every wrong trial appears once. `Trials` are the zero-based trial indices in
the canary grades; the answer and the task id are in the parent analysis and
the grade files.

### No tools (33)

| Task | Trials | Bucket | Why |
|---|---|---|---|
| `a95174c7` | 0, 1, 2 | CAD logic | Ignored the in-plane 4° `transformed(rotate=...)`; answered 90, not 94. |
| `1f78aab9` | 0, 1, 2 | CAD logic | Read `extrude(200, both=True)` as a total 200; invented a notch face. |
| `b65b362c` | 1, 2 | entity | Real cone and cylinder faces that the clue chain eliminates. |
| `ff20a67d` | 1 | math | Right face, measured a 123×6 sub-strip (738 vs 13407). |
| `386e1240` | 0 | entity | Ranked the top fillet; wrong face and wrong ordinal. |
| `386e1240` | 1 | math | Right tube wall, counted 4 edges instead of 6. |
| `422ea998` | 0, 1 | entity | A 48-edge fabrication, then a real but eliminated 40-edge back face. |
| `42403d09` | 0, 2 | entity | Two 3-edge faces that fail the clues. |
| `9b496a7b` | 0, 1 | CAD logic | Correct cylinder, seam-excluded count 2 vs the seam-included gold 3. |
| `a6fd1d74` | 0, 1 | entity | Incomplete candidate set, wrong face. |
| `c6237b60` | 0 | math | Plausible face, counted 3 edges. |
| `c6237b60` | 1 | entity | Wrong 5-edge candidate. |
| `e1f536b4` | 0, 1, 2 | entity | Symmetry guess, not the centroid of any runtime region. |
| `f7dc4021` | 0, 1, 2 | entity | Points outside the final bounding box, from an intermediate state. |
| `0ad5eff3` | 1 | entity | Excluded the target from the reference set; the front face wins. |
| `57d7e059` | 0, 1, 2 | entity | Ranked a large feature set, not the penultimate two faces. |
| `6f01add1` | 1 | entity | Ranked the whole solid, not the penultimate four faces. |
| `d9637bdf` | 1 | entity | Ranked among the 14 final faces. |

### NumPy (23)

| Task | Trials | Bucket | Why |
|---|---|---|---|
| `8539ee5f` | 0 | entity | Fabricated a 20° face; no planar face matches. |
| `a95174c7` | 1 | CAD logic | Ignored the in-plane 4° transform; answered 90. |
| `1f78aab9` | 0 | CAD logic | `extrude(both=True)` misread; answered 1057.87. |
| `360e4911` | 1 | CAD logic | Subtracted a groove from a no-op `cutBlind`; answered 578.14. |
| `b65b362c` | 0, 1 | entity | Real cone faces that the clue chain eliminates. |
| `386e1240` | 0 | math | Right tube wall, counted 4 edges. |
| `386e1240` | 1 | entity | Read R1 as a single face and picked the cone. |
| `42403d09` | 0 | entity | Fabricated a 13-edge answer. |
| `76c9647c` | 0 | entity | Invented a corner patch face. |
| `9b496a7b` | 0 | CAD logic | Seam-excluded count 2. |
| `a6fd1d74` | 0 | entity | Missing candidates; picked a +y cylinder. |
| `195c7741` | 1 | math | Correct value rounded to 2 dp; the grader wants 4 significant figures. |
| `ba9aed2a` | 0 | entity | Misread its own per-clue table; answered 100 instead of 5. |
| `ca24ccbe` | 0 | entity | Wrong end face, with a fabricated x coordinate. |
| `e1f536b4` | 0, 1 | entity | Symmetry guess, not a runtime region. |
| `f7dc4021` | 0 | entity | Bounding-box corner, not a face centroid. |
| `f7dc4021` | 1 | math | Acute-vs-outward-normal angle; picked the back face. |
| `0ad5eff3` | 1 | entity | Excluded the target from the reference set. |
| `57d7e059` | 0, 1 | entity | Wrong large set, then an out-of-turns guess. |
| `76b7c011` | 1 | entity | Ranked the whole six-face set. |

### CadQuery (12)

| Task | Trials | Bucket | Why |
|---|---|---|---|
| `70263aa4` | 1 | entity | Answered the other-side removed region `(5.5, 0, 0)`. |
| `e1f536b4` | 0, 1 | entity | Last operation's region, then the union of all added material. |
| `f7dc4021` | 1 | math | Acute-vs-outward-normal angle; picked the back face. |
| `0ad5eff3` | 1 | entity | Ranked the whole six-face list. |
| `57d7e059` | 1 | math | Zero-margin flip at x = 77.0 (kernel 77.00000000000011). |
| `6f01add1` | 1 | entity | Ranked all 43 final faces. |
| `76b7c011` | 0, 1 | entity | Ranked all six faces. |
| `bf352139` | 0 | entity | Ranked all 18 final faces. |
| `e20f6576` | 0, 1 | math | Zero-margin flip at z = 11.0 (kernel 11.000000000000002). |

## Sensitivity

- **Seam contract (`9b496a7b`, 3 trials).** The gold counts a seam edge while
  the docs describe a seam as not an edge and the prompt renders the seam rule
  only for edge/vertex targets. Excluding these 3 as a task defect:
  `no_tools` CAD logic 6/31 (19.4%), entity 22/31 (71.0%), math 3/31 (9.7%);
  `numpy` CAD logic 3/22 (13.6%), entity 16/22 (72.7%), math 3/22 (13.6%).
- **Answer format (`195c7741`, 1 trial).** Correct value, wrong precision.
  Excluding it: `numpy` math 2/22 (9.1%).
- **Angle convention (`f7dc4021`, one CadQuery and one NumPy trial).** Counted
  as failed math because the error is the acute-vs-outward-normal formula.
  Counting the outcome as a wrong entity instead gives CadQuery 9/3/0
  (75.0% / 25.0% / 0%) and NumPy 17/2/4 (73.9% / 8.7% / 17.4%).
- **Small CadQuery denominator.** 12 wrong trials means each trial is 8.3
  percentage points. The stable reading is the zero: with the kernel, no trial
  failed on CadQuery semantics. Its failures are selection and numerical
  boundary.

## Reproduction

The per-trial answers and grades are in
`runs/manual_verification/canary-step10-2026-12-08/<mode>/eval/`. The joined
per-task view used for this classification is
`/home/maksym/.cache/tmp/opencode/canary-analysis/tasks.json`, produced from
`report.json` and the grade files by the parent analysis. Re-deriving the
counts:

```sh
python3 - <<'PY'
import json
t = json.load(open(
    '/home/maksym/.cache/tmp/opencode/canary-analysis/tasks.json'))
tot = {'no_tools': [0, 0], 'numpy': [0, 0], 'cadquery': [0, 0]}
for task in t:
    for mode, cell in task['modes'].items():
        tot[mode][0] += cell['correct']
        tot[mode][1] += cell['n']
for mode, (ok, n) in tot.items():
    print(mode, ok, n, n - ok)
PY
```

## Limitations

- The split is a root-cause judgment on a small screen: 68 wrong trials, 12 in
  the CadQuery arm. It is a diagnostic of these failures, not a population
  estimate.
- The 59-task remainder that completed the 103-task highest-step sample is
  analysed in
  [`2026-12-08-canary-103-failure-analysis.md`](2026-12-08-canary-103-failure-analysis.md).
  It excludes the defect trials from its model-failure table, so the two
  records do not use the same primary convention.
- The classification depends on the transcripts naming the step that decided
  the answer; where the transcript is silent, the balance of evidence from the
  typed clue chain and the executed geometry decides the bucket.
- The two known task defects are counted as model failures in the primary
  table so the paper's table is a literal failure analysis. The sensitivity
  above gives the values if they are removed.
