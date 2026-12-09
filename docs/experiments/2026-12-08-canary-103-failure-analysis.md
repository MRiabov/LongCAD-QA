<!-- dont-say: allow-file -- historical analysis record. -->
# Canary-103 failure analysis, 2026-12-08

Date: 2026-12-08 · Status: completed, read-only analysis. This record analyses
the 59-task remainder that completed the 103-task highest-step sample and joins
it to the step-10 canary. It does not change the dataset, the release, or the
canary run. The run is
[`2026-12-08-deepseek-canary-103.md`](2026-12-08-deepseek-canary-103.md); the
step-10 failure record is
[`2026-12-08-step10-canary-failure-modes.md`](2026-12-08-step10-canary-failure-modes.md).

## Purpose

The step-10 record classified 68 wrong trials from the 54-task canary. The
103-task sample adds 59 tasks that the step-10 canary did not measure. This
record repeats that analysis for the new trials: the per-task failure
inventory, the root cause of every wrong trial, the harness-by-harness failure
modes, and the combined 103-task view.

The main result is not a rate. It is that **16 of the 34 wrong remainder trials
are not model failures**: two distance tasks have a wrong gold (14 trials) and
one count task counts a seam edge against the glossary (2 trials). The model
failures that remain are 18 trials, and they split differently from the step-10
slice.

The paper drops the three `distance` tasks: two of the three have the wrong
gold and the third is trivial, so their 21 trials contribute nothing to the
argument. The paper's failure table is therefore the 56-task remainder and the
100-task combined sample. The distance defect stays in this record because it
is a release defect, not because the paper uses it.

## Data

- Remainder: `runs/manual_verification/canary-topsteps-2026-12-08/`, 59 tasks,
  `no_tools` 3 / `cadquery` 2 / `numpy` 2 trials, 413 attempts, 379 correct.
- Combined 103: 44 tasks reused from the step-10 canary plus the 59 remainder,
  721 attempts, 622 correct.
- Paper sample: the 56 non-distance remainder tasks (392 attempts, 372 correct)
  and the 100-task combined sample (700 attempts, 615 correct).
- Sample and selection:
  [`2026-12-08-canary-topsteps.md`](2026-12-08-canary-topsteps.md).
- Model and decoding: `deepseek-ai/DeepSeek-V4.1-Flash-1017` on DeepInfra,
  temperature 1.0, seed 7, reasoning effort low, same 3/2/2 distribution as the
  step-10 run.
- The joined per-task view used here is
  `/home/maksym/.cache/tmp/opencode/canary-analysis/tasks-remainder.json`; the
  combined view is `tasks-full103.json`. Both are built from the grade files
  under `<mode>/eval/grades/` and the definitions under the source runs'
  `03b-construct-task-definitions/parts/`.

## Method

Each wrong trial is assigned one root cause from the transcript, the typed clue
chain, the constructor's `answer_evidence`, and the executed geometry:

- **wrong entity** — the trial picked or fabricated the wrong face, edge,
  region, operation, or candidate set. Failing to identify the target and then
  guessing belongs here.
- **failed math** — the right entity/region, wrong numeric value: arithmetic,
  a missed fillet, a wrong hole count, a fabricated overlap.
- **wrong CAD logic** — the right entity, but a CadQuery or topology reading is
  wrong: workplane local axes, union's added material taken as the whole
  operand, `extrude(both=True)`, a seam edge treated as a task edge.
- **task defect** — a defensible reading of the prompt, or a defect in the clue
  chain or gold, produces the submitted answer. A task defect is not a model
  failure and is reported separately.

The step-10 record's construction findings were counted as model failures in
its primary table and removed only in a sensitivity section. This record is
stricter: a trial whose gold is wrong or whose answer contract is missing is a
**defect**, not a model failure, and is excluded from the model-failure table.
Both views are given so the paper can choose.

## Rates

Remainder and combined:

| Harness | Remainder | Combined 103 |
|---|---:|---:|
| `no_tools` | 161/177 (91.0%) | 262/309 (84.8%) |
| `numpy` | 107/118 (90.7%) | 173/206 (84.0%) |
| `cadquery` | 111/118 (94.1%) | 187/206 (90.8%) |
| **all** | **379/413 (91.8%)** | **622/721 (86.3%)** |

