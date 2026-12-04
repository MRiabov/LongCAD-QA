# Canary12 failure analysis: the 2026-12-04 three-mode run

Date: 2026-12-04 · Status: completed, read-only analysis. This record does not
change the dataset, the release, or the canary run. The region-sign reference
defect and the region-reference wording are fixed after the run; the
unmodeled-fillet question is recorded for a decision.

## Purpose

The 2026-12-04 P1 canary (`canary12`) contains 88 tasks. The first pass ran
three trials per task in `no_tools` mode and reported seven tasks at `0/3`.
The completed run adds two `cadquery` trials for all 88 tasks and two `numpy`
trials for the 12 lowest-scoring `no_tools` tasks. The `no_tools` screen now
reports 15 failures: seven at `0/3` and eight at `1/3`. The 12 lowest-scoring
tasks form the deep-run set; `d7592100`, `e9097c72`, and `f470805f` tied at
`1/3` and fell outside the cut.

This note asks a narrower question than "why did the LLM model fail?" It asks
whether each failure is a **task defect** (the rendered prompt or the recorded
clues do not determine the gold), a **prompt ambiguity**, an **exact CadQuery
semantics error** (the executed program is the gold, and the LLM model's mental
execution diverges from it), or a **reasoning error** in target selection. The
program is the spec: the executed CadQuery result is the gold. The distinction
matters because a task defect is a constructor or prompt fix, while a semantics
error is evidence about LLM model capability.

The starting observation was `10cfc1ee`: the LLM model answers `20,106.19`,
while the gold answer is `14,674.38`. The gold is the result of the executed
program; the LLM model's reading of `union(wp12, wp18)` is not what CadQuery
2.8 executes.

## Hypothesis