The remainder is easier than the step-10 slice, as the sample record predicted:
`extent`, `identity`, `length`, and `membership` are saturated, and only
`distance`, `area`, `volume`, and a handful of `count` tasks fail. The combined
rate is still carried down by the step-10 `count`, `position`, and `rank`
failures.

The paper drops `distance` (3 tasks, 21 trials), so its rates are the 56-task
remainder and the 100-task combined sample:

| Harness | Paper remainder (56) | Paper combined (100) |
|---|---:|---:|
| `no_tools` | 158/168 (94.0%) | 259/300 (86.3%) |
| `numpy` | 105/112 (93.8%) | 171/200 (85.5%) |
| `cadquery` | 109/112 (97.3%) | 185/200 (92.5%) |
| **all** | **372/392 (94.9%)** | **615/700 (87.9%)** |

### By answer meaning

Paper remainder (distance dropped). The task counts differ from the step-10
slice because the highest-step rule drew a different mix.

| Meaning | Tasks | `no_tools` | `numpy` | `cadquery` | All |
|---|---:|---:|---:|---:|---:|
| angle | 3 | 8/9 | 6/6 | 6/6 | 20/21 (95.2%) |
| area | 2 | 3/6 | 2/4 | 4/4 | 9/14 (64.3%) |
| count | 4 | 10/12 | 6/8 | 8/8 | 24/28 (85.7%) |
| extent | 10 | 30/30 | 20/20 | 20/20 | 70/70 (100%) |
| identity | 10 | 30/30 | 20/20 | 20/20 | 70/70 (100%) |
| length | 10 | 30/30 | 20/20 | 19/20 | 69/70 (98.6%) |
| membership | 10 | 30/30 | 20/20 | 20/20 | 70/70 (100%) |
| position | 1 | 3/3 | 2/2 | 2/2 | 7/7 (100%) |
| volume | 6 | 14/18 | 9/12 | 10/12 | 33/42 (78.6%) |
| **all** | **56** | **158/168** | **105/112** | **109/112** | **372/392 (94.9%)** |

`area` is one systematic task (`b6980acf`) plus a clean one. The dropped
distance row was 7/21 (33.3%), entirely the two defective tasks; the third
distance task (`c2d5562a`, "the face whose area centroid Z is less than
-69.5") was 7/7. Dropping distance removes the lowest cell from the paper
sample, but it does not remove a model failure: the two failing distance tasks
were gold defects.

### By clue type and clue operation

Paper remainder (distance dropped).

| Slice | Value | Tasks | All |
|---|---|---:|---:|
| clue type | aggregation | 2 | 14/14 (100%) |
| clue type | comparison | 22 | 139/154 (90.3%) |
| clue type | property | 29 | 192/203 (94.6%) |
| clue type | provenance | 1 | 6/7 (85.7%) |
| clue type | relation | 15 | 99/105 (94.3%) |
| clue operation | adjacent_to | 5 | 30/35 (85.7%) |
| clue operation | angle | 14 | 90/98 (91.8%) |
| clue operation | area | 17 | 109/119 (91.6%) |
| clue operation | categorical | 8 | 54/56 (96.4%) |
| clue operation | centroid | 31 | 197/217 (90.8%) |
| clue operation | has_edge | 9 | 62/63 (98.4%) |
| clue operation | length | 9 | 62/63 (98.4%) |
| clue operation | provenance | 1 | 6/7 (85.7%) |
| clue operation | volume | 7 | 40/49 (81.6%) |

`aggregation` is saturated here, unlike the step-10 slice (45.8% `no_tools`):
the remainder's two aggregation tasks are easy, so the step-10 "aggregation is
the worst clue type" reading does not generalise. Without the distance tasks,
`volume` is the weakest operation at 40/49 (81.6%); `adjacent_to` follows at
30/35 (85.7%), and `comparison` is the weakest clue type at 139/154 (90.3%).

## Failure inventory

Ten of the 56 paper-sample tasks have at least one incorrect trial. Signal
labels: `isolated` = 1 failure of 7, `weak` = 2, `systematic` = 3 or more. The
full 59-task inventory adds the two defective distance tasks at 0/7; they are
in the defect section, not here.

| Task | Meaning | Gold | Pass | `no_tools` | `numpy` | `cadquery` | Signal |
|---|---|---:|---:|---:|---:|---:|---|
| `b5410873` | volume | 33682.879020479 | 2/7 | 1/3 | 0/2 | 1/2 | systematic |
| `b6980acf` | area | 14420 | 2/7 | 0/3 | 0/2 | 2/2 | systematic |
| `b1b4932a` | count | 3 | 5/7 | 2/3 | 1/2 | 2/2 | weak |
| `fe1181c8` | count | 3 | 5/7 | 2/3 | 1/2 | 2/2 | weak |
| `17d2bd1d` | angle | 90 | 6/7 | 2/3 | 2/2 | 2/2 | isolated |
| `595563cd` | volume | 5228496 | 6/7 | 2/3 | 2/2 | 2/2 | isolated |
| `67f22ad3` | volume | 9035.28 | 6/7 | 3/3 | 1/2 | 2/2 | isolated |
| `95e24b6c` | length | 88.339652085 | 6/7 | 3/3 | 2/2 | 1/2 | isolated |
| `f8e20f65` | volume | 39.26990817 | 6/7 | 3/3 | 2/2 | 1/2 | isolated |
| `fd3e38fc` | volume | 116196 | 6/7 | 2/3 | 2/2 | 2/2 | isolated |

The other 46 tasks are 7/7. Failure distribution in the paper sample: 46 tasks
with 0 failures, 6 with 1, 2 with 2, 2 with 3 or more (the two 2/7). The
1-failure rows are probably noise; the actionable set is the two systematic
tasks, `b5410873` and `b6980acf`.

## Model failures (18 trials, 8 / 5 / 5)

These 18 are the paper's failure set. The distance tasks add no model failure,
and the 2 `fe1181c8` seam trials are excluded as a defect.

### Wrong entity (8)

- `17d2bd1d` `no_tools` t0, answered 0 vs 90: picked a top face whose normal is
  `+z` (angle 0); the target is a slanted triangular-prism face whose angle to
  `+z` is 90.
- `595563cd` `no_tools` t2, 7238.23 vs 5228496: chose the `YZ` cylinder cut
  (`pi*16^2*9` = 7238.23) instead of the `cutBlind` pocket
  (`182*152*189` = 5,228,496). It had computed the pocket and discarded it; it
  also placed the cylinder on `-x` when it is at `x=+95.5`, so clue 2 excludes
  it.
- `b5410873` `cadquery` t1, 3246.9 vs 33682.879: computed the third union's
  added region instead of the first bar's added material.
- `f8e20f65` `cadquery` t1, 61920 vs 39.26990817: chose the inner-box creation
  (`45*172*8`) as the target added material; the gold is a cylinder union's
  added half-segment (`pi/2*25`).
- `b6980acf` `no_tools` t0/t1/t2 and `numpy` t1, 63 / 61.2621 / 63 / 63 vs
  14420: took a slot wall (`7*9` = 63, and a 61.2621 variant with an invented
  1.74 trim) instead of the `-Y` outer face. The small faces fail clue 7 or
  clue 9, and the resolver finds exactly one face satisfying all nine clues.

### Failed math (5)

- `b5410873` `no_tools` t0/t1, 33800 vs 33682.879: the right bar, but the
  pre-fillet extrusion; `fillet(1)` removes 117.121.
- `b5410873` `numpy` t0/t1, 30180 vs 33682.879: the right bar minus a
  `bar ∩ torus` volume of 3503 that does not exist; the bar (x -30..35) is
  disjoint from the revolve (x 36..100), so the added material is the full bar.
- `b6980acf` `numpy` t0, 14240 vs 14420: the right `-Y` face, but subtracted
  eight `5x9` holes (`14600 - 8*45`); only four holes pierce it
  (`14600 - 4*45`).

### Wrong CAD logic (5)

- `67f22ad3` `numpy` t0, 582 vs 9035.28: right region (the last union's added
  trapezoid), but read the `YZ` workplane's local axis as a 6 mm prism; the
  real prism spans z -47..-97, and the volume difference is 9035.28.
- `fd3e38fc` `no_tools` t1, 213600 vs 116196: used the whole `200*12*89`
  extrusion as the union's added material; the net added material is
  `213600 - 97404` overlap = 116196. The prompt's own example defines added
  material as the set difference.
- `b1b4932a` `no_tools` t2 and `numpy` t0, 2 vs 3: counted the pin's full
  cylindrical face as two circular edges and missed the line it shares with the
  bore. The line has two adjacent faces, so it is a real B-rep edge; gold 3 is
  the two circles plus that tangency line.
- `95e24b6c` `cadquery` t1, 137.4418 vs 88.339652085: used a seam edge
  (length 157.08 at centroid z 13.66) as the clue-3 reference. Clue 3 is
  existential against edges with length > 86.66, whose maximum centroid z is
  6.8328 (the 137.44 edges themselves); `6.8328 < 6.8328` is false, so 137.44
  fails against every member. The six equivalent 88.34 arcs are the answer.

The two judgment calls are `67f22ad3` (a workplane-axis misread; counted as CAD
logic, not math) and `b5410873` numpy (a fabricated overlap; counted as math,
not CAD logic). Moving both to the other bucket gives 8/6/4 or 8/3/7; the
headline is unchanged.

## Task defects (16 trials; 14 outside the paper sample)

### Distance: wrong gold (14 trials, dropped from the paper)

`add3a654` (7) and `f79d3151` (7) are `distance` tasks. The gold is the minimum
of the stored `runtime_pair_distances` rows over the described reference set,
but the rows for curved or B-spline faces are computed with
`BRepExtrema_ExtFF`, which reports the surface-interior extremum and misses a
shared boundary. The true distance for a touching pair is 0, and the docs say
so: `docs/dataset/requirements/graph-content.md` §4, Distance — "0 when they
touch or intersect. Not the distance between centroids."

| Task | Reference member | Stored | True | In the described set |
|---|---|---:|---:|---|
| `add3a654` | arc cylinder, area 15347.95, shares an edge with the target | 40.892857143 | **0** | yes (area > 9098) |
| `add3a654` | plane z=+32, area 19800 | 12.534410448 (gold) | 12.502210774 | yes |
| `add3a654` | plane z=-32, area 19800 | 53.053282199 | 50.913457551 | yes |
| `add3a654` | plane y=-49.5, area 12800 | 228.161132122 | 98.102129719 | yes |
| `f79d3151` | B-spline, centroid x=85.62, shares an edge with the target | 119.718837428 | **0** | yes (centroid x > 19.5) |
| `f79d3151` | hole cylinder x=68 | 60.161602621 | — | yes |
| `f79d3151` | hole cylinder x=49 | 54.268380090 | — | yes |
| `f79d3151` | hole cylinder x=29 | 51.162418853 (gold) | 47.0 | yes |

The gold is the minimum over the wrong rows; the true minimum is 0, and 13 of
the 14 failing trials submitted 0, which is the correct value. The fourteenth
(`add3a654` `numpy` t0, 30.41) is an unrelated model error inside a defective
task, not evidence for the gold. The clue chain forces the 0: `add3a654` clue 2
is "the target face is adjacent to a face whose area is greater than 9098", so
the reference set necessarily contains a touching face.

The control is `c2d5562a`, whose reference set is a single plane and whose
distance is 200 under both the stored row and the kernel; it is 7/7. The
determiner is not the problem: `add3a654` and `f79d3151` say "a face" because
the set has four members, and `c2d5562a` says "the face" because it has one.
That is the documented rendering.

Root causes in code:

- `generator/python/longcadqa_dataset_generator/s02b_pair_distances.py::_kernel_distance`
  uses `BRepExtrema_ExtFF` for face-face pairs and does not fall back to a
  generic distance; it should use `BRepExtrema_DistShapeShape`, or treat a pair
  that shares a topological edge as 0.
- `generator/internal/stages/03-task-generation/03b-construct-task-definitions/graph.go::pairAnswerValue`
  minimizes the stored rows, so the wrong row becomes the gold.
- `answers.go::pairEvidenceRefs` names the first reference member with a row,
  not the minimising one. For
  `f79d3151` the evidence measurement is the x=68 pair at 60.1616, not the gold
  pair at 51.162; for `add3a654` it is 40.8929, not 12.534. The answer evidence
  therefore does not reproduce the answer, contrary to
  `b-answer-semantics.md` lines 245-246.

This is a **gold-answer defect**, not a document ambiguity. It affects the
release, not only the canary: the merged release has three `distance` tasks and
two of them are wrong. Fixing it changes the gold to 0 and makes both tasks
trivial ("distance to an adjacent face"), so the right repair is probably to
regenerate the distance tasks with a reference face that does not touch the
target, not just to patch the kernel call.

### Seam count: missing contract (2 trials)

`fe1181c8` is a `count` of edges in the target face. The target is the ring's
inner bore, a full cylindrical face whose `face.Edges()` is three: two circles
plus a `LINE` of length 17. That line has **one** adjacent face, so it is a seam
edge by the doc predicate. The gold counts it (3); the two failing trials
answered 2.

The docs conflict:

- `docs/glossary.md` § CAD seam artifact — a seam edge is "never a task target,
  a reference member, part of a narrowing count, or part of an answer".
- `docs/dataset/requirements/views/reference-forms.md` — a seam "is not a task
  edge or vertex".
- `docs/dataset/requirements/prompt-content.md` §1.1 renders the seam rule only
  when "the target category is edge or vertex"; a face target gets no seam
  sentence.
- `docs/dataset/requirements/graph-content.md` §2.3 keeps a stored topology
  count such as a face's `vertex_count` as a **B-rep count**, with the seam
  filter on task candidates, not on the graph.

So it is not decided whether a Count-on-face answer includes the seam. The
model's 2 follows the glossary; the gold 3 follows the raw B-rep count. That is
a missing contract, not a model error. `b1b4932a` is *not* the same case: its
third edge is the pin's tangency line shared with the bore, with two adjacent
faces, so it is a real edge and the two `2` answers are model errors.

Recommendation: decide the contract at `b-answer-semantics.md` Count row and
`reference-forms.md`, render the seam sentence for a face count when the answer
includes it, and then either keep 3 or filter to 2. The 2 `fe1181c8` trials are
excluded from the model table pending that decision.

## Tables for the paper

### Table 2 — paper remainder, model failures only (18)

Distance is dropped; the 2 `fe1181c8` seam trials are excluded. Each row sums
to 100% of that harness's model failures. This is the paper's Table 2.

| Harness | % wrong entity | % failed math | % wrong CAD logic | Model failures |
|---|---:|---:|---:|---:|
| No tools | 55.6% (5) | 22.2% (2) | 22.2% (2) | 9 |
| NumPy | 16.7% (1) | 50.0% (3) | 33.3% (2) | 6 |
| CadQuery | 66.7% (2) | 0.0% (0) | 33.3% (1) | 3 |
| **All** | **44.4% (8)** | **27.8% (5)** | **27.8% (5)** | **18** |

### Table 3 — paper remainder, all wrong submissions (20)

The literal view of the 56-task paper sample. The 2 `fe1181c8` trials are
bucketed as wrong CAD logic (the seam count); they are defects, not model
errors. Distance is not in this table.

| Harness | % wrong entity | % failed math | % wrong CAD logic | Wrong trials |
|---|---:|---:|---:|---:|
| No tools | 50.0% (5) | 20.0% (2) | 30.0% (3) | 10 |
| NumPy | 14.3% (1) | 42.9% (3) | 42.9% (3) | 7 |
| CadQuery | 66.7% (2) | 0.0% (0) | 33.3% (1) | 3 |
| **All** | **40.0% (8)** | **25.0% (5)** | **35.0% (7)** | **20** |

### Table 4 — per-trial error rate

Denominators: `no_tools` 168, `numpy` 112, `cadquery` 112 (392 total). Model
failures only, and literal in parentheses. The only defect left in the paper
sample is the 2 `fe1181c8` seam trials, so the two views differ only in the CAD
column.

| Harness | wrong entity | failed math | wrong CAD logic | Total |
|---|---:|---:|---:|---:|
| No tools | 3.0% (3.0%) | 1.2% (1.2%) | 1.2% (1.8%) | 5.4% (6.0%) |
| NumPy | 0.9% (0.9%) | 2.7% (2.7%) | 1.8% (2.7%) | 5.4% (6.3%) |
| CadQuery | 1.8% (1.8%) | 0.0% (0.0%) | 0.9% (0.9%) | 2.7% (2.7%) |
| **All** | **2.0% (2.0%)** | **1.3% (1.3%)** | **1.3% (1.8%)** | **4.6% (5.1%)** |

### Combined 100 (distance dropped)

Combined rates: 615/700 (87.9%); `no_tools` 259/300 (86.3%), `numpy` 171/200
(85.5%), `cadquery` 185/200 (92.5%).

Literal, all wrong submissions (85):

| Harness | % wrong entity | % failed math | % wrong CAD logic | Wrong trials |
|---|---:|---:|---:|---:|
| No tools | 65.9% (27) | 12.2% (5) | 22.0% (9) | 41 |
| NumPy | 58.6% (17) | 20.7% (6) | 20.7% (6) | 29 |
| CadQuery | 66.7% (10) | 26.7% (4) | 6.7% (1) | 15 |
| **All** | **63.5% (54)** | **17.6% (15)** | **18.8% (16)** | **85** |

Model failures only, also dropping the 2 remainder seam defects (83):

| Harness | % wrong entity | % failed math | % wrong CAD logic | Model failures |
|---|---:|---:|---:|---:|
| No tools | 67.5% (27) | 12.5% (5) | 20.0% (8) | 40 |
| NumPy | 60.7% (17) | 21.4% (6) | 17.9% (5) | 28 |
| CadQuery | 66.7% (10) | 26.7% (4) | 6.7% (1) | 15 |
| **All** | **65.1% (54)** | **18.1% (15)** | **16.9% (14)** | **83** |

The combined literal table is 85 wrong trials (700 - 615). It reuses the
step-10 record's per-trial audit for the 44 shared tasks (65 rows) and adds the
20 non-distance remainder rows. The 3 step-10 rows outside the 100 are
`9b496a7b`'s seam trials; that task is not in the sample.

The 83-trial row still counts the step-10 record's own construction findings
(`e1f536b4`, `0ad5eff3`, `57d7e059`, `e20f6576`, `a6fd1d74`, `f7dc4021`) as
model failures, because that record did not adjudicate them as defects. It is
therefore a lower bound on the defect share, not a clean model-failure table.

## What this changes about the paper's claim

The paper drops distance, so the distance gold bug is not in the paper's
sample. It remains a release defect: 13 of the 14 wrong distance trials
submitted 0, which is correct, and `02b` must be fixed before the release
ships. This record keeps it because the release cannot use those tasks as
shipped.

For the paper sample, the one remaining contestable item is the seam count in
`fe1181c8`. The paper's prose says "we have manually verified each instruction
to be correct"; that is not quite true while the seam contract is undecided,
and the step-10 record also carries construction findings for `e1f536b4`,
`0ad5eff3`, `57d7e059`, `e20f6576`, `a6fd1d74`, and `f7dc4021`. Decide the seam
and fix the step-10 findings, or soften the sentence; the data support "we
manually reviewed each instruction and found no model failure that a verified
instruction could explain", not an unqualified "each instruction is correct".

Use Table 2 (model failures only) for the paper remainder, and the 54/15/14
row for the combined 100. Do not use the literal Table 3 without the seam
footnote.

The genuine failures still support the paper's thesis: with a kernel,
CadQuery's failures are selection and numerical, not operation semantics
(0 CAD-logic failures in the model-only CadQuery cell); without a kernel, the
text arms lose entity selection and geometry construction. But the effect is
smaller than the literal table suggests.

## Sensitivity

- Count `67f22ad3` as failed math instead of CAD logic: 8/6/4.
- Count `b5410873` numpy as CAD logic instead of math: 8/3/7.
- Treat `b1b4932a` as a seam defect too (applying the glossary to its tangency
  line): model-only 8/5/3, and 18 defect trials.
- Full 59-task record only (the paper drops distance): count the 14 distance
  trials as model wrong-entity if one insists the gold is right; model-only
  22/5/5.
- The combined table's step-10 half is not re-adjudicated; the 54/15/14 row
  removes only the 2 remainder seam defects.

## Limitations

- The 56-task paper sample (59 with distance) at 3/2/2 trials is a screen, not a
  failure-rate estimate. The 100-task sample is 44 step-10 tasks plus 56 new
  ones, not a random sample, and trials are not independent of the model's
  prompt-reading habits.
- `isolated`/`weak`/`systematic` is a reading aid, not a significance test.
- The root-cause split is a judgment on 34 trials (20 in the paper sample after
  dropping distance). The two contested calls are named above; the defect split
  is firmer than the bucket split because it rests on a wrong value or a
  missing contract, not on a reading.
- Distance is excluded from the paper by owner decision, not because the
  release is clean. The two distance golds are still wrong and the fix is still
  open.
- The distance finding depends on OCP's `BRepExtrema_DistShapeShape`; it was
  reproduced in CadQuery 2.8.0 / OCP 7.9.3.1. A kernel version change could
  change the stored rows, but not the "0 when they touch" contract.
- The seam finding depends on reading the glossary's "never part of an answer"
  as covering a Count-on-face answer. The docs also keep a stored face count as
  a B-rep count, so the owner must decide the scope.

## Reproduction

The wrong trials, their modes, and their answers:

```sh
cd <repository root>
uv run python - <<'PY'
import json
tasks = json.load(open(
    '/home/maksym/.cache/tmp/opencode/canary-analysis/tasks-remainder.json'))
for task in tasks:
    for mode, cell in task['modes'].items():
        for trial in cell['trials']:
            if trial['status'] != 'correct':
                print(task['short'], mode, trial['trial'],
                      task['gold_text'], trial['submitted'])
PY
```

That prints 34 rows (20 after dropping the 3 distance tasks). The per-trial
classification is the audit tables above;
the joined view is built from
`runs/manual_verification/canary-topsteps-2026-12-08/<mode>/eval/grades/` and
the source runs' `03b` parts. The distance rows and the true kernel values are
in `runs/manual_verification/canary-topsteps-2026-12-08/`'s source run's
`02b-execute-cadquery/parts/<program_sha256>/runtime_pair_distances.parquet`
and `runtime_entities.parquet`; the comparison in the table uses
`BRepExtrema_DistShapeShape` on the same two faces.

## Findings for the pipeline

1. **`02b` distance kernel — disabled meaning.** The owner has withdrawn
   `distance`, so the required action is to stop constructing and shipping it,
   not to patch the kernel. If it is ever re-enabled, `_kernel_distance` must
   return 0 for a pair that shares a topological edge or vertex, or use
   `BRepExtrema_DistShapeShape` for face-face and curved-edge pairs; the
   current `ExtFF` row is wrong for `add3a654` and `f79d3151`.
2. **Pair evidence.** `pairEvidenceRefs` must name the minimising reference
   member, not the first member with a row; otherwise the evidence does not
   reproduce the answer.
3. **Region candidates.** `projectAnswers` / `graph.answerCandidates` returns
   added and removed regions together, while the question names one sign.
   Reference sets are sign-filtered; target candidates are not. The five region
   tasks here keep the same gold, but the before/after counts a solver sees are
   different from the constructor's.
4. **Seam count contract.** Decide whether a Count-on-face answer includes a
   seam edge, then align `glossary.md`, `reference-forms.md`, and the prompt's
   seam sentence. `fe1181c8` is the worked case.

## Owner decisions and handoff

**2026-12-08: `distance` is permanently disabled.** The owner decided the
meaning is withdrawn from the dataset, not only from the paper. No `distance`
task is to be constructed or shipped. The three tasks in the merged release
(`add3a654`, `c2d5562a`, `f79d3151`) are not usable as shipped: two have the
wrong gold and the third is trivial. Re-enabling it needs a construction that
names a reference face which does not touch the target, a correct kernel
distance, and regenerated golds; the current three are not a starting point.

The disable itself is not implemented in this record. It needs the scope
change in the requirements/scope records and a generation guard so a rerun does
not emit `distance`. This record is the evidence and the decision, not the
switch.

**Handoff: merge tomorrow.** `canary-failure-modes` carries four commits and
awaits the owner's squash-merge into local `main`:

- `6099815` — the step-10 failure-mode table by harness;
- `74b4acd` — this remainder analysis;
- `c8f39d7` — the distance-dropped paper sample;
- the commit that records the distance-disable decision and this handoff.

Nothing is pushed. The worktree is `.worktrees/canary-failure-modes`; after the
merge the owner can remove it and the branch (a squash-merged branch is not an
ancestor, so `git branch -D`).