Some of the 15 failures are task defects or prompt ambiguities rather than
executed-geometry errors. Where the LLM model's answer diverges from the
executed program, the gold stands; the question is whether the prompt made the
target or the measurement ambiguous. The hypothesis is tested per task in
[Results](#results), not statistically.

## Method

- The canary table is
  `runs/manual_verification/canary-eval-2026-12-04/canary12/sample.parquet`.
  Its prompt-only view is `prompt-only.parquet`; the selection rule, split, and
  run plan are in `README.md` and `selection.json` in the same directory.
- The recorded submissions and transcripts are under
  `runs/manual_verification/canary-eval-2026-12-04/canary12/runs/no_tools/`.
  Each task has three `attempts.jsonl` rows and three transcript directories.
  The second pass also read the `cadquery` and `numpy` attempts and grades in
  the sibling `runs/cadquery/` and `runs/numpy/` directories.
- The task definitions, clue checks, target bindings, and
  `answer_equivalent_set` values are in the `03b` parts of the input release:
  `runs/manual_verification/p1-mixed-main-2026-12-04-v20/runs/run0001/03b-construct-task-definitions/parts/`.
- The CAD graph entity kinds, measurements, and adjacency used below are from
  the matching `02c` parts:
  `runs/manual_verification/p1-mixed-main-2026-12-04-v20/runs/run0001/02c-build-cad-graph/parts/`.
- Each program was executed with the repository's CadQuery 2.8.0 in the same
  Python environment the generator uses. The executed geometry agrees with the
  graph and with the gold answer in every case. The local run was also used to
  measure the fillet removal that the graph does not record (section 5).
- The LLM model is `deepseek-ai/DeepSeek-V4.1-Flash-1017`, reasoning effort
  `low`, temperature `1.0`, seed `7` (`canary12/canary.toml`). The canary is a
  screen, not the final study setting.

This is a diagnosis of the recorded submissions, not a rerun of the evaluation.
The outcome columns are the recorded grades; the submitted answers below are
the recorded responses.

## Run configuration

- Canary: 88 tasks, 12 per answer meaning where supply allows, all rows
  relabelled `test`; the selection rule is in `canary12/README.md`.
- `no_tools`: 88 tasks, three trials, 264 attempts. This is the primary
  reasoning screen.
- `cadquery`: 88 tasks, two trials, 176 attempts. The mode has the CAD kernel.
- `numpy`: the 12 lowest `no_tools` tasks, two trials, 24 attempts. This is the
  expensive arithmetic arm; it deliberately does not run on the whole canary.
- Combined report: 464 outcomes, 384 correct, cost `$2.03`; the report is
  `canary12/report.json`, generated at `2026-12-04T16:55:48Z`.
- LLM model: `deepseek-ai/DeepSeek-V4.1-Flash-1017` on DeepInfra, reasoning
  effort `low`, service tier `flex`, temperature `1.0`, seed `7`.
- Runner concurrency: default (100 in-flight attempts). The canary is a screen,
  not the final study setting.
- Commands:

```bash
(cd generator && go build -o /tmp/opencode/cadqa-generator .)
runs/manual_verification/canary-eval-2026-12-04/canary12/run.sh
runs/manual_verification/canary-eval-2026-12-04/canary12/command.sh
```

- Hardware: the LLM model is API-hosted, so no local GPU was used. The program
  execution and geometry checks in this analysis ran locally on CPU with
  CadQuery 2.8.0.

## Results

The `no_tools` screen has 15 failures. The deep-run set is the 12 tasks with
the lowest `no_tools` rate; `d7592100`, `e9097c72`, and `f470805f` tied at
`1/3` and fell outside the cut. A dash means the mode did not run for that
task; `numpy` was run only on the deep-run set.

| Task | Step | Meaning | Format | no_tools | cadquery | numpy | Class |
|---|---:|---|---|---|---|---|---|
| `10cfc1ee` | 2 | area | number | 0/3 | 2/2 | 0/2 | CadQuery API |
| `4d1bfce0` | 5 | area | number | 0/3 | 2/2 | 0/2 | CadQuery API |
| `d2ef6858` | 2 | area | number | 0/3 | 2/2 | 0/2 | Prompt ambiguity |
| `67565877` | 9 | angle | number | 0/3 | 2/2 | 1/2 | Prompt gap (fixed) |
| `e63f7d34` | 9 | position | coordinate | 0/3 | 0/2 | 0/2 | Region-sign defect |
| `edf6ccf9` | 7 | position | coordinate | 0/3 | 0/2 | 0/2 | Geometry reasoning |
| `1f59dd97` | 1 | extent | bounding_box | 0/3 | 2/2 | 0/2 | Geometry reasoning |
| `13366dc7` | 7 | volume | number | 1/3 | 2/2 | 2/2 | Fillet ambiguity |
| `22ab6cfa` | 8 | count | integer | 1/3 | 2/2 | 2/2 | Reasoning |
| `6909b015` | 6 | length | number | 1/3 | 1/2 | 1/2 | Reasoning |
| `75a6322a` | 9 | volume | number | 1/3 | 0/2 | 2/2 | Region-sign defect |
| `a2b8ae1e` | 1 | count | integer | 1/3 | 2/2 | 0/2 | Reasoning |
| `d7592100` | 8 | position | coordinate | 1/3 | 0/2 | — | Reasoning |
| `e9097c72` | 8 | position | coordinate | 1/3 | 2/2 | — | Reasoning |
| `f470805f` | 7 | angle | number | 1/3 | 0/2 | — | Prompt gap (fixed) |

The mode split is informative. `cadquery` passes five of the seven original
deep-run tasks; only `e63f7d34` and `edf6ccf9` fail both non-`no_tools` arms.
Among the five new deep-run tasks, `13366dc7`, `22ab6cfa`, and `a2b8ae1e` pass
`cadquery` 2/2; `6909b015` is 1/2; `75a6322a` is 0/2. `numpy` passes
`13366dc7`, `22ab6cfa`, and `75a6322a`, is 1/2 on `67565877` and `6909b015`,
and fails the rest. The `75a6322a` split (`cadquery` 0/2, `numpy` 2/2) is a
clue defect, not a capability mix: the arithmetic arm computes the target's
volume, while the `cadquery` arm still follows the broken clue.

## Failure classes

### 1. The program is the spec: a CadQuery API trap

Affected: `10cfc1ee`, `4d1bfce0`. The same program also produces `1c4bb69d` in
the canary. The gold is correct: the executed program is the task.

The program builds three coaxial annular rings:

- ring 1: radius 87–100
- ring 2: radius 73–87
- ring 3: radius 60–73

The last line is:

```python
wp19 = wp6.union(wp12, wp18)
```

In CadQuery 2.8 the signature is:

```python
Workplane.union(toUnion=None, clean=True, glue=False, tol=None)
```

There is no second solid parameter. `wp18` is bound to `clean`, so ring 3 is
silently discarded. The executed final solid is the annulus 73–100, not 60–100.

The arithmetic is exact:

- `10cfc1ee`: the LLM model answers `20,106.19 = π(100² − 60²)`, the intended
  top annulus. The gold is `14,674.379 = π(100² − 73²)`. The difference is
  exactly the top face of the dropped ring, `π(73² − 60²)`.
- `4d1bfce0`: the LLM model answers `47,877.87 = 2π·60·127`, the intended inner
  cylinder. The gold is `58,251.411 = 2π·73·127`, the actual inner cylinder.

The LLM model's transcripts reason carefully about whether a union merges the
rings; they never question that the second positional argument might be
`clean`. The code says "union these two solids"; CadQuery 2.8 says "union only
the first and use the second as a flag". The LLM model's answer is the geometry
a three-way union would build, not the geometry this program executes.

This is the clearest example of the program-as-spec rule. A no-tools solver has
to know the exact CadQuery 2.8 API; a `cadquery` tool arm would execute the same
program as the gold and reach the same solid. No program change is implied.

### 2. A target set with one answer is phrased as one target

Affected: `d2ef6858`.

The final solid has exactly two conical faces, one from each `cskHole`
operation. Both have area `1051.773086954`. The task definition records
`answer_equivalent_size: 2` and two subjects in `answer_equivalent_set`, both
with the same answer.

The prompt says "The target face has a conical surface", and the question says
"What surface area does the target face have?" The LLM model returned
`2 × 1051.773086954 = 2103.55`, i.e. it treated the target as the set of
conical faces and summed them.

The scalar-target rule allows a non-unique subject when the answers are equal
([`task-structure.md` §2.2](../dataset/requirements/task-structure.md#22-task-clue)).
The wording does not tell the reader whether "the target face" means one
representative face or the whole matching set. A single-face answer and a
set-sum are both defensible readings; only one is graded correct. The fix is
the answer-equivalent target convention in the dataset prompt's conventions
block. It renders when the answer-equivalent set holds more than one entry and
says the target is one of the matching candidates and the answer is not a total
over all of them
([`prompt-content.md` §1.1](../dataset/requirements/prompt-content.md#11-conventions-block)).
The eval harness sends the release prompt unchanged, so it receives the same
sentence; the dataset browser's gold-record view carries the same copy.

### 3. The angle question omits the normal

Affected: `67565877`.

The gold target `f6b3b796` is a small planar face:

- outward normal `+z`
- area `26`
- centroid `(87, 0, -11.5)`

The gold answer is `0`: the angle between the outward normal and `+z`. The
rendered question is:

> What is the angle between the target face and the +z axis?

The measurement is the face-axis angle defined as the angle between the
**outward normal** and the axis. The question template omits `outward normal`.
For the gold horizontal face, the literal angle between the plane and the
`+z` axis is `90`; the normal-axis angle is `0`. The recorded answers were
`90`, `90`, and no submission: the plane-to-axis reading.

The LLM model also chose a cylindrical fillet face and treated its point normal
as the face normal. That candidate is invalid under the dataset's rule because a
cylindrical face has no single outward normal, but the prompt never states that
face angles are defined on planar faces. The LLM model's own transcript debates
the plane-versus-normal reading and settles on `90` after choosing the fillet.

So this task combines a reasoning error (wrong target) with a prompt gap (the
question does not state the measurement it uses, and the target set does not
state that the angle requires a planar face).

The prompt gap is fixed after the canary: commit `0b1a6e1` (`prompt: state the
face-angle convention for face angles`) moves the template set to
`cadqa_prompt_v39` and makes `05` refuse a face-angle prompt whose conventions
block omits the rule. The canary predates it, so `67565877` should be re-run
with the new prompt rather than scored against the old one.

### 4. The region-sign reference bug

Affected: `e63f7d34`, `75a6322a`. These are constructor defects, not LLM model
failures. The generator is fixed after the run: `79257a3` filters a region
reference by its declared sign, and `9f1721b` renders a region reference as one
operation's material.

A filtered reference is resolved by
`generator/internal/stages/03-task-generation/03b-construct-task-definitions/references.go::referenceSetFor`.
That function filters a reference on face surface kind, frame position, axis,
and one measurement predicate. It never filters on `RegionSign`. A reference
declared as `region_sign: removed` therefore returns every region of the
category, added and removed together. The graph has a
`graph.go::regionCandidates` helper for the sign, but `referenceSetFor` does not
call it.

The contract reads a reference existentially when it has several members
([`task-structure.md` §2.2](../dataset/requirements/task-structure.md#22-task-clue)),
so one wrong-sign member makes a clue true. Two deep-run tasks depend on that:

**`e63f7d34`.** The target is the `+y` cut. The four removed regions are:

| Operation | Centroid | Volume |
|---|---|---:|
| `+x` cut | `(72.75, 0, 0)` | 54,285 |
| `-x` cut | `(-72.75, 0, 0)` | 54,285 |
| `+y` cut | `(0, 98.017, 0)` | 57,997.5 |
| `-y` cut | `(0, -98.017, 0)` | 57,997.5 |

The recorded answers were `(-72.75, 0, 0)` once and `(0, 0, 0)` twice, against
the gold `(0, 98.01742532, 0)`: the `-x` cut centroid and the box centre, not
the `+y` cut.

Clue 4 says the target volume is less than the volume of the material a CadQuery
operation removes whose centroid Y is below 49.01. With removed-only
references, that reference set is the `+x` and `-x` cuts at 54,285, and
`57,997.5 < 54,285` is false. With the bug, the added box (4,917,000 at
centroid Y 0) makes it true. The gold does not satisfy its own rendered clue.
The earlier version of this note called this a reference-resolution error; that
classification is withdrawn.

**`75a6322a`.** The target is the `cutThruAll` removed material: four 26×20
through-holes, `4 × 16,640 = 66,560`, centroid `(0, 7, 0)`. Clue 3 says the
target centroid Y is greater than the centroid Y of the material a CadQuery
operation removes. The removed-only reference is the target itself, so `7 > 7`
is false. With the bug, the added ribs at centroid Y 0.79, 1.9, and -5.57 make
it true. The LLM model found this: trials 0 and 2 argued that the whole cut
fails clue 3 and answered 16,640, one hole. That answer is not evidence of an
LLM model error; the clue is wrong. The one correct trial answered 66,560.

The fix is to filter a filtered reference by its declared region sign, which
`79257a3` does. The v20 artifact is not rewritten, so a rerun must reject both
tasks at construction or regenerate them; neither should be counted as an LLM
model failure. `d7592100`, `e9097c72`, and `edf6ccf9` use region references but
remain valid with removed-only or added-only sets, so their failures stay in the
reasoning class.

### 5. Unmodeled removed material from a fillet

Affected: `13366dc7`.

The target is the `cutBlind` slot: volume 8,736, centroid `(0, 4, 16.5)`. The
last operation is `wp28 = wp27.fillet(1)` on the bottom edges. That fillet
removes material too: measured with CadQuery 2.8.0, 127.948417 at centroid
`(0, 4, -30.776)`. The graph has only one removed region for this program, the
`cutBlind` slot; the fillet removal is not a region node.

The conventions block defines removed material as the material the earlier
state contained that the result does not. A fillet is a CadQuery operation and
it removes material. The rendered clue chain admits it:

- clue 1: centroid Y 4 is greater than a vertex Y above -38.3, true;
- clue 2: volume 127.948 is greater than an added material volume below
  535,000; the added regions are 924, 894.857, and 113.097, and the existential
  reading is true;
- clue 3: 127.948 is less than the added material volume above 535,000
  (1,069,200), true.

A careful reader can therefore answer 127.948 and satisfy every clue; the gold
8,736 is not unique. The LLM model answered 8,736 in trial 0 and 128.520688 in
trials 1 and 2. The latter is its analytical estimate of the same bottom
fillet, not a random number. The `cadquery` and `numpy` arms answer 8,736 2/2
because they compute the target region directly.

This is a prompt/constructor ambiguity, not an LLM model error. Fix options, in
order of preference:

1. Define "removed material" in the conventions block as the material a
   boolean cut removes, excluding fillet and chamfer removals. This is the
   narrowest contract if those operations are not region targets.
2. Record fillet-removal material as a region in `02c`, so the constructor can
   reject the task or choose it explicitly.
3. Add a clue that excludes the small fillet removal, for example a target
   volume greater than 5,000.

The choice belongs in `prompt-content.md` and `task-structure.md` before code.

### 6. Reasoning errors in the new deep-run tasks

Affected: `22ab6cfa`, `6909b015`, `a2b8ae1e`.

`22ab6cfa` asks for the edge count of a target face. The target is face
`226745a3` at `y = -16`, `z = 67.94`, area 12,824.6, with **4** edges and 4
vertices. The graph's faces have 3, 4, 6, 9, 14, or 19 edges; no face has 5.
The LLM model answered 5 twice and 4 once. It selected a cut end cap with a
hypothetical fifth edge; that face is not in the graph. Both tool arms answer
4 2/2. This is entity selection and counting, not a prompt ambiguity.

`6909b015` asks for the length of the target edge. The target is the closed
circular edge of radius 57 at `z = 68`, length `2π·57 = 358.141562509`. The LLM
model answered 35 twice and 358.14 once. A 35 edge exists, but every 35 edge
has a centroid at `x` or `y` of ±100 and fails clue 2 or clue 4. The LLM model's
transcript guessed that clue 4 favors a 35 edge near `y = -34.35`; no 35 edge
has that centroid. The `cadquery` arm answered 135 in one trial, which is the
cylinder seam or generatrix, despite the prompt's seam rule; the other trial
answered 358.14. This is a reasoning error, with the seam rule as a distractor.

`a2b8ae1e` asks for the face count of the final solid. The kernel says 20; the
LLM model answered 23 twice and 20 once. The `cadquery` arm answers 20 2/2;
`numpy` answers 23 and 26. This is a step-1 topology count with no clue chain
and no ambiguity. The overcount is an LLM model error, and the compute arm fixes
it.

### 7. Reasoning errors that are not prompt ambiguities

Affected: `edf6ccf9`, `1f59dd97`.

`edf6ccf9` is a CadQuery workplane-orientation error. The gold target is the
bottom triangular tab:

- centroid `(0, 15.666666667, -94)`
- volume `21,120`

The LLM model selected the rear rectangular tab and computed
`(0, 73.5556, -94)`. The true rear tab is `(0, -41.556, -94)`. The LLM model
assumed local `+y` on the CadQuery workplane for `<Z` maps to global `+y`; it
maps to global `-y`. Its `73.5556` is `16 + 57.5556`; the true value is
`16 − 57.5556`. The same sign error made the rear tab appear to satisfy clue 1,
so the LLM model picked the wrong target as well.

This is a CadQuery-semantics error. The prompt's frame sentence does not define
the local axes of a CadQuery workplane on a face, but deriving them from the
program is part of the task. A compute tool would catch it.

`1f59dd97` is a premature-stop error. The submitted bounding box matches the
state after the four unions exactly:

- `z max = 142.809282246`
- `y min = -73.615786741`

The final operations are:

```python
wp27 = wp26.faces(">Z")
wp28 = wp27.workplane()
wp29 = wp28.pushPoints([[-34, -33], [-34, 33], [34, -33], [34, 33]])
wp30 = wp29.circle(15)
wp31 = wp30.cutThruAll()
wp32 = wp31.edges("|Z")
wp33 = wp32.fillet(1)
```

The selected `>Z` face is on a long tab, so `cutThruAll` removes the tab ends
and the final bbox becomes:

- `z max = 84.671514831`
- `y min = -44.546903033`

The LLM model considered whether the holes could change the extents and
dismissed the possibility ("holes likely not at max extents"). That is a
reasoning error; the program is explicit that the final `result` includes these
operations.

### 8. Tasks outside the deep-run set

These three finished at `1/3` and were not run in `numpy`. They are recorded
for completeness; they do not change the deep-run classification.

`f470805f` is the same face-angle prompt gap as `67565877`. The gold is 0: the
target face is planar with an outward normal along `+z`, so the normal-axis
angle is 0. The LLM model answered 90 in two `cadquery` trials and 90, 45, and
0 in the `no_tools` trials. The 90 is the plane-axis angle, not the normal-axis
angle. Commit `0b1a6e1` adds the convention and the `05` refusal after the
canary; re-run this task with `cadqa_prompt_v39`.

`d7592100` asks for the center of mass of a removed region. The gold is the
`+x` cut at `(72.75, 0, 0)`, volume 54,285. The LLM model answered the box
centre `(0, 0, 0)` twice and the gold once; the `cadquery` arm answered the box
centre 0/2. The clue chain is valid with removed-only references; the LLM model
selected a point that is not a removed region. This is target selection, not a
prompt ambiguity.

`e9097c72` asks for the center of mass of an added region. The gold is
`(0, 15.666666667, -94)`, volume 21,120. The LLM model answered
`(0, 16.0026, -94)` twice and the gold once; `cadquery` answered the gold 2/2.
The target is the same added triangular tab as `edf6ccf9`; the no-tools error
is an arithmetic/centroid error of 0.336, not a target-selection error.

## Interpretation

Fifteen failures are too few to estimate a population failure rate, and this
canary is a low-effort screen. The useful result is the composition:

- **Two are exact CadQuery API semantics errors.** `10cfc1ee` and `4d1bfce0`
  share a program where the LLM model reads a two-argument `union` as a
  three-way union. The gold is the executed geometry; the LLM model's answers
  are the geometry a different API reading would build.
- **Three are constructor defects.** `e63f7d34` and `75a6322a` are the
  region-sign reference bug; `13366dc7` is the unmodeled fillet removal. All
  three should be fixed in the generator, not counted as LLM model failures.
- **Three are prompt gaps or ambiguities.** `d2ef6858` asks for "the target
  face" when two faces have the same answer; `67565877` and `f470805f` ask for
  a face-axis angle without naming the normal. The face-angle gap is fixed in
  `0b1a6e1`, the answer-equivalent target convention in `89a7e42`, and the
  region-reference wording in `9f1721b`.
- **Seven are LLM model reasoning errors.** `edf6ccf9`, `1f59dd97`,
  `22ab6cfa`, `6909b015`, `a2b8ae1e`, `d7592100`, and `e9097c72` cover
  workplane orientation, premature stopping, face selection, edge selection,
  topology count, region selection, and centroid arithmetic.

The `10cfc1ee` case is still the sharpest program-as-spec example: the gold is
the executed result, and the LLM model's answer is the result of a different
reading of the CadQuery API. That is a valid test of exact API semantics, not a
dataset correction.

The region-sign bug is the most important correction to the first pass.
`e63f7d34` is not an LLM model failure, and the same bug invalidates a new
deep-run task, `75a6322a`. The fillet case is the most important new dataset
question: the graph does not represent every removed material the prompt's
definition admits, so a clue chain can admit an answer the constructor never
considered.

## Recommendations

1. **Filter a region reference by its declared sign. Done after the run.**
   `79257a3` resolves a filtered reference through
   `graph.go::regionCandidates`, and an unsigned region reference or a sign on
   a non-region reference is now a construction defect. The v20 artifact is not
   rewritten, so a rerun rejects `e63f7d34` and `75a6322a` at construction
   instead of scoring them as LLM model failures.
2. **Decide what counts as removed material.** `13366dc7` shows that a fillet
   removal satisfies the rendered clue chain even though the graph records only
   the `cutBlind` region. Either define removed material as boolean-cut
   material in the conventions block, record fillet removals as regions, or add
   a clue that excludes the small fillet. Record the choice in
   `prompt-content.md` and `task-structure.md` before code.
3. **Keep the program as the spec; do not normalize the multi-argument union.**
   The executed program is correct, and rewriting `union(a, b)` as sequential
   unions would change the gold. If the goal is geometry reasoning rather than
   CadQuery API knowledge, add a convention note or use a tool arm; that is a
   task-design choice, not a program correction.
4. **Re-run the face-angle tasks with the current prompt.** Commit `0b1a6e1`
   states the outward-normal convention and makes `05` refuse a face-angle
   prompt without it; the convention enters at `cadqa_prompt_v39`, and later
   prompt changes have moved the set on. `67565877` and `f470805f` predate the
   fix; their old `0/3` and `1/3` results are not evidence about the fixed
   prompt.
5. **Make multi-candidate targets explicit.** When several faces share an
   answer, say that the target is one face and that every face satisfying the
   clues has the same area. The answer-equivalent target convention does this
   for every target category in the dataset prompt, and the eval harness sends
   that prompt unchanged.
6. **Use a compute arm for topology and edge tasks.** `22ab6cfa`, `6909b015`,
   and `a2b8ae1e` are mental geometry errors that a `cadquery` tool catches. The
   `edf6ccf9` and `1f59dd97` errors are the same class. If the no-tools arm
   remains the primary setting, add a worked example for a CadQuery workplane
   orientation and final boolean operations.
7. **Keep a small regression set.** One task per class is enough: a
   multi-argument union API-semantics task, a two-cone target, a face-axis angle
   with a non-planar distractor, a region-sign reference, a fillet-removal
   clue, a face-count task, a closed-edge length task, a five-edge face
   distractor, a CadQuery workplane orientation for `<Z`, and a bbox task whose
   last operation changes the extents.

## Limitations

- The screen has 15 failures out of 88: seven at `0/3` and eight at `1/3`. The
  deep-run set is 12; `d7592100`, `e9097c72`, and `f470805f` have no `numpy`
  evidence. This is not a failure-rate estimate.
- One LLM model, low reasoning effort, temperature 1.0. `no_tools` has three
  trials; the tool arms have two. The canary README calls this a lower bound
  and a screen, not the final study.
- The region-sign correction is a read-only re-evaluation of the recorded v20
  clues. The fixed generator has not produced a replacement release in this
  checkout, so the corrected clue truth for `e63f7d34` and `75a6322a` is
  computed from the graph measurements, not from a rerun.
- The `13366dc7` fillet-removal volume 127.948417 was measured locally with
  CadQuery 2.8.0. The LLM model's 128.520688 is an analytical estimate, so the
  match is close, not exact.
- `no_tools` mode forces mental simulation. The union, CadQuery workplane,
  topology, and final-cut failures may not reproduce in a `cadquery` arm; the
  prompt ambiguity in `d2ef6858` and the face-angle gap remain until the
  post-canary fixes are re-run.
- The `union(wp12, wp18)` program is one of 55 distinct programs in the canary.
  This API-semantics case is specific, not evidence that every program has the
  same problem.
- The grades are now populated. The outcome columns come from
  `runs/*/grades/trial-*.parquet`; the combined report is `report.json`.

## Artifacts

- Canary table:
  `runs/manual_verification/canary-eval-2026-12-04/canary12/sample.parquet`
- Prompt-only view:
  `runs/manual_verification/canary-eval-2026-12-04/canary12/prompt-only.parquet`
- Selection and run plan:
  `runs/manual_verification/canary-eval-2026-12-04/canary12/README.md`,
  `selection.json`, `canary.toml`
- Combined report and failure set:
  `runs/manual_verification/canary-eval-2026-12-04/canary12/report.json`,
  `task-ids-failures.txt`
- `no_tools` submissions, grades, and transcripts:
  `runs/manual_verification/canary-eval-2026-12-04/canary12/runs/no_tools/`
- `cadquery` and `numpy` submissions and grades:
  `runs/manual_verification/canary-eval-2026-12-04/canary12/runs/cadquery/`,
  `runs/manual_verification/canary-eval-2026-12-04/canary12/runs/numpy/`
- Task-definition artifacts:
  `runs/manual_verification/p1-mixed-main-2026-12-04-v20/runs/run0001/03b-construct-task-definitions/parts/`
- CAD graph artifacts:
  `runs/manual_verification/p1-mixed-main-2026-12-04-v20/runs/run0001/02c-build-cad-graph/parts/`
