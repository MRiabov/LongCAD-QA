<!-- dont-say: allow-file -- historical analysis record. -->
# Step-10 canary failure analysis, 2026-12-08

Date: 2026-12-08 · Status: completed, read-only analysis. This record does not
change the dataset, the release, or the canary run. It is the deep review that
the run record [`2026-12-08-step10-canary.md`](2026-12-08-step10-canary.md)
asked for; that record holds the run configuration, commands, and outcome
tables.

## Purpose

The 2026-12-08 canary screened 54 step-10 tasks in three modes. The run record
reported 26 tasks with at least one incorrect trial and listed candidate failure
classes from submitted answers alone. This review tests those candidates against
the task definitions, the typed clue chains, the gold evidence, the executed
geometry, and the full transcripts.

The question is narrower than "why did the model fail?" It asks, for each
failure, whether the failure is:

- a **model reasoning or selection error** — the task's own clue chain and gold
  determine one answer, and the model took another path;
- a **tool or measurement error** — the CadQuery arm measured the wrong object,
  used the wrong set, or misread a correct tool result;
- a **prompt ambiguity or task-construction defect** — a defensible reading of
  the prompt produces the model's answer, or the clue chain is not robustly
  uniquely satisfiable;
- an **answer-format or output error** — right target, wrong serialization;
- an **arm-specific weakness** — a pattern that appears only in one mode.

The distinction matters because a task defect is a constructor or prompt fix,
while a model error is evidence about model capability. A failure that several
models share is not automatically a defect.

## Dataset and sample

The canary sample is the 54-task step-10 set described in the run record. Every
task has 10 reasoning steps. The sample takes up to ten tasks per answer
meaning; `volume` has only four step-10 tasks and is included in full.

| Answer meaning | Tasks | `no_tools` | `cadquery` | `numpy` |
|---|---:|---:|---:|---:|
| angle | 10 | 27/30 | 20/20 | 18/20 |
| area | 10 | 24/30 | 20/20 | 16/20 |
| count | 10 | 18/30 | 20/20 | 14/20 |
| position | 10 | 24/30 | 16/20 | 13/20 |
| rank | 10 | 24/30 | 12/20 | 16/20 |
| volume | 4 | 12/12 | 8/8 | 8/8 |
| **total** | **54** | **129/162** | **96/108** | **85/108** |

The sample, prompt-only view, task list, selection rule, and source release are
in `runs/manual_verification/canary-step10-2026-12-08/`. The release is
`cadqarel:f56ac33d0e31256b006ab0504a76c09f32f0f58359389d5bc82e95052fa498d6`
from
`runs/manual_verification/p1-tail-focused-2026-12-07/step10/runs/run0001/`.

This is a screen, not a failure-rate estimate. The 54 tasks are not a random
sample of the release, and the trials are not independent of the model's
prompt-reading habits.

## Method

The analysis used four kinds of evidence that the run record did not:

1. **The task definitions.** The `03b` parts of the source run hold the typed
   clue chain for every task. For each clue, `result.before_count`,
   `result.after_count`, and `result.bound_entities` are the constructor's
   actual candidate sets. `target_binding` names the gold target,
   `answer_parameter` gives the rank measurement and direction, and
   `answer_evidence.answer_equivalent_set` lists every candidate that shares
   the answer. The `validity_record` gives the constructor's margin checks.
   These internals are not in the prompt; they are the constructor's oracle,
   used here only to audit the model's answer.
2. **The runtime geometry.** The `02b` parts hold per-operation states, regions,
   effects, final-state entities, and topology. For region tasks this separates
   an operation's added or removed material from the final solid and from the
   union of every operation.
3. **The transcripts.** Each trial is a JSONL event stream with the model's
   internal reasoning, visible text, tool calls, and tool results. The failure
   classes below quote the specific step where a model chose the wrong set or
   measurement.
4. **Executed geometry.** Where a region or face measurement was in doubt, the
   task program was executed with CadQuery 2.8.0/OCP 7.9.3.1 and the candidate
   regions or faces were measured directly.

An audit of all 54 definitions found every `validity_record` check passing.
Every prompt with answer-equivalent count greater than one carries the
"more than one candidate" note: 43 tasks are eq=1, 7 are eq=2, and one each is
3, 4, 24, and 37. A scan of the 54 prompts found the material-words paragraph,
the face-angle sentence, and the rank phrase wherever the task requires them.
The failures below are therefore not missing-convention failures; they are
target-selection, boundary, or model errors. Passing `validity_record` is not
the same as being robust: the strict-comparison and aggregation findings are
exactly where the checks are silent.

The review was split across seven read-only analyses: rank answers, position
and region targets, count answers, area and angle answers, the CadQuery tool
loop, the NumPy arm, and task validity. The synthesis below keeps only findings
that were checked against the typed clue chain or the executed geometry.

## Failure inventory

The three-way harness split of the wrong trials (wrong entity, failed math,
wrong CAD logic) is in
[`2026-12-08-step10-canary-failure-modes.md`](2026-12-08-step10-canary-failure-modes.md).

Twenty-six tasks have at least one incorrect trial. The table gives the mode
rates and the last clue's candidate-set transition; `Eq` is the size of the
answer-equivalent set. The set transition is `before -> after` for the final
clue, so a rank task's `2 -> 1` means the ranked set had two faces.

| Task | Meaning | Gold | Pass | `no_tools` | `cadquery` | `numpy` | Last clue | Eq | Signal |
|---|---|---:|---:|---:|---:|---:|---:|---:|---|
| `8539ee5f` | angle | 0 | 6/7 (85.7%) | 3/3 | 2/2 | 1/2 | 15 -> 1 | 1 | isolated |
| `a95174c7` | angle | 94 | 3/7 (42.9%) | 0/3 | 2/2 | 1/2 | 7 -> 2 | 2 | systematic |
| `1f78aab9` | area | 3810.23 | 3/7 (42.9%) | 0/3 | 2/2 | 1/2 | 2 -> 1 | 1 | systematic |
| `360e4911` | area | 39000 | 6/7 (85.7%) | 3/3 | 2/2 | 1/2 | 3 -> 2 | 2 | isolated |
| `b65b362c` | area | 61.4454 | 3/7 (42.9%) | 1/3 | 2/2 | 0/2 | 5 -> 1 | 1 | systematic |
| `ff20a67d` | area | 13407 | 6/7 (85.7%) | 2/3 | 2/2 | 2/2 | 3 -> 1 | 1 | isolated |
| `386e1240` | count | 6 | 3/7 (42.9%) | 1/3 | 2/2 | 0/2 | 4 -> 1 | 1 | systematic |
| `422ea998` | count | 20 | 5/7 (71.4%) | 1/3 | 2/2 | 2/2 | 10 -> 1 | 1 | weak |
| `42403d09` | count | 4 | 4/7 (57.1%) | 1/3 | 2/2 | 1/2 | 6 -> 1 | 1 | systematic |
| `76c9647c` | count | 3 | 6/7 (85.7%) | 3/3 | 2/2 | 1/2 | 14 -> 1 | 1 | isolated |
| `9b496a7b` | count | 3 | 4/7 (57.1%) | 1/3 | 2/2 | 1/2 | 9 -> 1 | 1 | systematic |
| `a6fd1d74` | count | 7 | 4/7 (57.1%) | 1/3 | 2/2 | 1/2 | 7 -> 1 | 1 | systematic |
| `c6237b60` | count | 4 | 5/7 (71.4%) | 1/3 | 2/2 | 2/2 | 50 -> 37 | 37 | weak |
| `195c7741` | position | (-0.4798, 0, 0.5) | 6/7 (85.7%) | 3/3 | 2/2 | 1/2 | 2 -> 1 | 1 | isolated |
| `70263aa4` | position | (0, -5.5, 0) | 6/7 (85.7%) | 3/3 | 1/2 | 2/2 | 4 -> 2 | 2 | isolated |
| `ba9aed2a` | position | (5, 0, 0) | 6/7 (85.7%) | 3/3 | 2/2 | 1/2 | 2 -> 1 | 1 | isolated |
| `ca24ccbe` | position | (0, 7.84, -0.04995) | 6/7 (85.7%) | 3/3 | 2/2 | 1/2 | 2 -> 1 | 1 | isolated |
| `e1f536b4` | position | (-0.7151, 0, 13.59) | 0/7 (0.0%) | 0/3 | 0/2 | 0/2 | 2 -> 1 | 1 | systematic |
| `f7dc4021` | position | (42, 0.3011, 0) | 1/7 (14.3%) | 0/3 | 1/2 | 0/2 | 2 -> 1 | 1 | systematic |
| `0ad5eff3` | rank | 1 | 4/7 (57.1%) | 2/3 | 1/2 | 1/2 | 2 -> 1 | 1 | systematic |
| `57d7e059` | rank | 1 | 1/7 (14.3%) | 0/3 | 1/2 | 0/2 | 2 -> 1 | 1 | systematic |
| `6f01add1` | rank | 4 | 5/7 (71.4%) | 2/3 | 1/2 | 2/2 | 4 -> 1 | 1 | weak |
| `76b7c011` | rank | 2 | 4/7 (57.1%) | 3/3 | 0/2 | 1/2 | 2 -> 1 | 1 | systematic |
| `bf352139` | rank | 2 | 6/7 (85.7%) | 3/3 | 1/2 | 2/2 | 2 -> 1 | 1 | isolated |
| `d9637bdf` | rank | 2 | 6/7 (85.7%) | 2/3 | 2/2 | 2/2 | 2 -> 1 | 1 | isolated |
| `e20f6576` | rank | 2 | 5/7 (71.4%) | 3/3 | 0/2 | 2/2 | 2 -> 1 | 1 | weak |

**Signal.** A single failed trial is probably noise; a repeated failure is not.
Across all 54 tasks:

| Failed trials | Tasks | Share of 54 | Reading |
|---:|---:|---:|---|
| 0 | 28 | 51.9% | pass |
| 1 | 10 | 18.5% | isolated; probably fine |
| 2 | 4 | 7.4% | weak |
| 3 | 5 | 9.3% | systematic |
| 4 | 4 | 7.4% | systematic |
| 5 | 0 | 0% | — |
| 6 | 2 | 3.7% | nearly all-arm |
| 7 | 1 | 1.9% | all-arm |

Twelve tasks (22.2%) have three or more failed trials; those are the
actionable ones. Ten tasks (18.5%) have exactly one, and those are probably
fine. The per-task `Pass` column in the inventory is `correct/7`; the `Signal`
column uses `isolated` for one failure, `weak` for two, and `systematic` for
three or more.

Gold values are rounded for display; the exact values are in the release.
The run record's 14 tasks below the 0.50 threshold are a subset of this table;
this review covers all 26 tasks with any failure so that a single-trial miss is
not lost. The full per-trial answers sit in the grades; the failure sections
below quote the answers that matter.

## Failure classes

### 1. Rank: the whole final state is ranked instead of the penultimate set

Rank slice: 7 of 10 rank tasks (70%; 13.0% of all 54) have a failure. Three are
systematic (`0ad5eff3` 4/7, `57d7e059` 1/7, `76b7c011` 4/7), two are weak
(`6f01add1` 5/7, `e20f6576` 5/7), and two are isolated (`bf352139` 6/7,
`d9637bdf` 6/7). The next three sections split them by cause.

Affected: `6f01add1`, `76b7c011`, `bf352139`, the `cadquery` trial on
`0ad5eff3`, and the `no_tools`/`numpy` trials on `57d7e059`; one `no_tools`
trial on `d9637bdf` is the same reading. `0ad5eff3` also has a separate
construction defect, covered in the next section.

The rank answer is the target's 1-based position in the **penultimate answer
candidate set**, the set before the last target-identifying clue. These tasks
have a penultimate set of two faces, except `6f01add1`, whose set has four; the
legal answers are therefore 1–2 or 1–4. The wrong answers are not near that
range: they are the target's position in the whole final solid, or — in
`57d7e059` — in a much larger set of cut and operation features that the model
built from the program.

| Task | Pass | Penultimate set | Gold | Wrong answers | What the transcript says |
|---|---:|---:|---:|---|---|
| `0ad5eff3` | 4/7 (57.1%) | 2 | 1 | `cadquery` 5 | "It likely means faces of the final solid. Order by area descending … Answer 5." |
| `6f01add1` | 5/7 (71.4%) | 4 | 4 | `cadquery` 42 | Ranked the target among all 43 final faces, then submitted 42. |
| `76b7c011` | 4/7 (57.1%) | 2 | 2 | `cadquery` 5, 5 | "Target face is index 3 … Rank from largest to smallest: … Rank of face 3 = 5." It ranked all six faces. |
| `bf352139` | 6/7 (85.7%) | 2 | 2 | `cadquery` 15 | Ranked the target among the 18 final faces. |
| `57d7e059` | 1/7 (14.3%) | 2 | 1 | `no_tools` 30, 30, 33; `numpy` 36, 7 | The final solid has 6 faces; the transcript instead ranks a cut/hole feature in a large feature set. |
| `d9637bdf` | 6/7 (85.7%) | 2 | 2 | `no_tools` 8 | Ranked among the 14 final faces. |

This is a **model reading error**, not a clue or gold defect. The question
already says "the faces that remain before the last clue"; the constructor's
`before_count` is 2 (or 4 for `6f01add1`) and the last clue reduces it to the
target. The models drop the qualifier and rank the final solid. On these whole-
set tasks, the CadQuery arm is the worst on rank because its tool loop makes
the whole face list salient: it enumerates six or forty-three faces, sorts them
by area, and never forms the penultimate set. Across the seven rank tasks with
a failure, the wrong-attempt counts are `no_tools` 6/21 (29%), `cadquery` 8/14
(57%), and `numpy` 4/14 (29%). Those denominators are the failure tasks only,
not all ten rank tasks, so they are a diagnostic of this slice rather than a
population rate.

This is not only a model error. The prompt names the set but never states the
rule that gives "remain" its referent: each clue removes the candidates that
fail it. A careful reader can infer the rule from the clues, but the text does
not say it, and "the faces that remain before the last clue" is grammatically
compatible with "the faces of the final solid". This is a prompt ambiguity, not
a gold or construction defect. A convention sentence in the pre-program block —
for rank answers only — should say: "Each clue removes the candidates that fail
it. The last clue identifies the target; rank it among the candidates that
survive the clues before it, not among the whole final state." That is a
prompt-content change; it needs a prompt-version bump and a regression test.

### 2. Rank: a self-satisfying last clue (`0ad5eff3`)

Task pass rate: 4/7 (57.1%) — systematic. This is the only rank task with a
construction defect.

`0ad5eff3` is a separate construction defect. The program is a 168×200×3 box:
the second `rect(29, 29)` replaces the pending wire, and the positive
`cutBlind(1)` extrudes away from the material, so the cut is a no-op. The final
solid has six faces and the target is the bottom face (area 33 600). Clue 5 is
"the angle between the target face and a face whose area centroid Y coordinate
is greater than -50 is less than 45 degrees." After clues 1–4 the survivors are
the bottom face and the front face; the front face is perpendicular to the
bottom (90°), and the only face that satisfies the `< 45°` clue is the target
itself, at 0°. The 2 -> 1 reduction is therefore not a real narrowing; it is
"the target is the target".

The arms split on this:

- `cadquery` trial 1 identifies the bottom face and ranks the whole six-face
  list, answering 5 (and in ascending order, not descending).
- `no_tools` trial 1 and `numpy` trial 1 answer 2: they assume the reference
  face must be another face, so the front face wins. That is a defensible
  reading of "a face"; the task's gold depends on self-reference.
- The other trials answer 1.

This is a construction defect: the last clue has no non-self satisfier, so it
adds no information and the answer depends on whether the reference set
includes the target. The constructor's `clue_narrows` check sees a 2 -> 1
reduction and passes, but the reduction is degenerate. The fix is to reject a
clue whose only satisfier for the bound target is the target itself, or to
exclude the target from the reference set for angle relations and re-threshold
the clue. Owner: `task-structure.md` §2.2 (reference-set semantics) and the
`clue_narrows` validity rule in `03b`.

### 3. Rank: the candidate set is wrong at an earlier clue

Task pass rates: `57d7e059` 1/7 (14.3%) — systematic; `e20f6576` 5/7
(71.4%) — weak.

Affected: `57d7e059` (`cadquery` trial 1), `e20f6576` (`cadquery` both trials).

These are **not** whole-set rank errors. The transcript shows the model
forming a penultimate set and then ranking inside it. The set is wrong by one
candidate because an earlier strict comparison is decided at an exact equality.

`e20f6576` clue 1 is "the area centroid Z coordinate of the target face is
less than the length centroid Z coordinate of an edge." The final solid's top
face has centroid Z = 11.0, and the maximum edge centroid Z is also 11.0, so
the strict comparison is false and the constructor eliminates the top face
(6 -> 5). CadQuery's edge measurement is `11.000000000000...`; the model's
`any(face_z < edge_z)` is true, the top face survives, and the final
penultimate set becomes `{1, 2, 5}` instead of `{1, 2}` in the model's face
numbering. The model then correctly ranks the target inside its wrong
three-face set and answers 3 instead of 2. The model understood the rank rule;
the clue membership was flipped by floating-point noise.

`57d7e059` clue 1 compares the target face's centroid X to an edge's centroid
X. One candidate face and one reference edge both have X = 77.0. The graph
treats `77.0 < 77.0` as false and eliminates that face; CadQuery measures the
edge at `77.00000000000011`, so the model's `77.0 < 77.00000000000011` is true
and the face survives. The penultimate set becomes `{0, 1, 5}` instead of
`{0, 5}`; the model ranks the target 3 instead of 1. The model's own transcript
notices the equality and says face 1 should be excluded, but it submits the
buggy code's result anyway.

These two tasks expose a **clear-case margin gap** in task construction, not a
model capability limit. The constructor's `predicate_margin` check reports a
positive relative margin for clue 1 (0.212 for `57d7e059`, 0.182 for
`e20f6576`), yet the margin did not catch the equality between the target and
the reference operand. The
operand gap is zero in the graph and ~1e-13 to ~1e-15 in the executed kernel.
A strict comparison whose two operands are equal, or within tolerance, should
be rejected, or the margin check must also compare the target value with the
reference operand that decides the comparison. This is a `03b`
construction/validity fix to record, not a gold change.

The code path is concrete: `comparisonPredicateMargin` and
`anglePredicateMargin` in the `03b` `facts.go` skip every pair where the
comparator is false, so the zero-margin tie is never measured. The doc rule
they implement is broader (`a-construction.md`, Clear-case margin / Comparison
row: "the two measured values must differ by at least the clear-case margin").
The fix is to accumulate the margin on both
sides of the comparison and return the minimum.

### 4. Region target: the added-material universe is under-defined

Task pass rate: 0/7 (0%) — all-arm. This is 1 of 10 position tasks (10%;
1.9% of all 54).

Affected: `e1f536b4`.

The target is the added material of one CadQuery operation. The constructor's
candidate set is six regions, **four added and two removed**:
`op:000001:added` (580 492 at (0,0,0)), `op:000007:removed` (8 712 at
(-19.11, 0, 76.65)), `op:000012:removed` (8 712 at (19.11, 0, -76.65)),
`op:000017:added` (225.7476 at (-0.715133, 0, 13.59097)), `op:000022:added`
(230.3618 at (-0.325594, 0.560185, 13.81214)), and `op:000027:added` (225.9051
at (-0.332017, -0.571237, 13.76069)). The gold is `op:000017:added`, centroid
`(-0.715133467, 0, 13.59096816)` and volume `225.747597`.

The clue chain is satisfiable inside that set:

| Clue | What it eliminates | Count |
|---|---|---|
| 1. centroid Z < face centroid Z (faces below 43.96; threshold 19.11183) | `op:000007` removed (76.65) | 6 -> 5 |
| 2. volume < an added region with X > -0.1628 (only `op:000001`) | `op:000001` added (580 492) | 5 -> 4 |
| 3. centroid Y > an added region with X < -0.1628 (min Y = -0.57124) | `op:000027` (equality with itself) | 4 -> 3 |
| 4. centroid X < face centroid X (faces with area < 70.67; max X = 10.5) | `op:000012` removed (19.11) | 3 -> 2 |
| 5. centroid Y < 0.2801 | `op:000022` added (+0.56019) | 2 -> 1 |

The models did not select the gold:

- `no_tools` and `numpy` answer `(0, 0, 16.42)`. This is not the centroid of
  any single region in the `02b` table. The `no_tools` transcript derives it
  from a symmetry argument: it assumes the two `cutBlind(-9)` pockets remove
  full-width 158×22×9 slabs, making the base symmetric and every plate addition
  y-symmetric; it then concludes clue 3 is unsatisfiable and guesses the common
  union centroid. The actual pockets are 44×22×9 blocks at opposite ends
  (`state:op:000007/000012` lose 8 712 each), so the plate additions are
  asymmetric: their centroids have y = 0, +0.56019, and -0.57124.
- `cadquery` trial 0 reads "target" as the **last** operation's added material
  and answers `(-0.332016941, -0.571236631, 13.760693953)` (`op:000027`). It
  never checks clue 3, which that region fails by equality.
- `cadquery` trial 1 computes the gold region, **verifies that it satisfies all
  five clues**, then rejects it because it thinks other objects also satisfy
  them, and submits the **union of all three** plate additions
  `(-0.456659334, 0, 13.72189162)`.

The last bullet is the important one: the model found the right region and
then concluded the task was ambiguous. It was right about the text. The
prompt's material-words paragraph defines added material as a per-operation set
difference, but it does not say:

- a volume-neutral transform has no region. The `rotate` at `wp3` has a set
  difference of **55 799.239 mm³ at (0, 0, 0)**, and that set satisfies all
  five clues literally. The graph excludes it (`graph-content.md` §2: a
  transform or `clean` that changes no material has no region), but the prompt
  never says so.
- the operation that creates the first body adds the whole body. The initial
  box `op:000001` is in the candidate set; the prompt does not discuss the
  empty-state case.
- the target is **one** operation's material, not the union of several. The
  three-union total (682.0145 at (-0.456659, 0, 13.721892)) and the
  final-minus-original-box difference (55 133.802 at (-0.004731, 0, 0.140686))
  both satisfy the five clues literally.
- "a CadQuery operation's added material whose …" is a set and the comparison
  is existential. The no_tools model read it as one operation.

So the task is **under-determined from the prompt alone**, although the gold is
correct within the constructor's intended universe. The prior record's
"strongest task-defect candidate" label is **partially confirmed**: this is a
prompt/definition gap, not a wrong gold. The fix is a material-words and
region-reference convention that states the volume-neutral-transform rule, the
first-body rule, the one-operation rule, and the existential set rule. That is
the highest-value prompt fix in the sample.

### 5. Face-target selection and the angle convention

Task pass rate: 1/7 (14.3%) — all-arm with one CadQuery success. This is 1 of
10 position tasks (10%; 1.9% of all 54).

Affected: `f7dc4021`, and the isolated position failures below.

`f7dc4021` asks for the area centroid of a target face selected by a named
reference set R2 and four angle clues. The clue chain narrows the target set
5 -> 4 -> 3 -> 2 -> 1 and the gold is the right face, centroid
`(42, 0.301064449, 0)`. The failing answers are not near it:

- `no_tools` answers `(-124.67, -186, 0)` and `(-52, -80, -0.806)`, points
  outside the final solid's bounding box (they belong to an intermediate
  state), not face centroids.
- `cadquery` trial 1 answers `(-0.244503615, 20, 0)`, the back face centroid.
- `numpy` answers `(42, -19.4, 100)` (a bounding-box corner) and
  `(-0.2445, 20, 0)` (the back face).

The correct `cadquery` trial shows the tool can find the right face. The
failing trials use the acute angle between planes instead of the stated
outward-normal angle (25° instead of 155°), so the immediate error is a model
convention violation, not a gold defect.

Two prompt-clarity items remain:

- "touches the right of the axis-aligned bounding box" is rendered for "lies in
  the extreme plane". Three faces have bbox `xmax = 42`, but only F02 lies in
  the `x = 42` plane; a reader can take R2 as a three-face set. The graph's
  `facePositions` rule already implements "lies in"; the prompt does not say
  it.
- R2's narrowed membership is the target itself, and the target's own face is
  the only witness for clues 4–6 (angle-to-self 0). The docs allow a set to
  contain the target, but the prompt does not say it. Without self-inclusion
  the chain is unsatisfiable, which the failing trial effectively concluded.

The phrase "the face R2 from clue 2" is the documented versioned-reference
form (`reference-forms.md`), not a renderer bug: R2 is narrowed by clues 1 and
2 and the citation names the item that leaves the set. The gold is correct
under the documented semantics; the prompt under-specifies "touches" and
self-inclusion. This is a prompt-clarity issue with model convention errors as
the proximate cause, not a wrong gold.

### 6. Count: wrong face, wrong edge set, or wrong step

Class share: 7 of 10 count tasks (70%; 13.0% of all 54) have a failure. Four
are systematic (`386e1240` 3/7, `42403d09` 4/7, `9b496a7b` 4/7, `a6fd1d74`
4/7), two are weak (`422ea998` 5/7, `c6237b60` 5/7), and one is isolated
(`76c9647c` 6/7). `cadquery` is 14/14 on these tasks (2/2 on all seven); the
failures are `no_tools` and `numpy`. One of the seven is a prompt/contract
defect (`9b496a7b`, seam edge), one has a latent rank-tie defect (`a6fd1d74`),
and the other five are model errors.

Affected: `386e1240`, `422ea998`, `42403d09`, `76c9647c`, `9b496a7b`,
`a6fd1d74`, `c6237b60`.

All seven count tasks pass `cadquery` 2/2 and fail `no_tools` at least once;
`numpy` fails all but `422ea998` and `c6237b60`. The answer is the number of
edges of the target face, so the failure is almost always target-face
selection, not arithmetic: of the 18 wrong trials, 11 picked the wrong face
and 7 miscounted a plausible face; no trial answered an earlier set size. The
NumPy arm is the clearest case: it has no
kernel, so it cannot derive OCC edge counts. In `386e1240` it identified the
correct tube wall but guessed 4 edges (gold 6); in `a6fd1d74` it guessed 2 and
then 7. `cadquery` is 14/14 because it queries `BRep`.

| Task | Pass | Gold | Wrong answers | Reading |
|---|---:|---:|---|---|
| `386e1240` | 3/7 (42.9%) | 6 | `no_tools` 3, 4; `numpy` 4, 3 | Right face, guessed edge count (4 vs 6), or wrong face. |
| `422ea998` | 5/7 (71.4%) | 20 | `no_tools` 48, 40 | Counts many more edges than the target; likely a larger face or the solid. |
| `42403d09` | 4/7 (57.1%) | 4 | `no_tools` 3, 3; `numpy` 13 | Wrong face (3 edges) or a 13-edge body. |
| `76c9647c` | 6/7 (85.7%) | 3 | `numpy` 4 | Wrong face; `no_tools` 3/3. |
| `9b496a7b` | 4/7 (57.1%) | 3 | `no_tools` 2, 2; `numpy` 2 | Correct cylinder, seam-excluded count (2) vs the seam-included gold (3). |
| `a6fd1d74` | 4/7 (57.1%) | 7 | `no_tools` 3, 3; `numpy` 2 | Wrong face; `numpy` guessed 2 then 7. |
| `c6237b60` | 5/7 (71.4%) | 4 | `no_tools` 3, 5 | Final set has 37 faces, all with four edges; the model picked a face with 3 or 5. |

`c6237b60` is the largest candidate set in the sample: the clues leave 37
faces, and the answer-equivalent set has 37 entries, all with four edges. The
prompt carries the "more than one candidate can satisfy the clues" convention,
so the task is not defective; it is a hard selection task that the kernel arm
solves and the text-only arm does not. The `numpy` arm also solves it, which
shows the count is not inherently beyond arithmetic once the right face is
selected.

#### Seam edges and the count gold

Three count targets include a seam edge in the stored face edge count:
`386e1240` (6 = 5 boundary + seam), `9b496a7b` (3 = 2 circles + seam), and
`a6fd1d74` (7 = 6 + seam). The seam convention says a seam is not an edge of
the solid (`prompt-content.md` §1.2), and `task-structure.md` §2.1 /
`graph-content.md` §2.3 exclude seam edges from edge candidates. The prompt
renders the seam rule only for edge/vertex targets, so it does not say whether
a face's seam counts.

`9b496a7b` is the case where this decides the grade: all three failures
identify the correct cylinder and answer 2, the seam-excluded count; the gold
is 3, the seam-included count. That is a prompt/contract defect, not a model
error. The other two tasks do not have a failure that hinges on the seam, but
their golds carry the same conflict.

The fix is to make Count-on-face seam-free and add the seam sentence for that
answer, or to state explicitly that a seam counts. The current docs lean toward
excluding the seam, which would change the golds to 5, 2, and 6. The owner must
choose; whichever is chosen, `05` should refuse a Count-on-face row whose
target has a seam unless the prompt carries the chosen rule.

#### The rank tie in `a6fd1d74`

`a6fd1d74`'s last aggregation picks the fifth smallest centroid Y among seven
faces. Three of those faces sit at y≈0 with gaps of ~1e-7 (relative ~5e-9),
far below the 1% clear-case margin. The observed failures are model errors —
incomplete candidate sets — but the task is tie-degenerate and should have been
rejected by the aggregation margin check. The `validity_record` reports "clue 6
aggregation centroid_y is exact", which shows the check is not applied to
aggregation clues.

### 7. Area and angle: candidate identification, not measurement

Class share: 6 of 20 area+angle tasks (30%; 11.1% of all 54) have a failure.
Three are systematic (`a95174c7` 3/7, `1f78aab9` 3/7, `b65b362c` 3/7) and
three are isolated (`8539ee5f` 6/7, `360e4911` 6/7, `ff20a67d` 6/7).
`cadquery` is 12/12 on these tasks.

Affected: `8539ee5f`, `a95174c7`, `1f78aab9`, `360e4911`, `b65b362c`,
`ff20a67d`.

`cadquery` passes all six 2/2; `no_tools` and `numpy` supply the failures. The
measurement step is never the failure: every wrong answer is either a face that
does not exist in the executed solid, a real face that the clue chain
eliminates, or the right plane with a transformation ignored. When a model
identifies the right face, it measures it exactly.

| Task | Pass | Gold | Wrong answers | What the wrong answer is |
|---|---:|---:|---|---|
| `a95174c7` | 3/7 (42.9%) | 94 | `no_tools` 90, 90, 90; `numpy` 90 | The target plane with the 4° in-plane `transformed(rotate=[0,0,4])` tilt dropped. The answer-equivalent pair is two tilted planes, both 94; 90 is the untilted value. |
| `1f78aab9` | 3/7 (42.9%) | 3810.23 | `no_tools` 1057.87 ×3; `numpy` 1057.87 | No face in any state. The model treated `extrude(200, both=True)` as a total 200 instead of ±200, then invented a notch face. |
| `360e4911` | 6/7 (85.7%) | 39000 | `numpy` 578.14 | No face. The model subtracted a 12 mm² groove from the 39000 end face, but both `cutBlind(1)` calls have `volume_change = 0.0`; no groove exists. |
| `b65b362c` | 3/7 (42.9%) | 61.4454 | `no_tools` 2615.28, 27847.43; `numpy` 145.65, 2615.26 | All exact areas of real faces (cone 2615.28, cylinder 27847.43, B-spline 145.65) that the clue chain eliminates; the adjacency filter was applied to the wrong set. |
| `ff20a67d` | 6/7 (85.7%) | 13407 | `no_tools` 738 | A sub-face strip (123 × 6) of the 762 profile face, not a face area. The model had already selected the correct 13407 face. |
| `8539ee5f` | 6/7 (85.7%) | 0 | `numpy` 20 | No planar face has a 20° angle to +z. The model never reconstructed the solid and forced an answer. |

The common lever is **program semantics that only execution resolves**:
`extrude(both=True)` as ±distance, `transformed(rotate=…)` in a face's local
plane, a positive `cutBlind` that removes nothing, and fillet/loft topology.
The kernel arm wins these tasks because it removes the identification step, not
because it measures better. These are model and arm limitations, not task
defects; the gold is the executed geometry's measurement and the kernel arm
reproduces it exactly.

### 8. Isolated single-trial failures

All six are 6/7 (85.7%), so by the signal rule they are probably fine:

- `195c7741` (6/7): `numpy` answers `(-0.48, 0, 0.5)` instead of
  `(-0.479755579, 0, 0.5)`. The value is right but rounded to 2 dp; the
  coordinate instruction states no precision, while the grader projects to
  4 significant figures and rejects the difference. This is an answer-format
  miss, not a target error.
- `70263aa4` (6/7): `cadquery` trial 1 excludes the initial box-creation from
  the added-material reference set, concludes the 35200 removed region fails
  clue 2, and answers `(5.5, 0, 0)` — the centroid of a different 1848 mm³
  removed region. The same arm's other trial and both other arms are correct;
  this is a reference-universe reading, not a coordinate transposition.
- `ba9aed2a` (6/7): `numpy` answers `(100, 0, 0)` instead of `(5, 0, 0)`.
  It printed a correct per-clue table but then misread its own output and
  ranked five faces instead of the two the earlier clues leave.
- `ca24ccbe` (6/7): `numpy` answers `(-27.621351, 2.5602938, -0.6999684)`.
  The y/z are the `x = -100` end face's centroid and the x is fabricated; the
  other modes are exact.
- `360e4911` and `ff20a67d` (6/7 each) also appear above; their single failing
  trials are the same wrong-entity pattern.

These are not task-defect candidates. A single failed trial in seven is
probably noise in an arm that otherwise solves the task; the actionable tasks
are the 12 with three or more failures.

### 9. CadQuery and NumPy arm behavior

Arm rates on the full canary are `no_tools` 129/162 (79.6%), `cadquery`
96/108 (88.9%), and `numpy` 85/108 (78.7%). The CadQuery arm is the strongest
overall and the worst on rank: 12/20 (60.0%) versus `no_tools` 24/30 (80.0%)
and `numpy` 16/20 (80.0%). The transcripts show why: the tool loop makes the
final face list available, and the model sorts that list instead of forming the
penultimate set. On the region task `e1f536b4`, the same loop lets the model
compute the last operation's added material or the union of all plate
additions, but not the clue-selected operation's material. The tool is not
wrong; the model is using it to answer a different question.

The NumPy arm (85/108, 78.7%) sits just below `no_tools` overall, and its
category split is mixed: it beats `no_tools` on count (70.0% vs 60.0%), loses
on position (65.0% vs 80.0%), and ties on area (80.0%), angle (90.0%), rank
(80.0%), and volume (100%). It is an arithmetic arm, not a geometry arm: it can
evaluate a count or a centroid once
the candidate is known, but it cannot enumerate faces, measure angles, derive
OCC edge counts, or check adjacency reliably. Its count failures are guesses at
edge counts (`386e1240`, `a6fd1d74`, `76c9647c`, `9b496a7b`); its position
failures include answer-assembly slips (`ca24ccbe`, `195c7741`) and a bounding
box corner (`f7dc4021`). It loses seven tasks that `no_tools` solves outright.
`c6237b60` is the counterexample: NumPy solves a 37-candidate count task that
`no_tools` fails, because the arithmetic is easy once the face is selected.

Two harness frictions are visible in the NumPy trials: 14/108 (13.0%) searched
the filesystem for CadQuery despite the mode instruction, and the mode env uses
NumPy 2.5.5, where `np.trapz` is removed; 14/108 trials hit that. Both cost
turns and contribute to the guesses above. If the arm stays, pin `numpy<2` or
alias `np.trapz`, and consider giving it a geometry primitive rather than bare
NumPy; otherwise treat it as an ablation of "no kernel", not as a capability
rung between `no_tools` and `cadquery`.

## Corrections to the run record

The deep review changes four readings in
[`2026-12-08-step10-canary.md`](2026-12-08-step10-canary.md):

- `e1f536b4` is **not a gold or clue defect**, but it is a prompt/definition
  ambiguity. The gold is the unique survivor inside the constructor's candidate
  set; the prompt also admits the volume-neutral `rotate` at (0,0,0), the union
  of all added material, and the final-minus-original-box difference. The prior
  "strongest task-defect candidate" label is partially confirmed as a prompt
  gap, not as a wrong gold.
- The rank failures are **not one systematic wording ambiguity**. Three tasks
  (`6f01add1`, `76b7c011`, `bf352139`), the CadQuery trial on `0ad5eff3`, one
  `no_tools` trial on `d9637bdf`, and the text-only trials on `57d7e059` rank
  the whole final solid or a larger feature set. `0ad5eff3` also has a
  degenerate self-satisfying last clue. The CadQuery trials on `57d7e059` and
  `e20f6576` do form the penultimate set, but flip one member on an
  exact-equality strict comparison. The first pattern is a model reading error;
  the second is a construction robustness gap.
- `f7dc4021` is a prompt-clarity issue plus model convention/selection errors,
  not a wrong gold. The gold face is unique under the documented outward-normal
  and self-inclusion semantics; the prompt does not state "touches" precisely
  or that a reference set may contain the target.
- `cadquery` is worst on rank for two different reasons: it ranks the whole
  solid by area, and on the boundary tasks it trusts a 1e-13 measurement
  difference that the graph does not have.

## Task-defect assessment

| Task | Signal | Verdict | Confidence | Reason |
|---|---|---|---|---|
| `e1f536b4` | 0/7 systematic | Prompt/task ambiguity, not a gold defect | High | Gold is the unique survivor inside the constructor set; the prompt admits the volume-neutral rotate at (0,0,0), the union, and the final-minus-box readings. Add the material-universe convention. |
| `57d7e059` | 1/7 systematic | Construction/validity gap at clue 1 | High | Strict `<` at X = 77.0 is false in the graph and true in CadQuery by 1.1e-13; the model's penultimate set gains one face. Fix the margin check. |
| `e20f6576` | 5/7 weak | Construction/validity gap at clue 1 | High | Same pattern at Z = 11.0; the model's set gains the top face and the rank shifts 2 -> 3. |
| `0ad5eff3` | 4/7 systematic | Construction defect: self-satisfying last clue | High | The last clue is only satisfiable by the target itself; the 2 -> 1 reduction is degenerate. Reject a clue with no non-self satisfier. |
| `c6237b60` | 5/7 weak | Not a defect | High | 37 equivalent candidates, prompt carries the convention, kernel and NumPy both answer 4. |
| `f7dc4021` | 1/7 systematic | Prompt-clarity (touches/self-inclusion), not a gold defect | High | Gold unique under the documented semantics; acute-angle reading and self-exclusion fail. Reword "touches" and state self-inclusion. |
| `9b496a7b` | 4/7 systematic | Prompt/contract defect: seam edge | High | Gold 3 counts the seam; all three failures answer 2, the seam-excluded count. The prompt renders the seam rule only for edge/vertex targets. |
| `a6fd1d74` | 4/7 systematic | Latent rank-tie defect; observed failures are model errors | High | Fifth-smallest centroid_y is decided inside a 1e-7 y≈0 cluster; the aggregation margin check is not applied. |
| `386e1240` | 3/7 systematic | Same seam conflict as `9b496a7b`; not the cause of its failures | Medium | Gold 6 includes the seam; the failures are wrong ordinal or wrong count. |
| Rank whole-set tasks (`6f01add1`, `76b7c011`, `bf352139`, CadQuery on `0ad5eff3`) | mixed (4/7–6/7) | Model reading error | High | The prompt names the penultimate set; the models rank the final solid. A rank convention sentence is a clarity improvement, not a gold fix. |
| Other count/area/angle tasks | mixed (3/7–6/7) | Model reasoning/selection error | High | `cadquery` passes the same tasks 2/2; wrong answers are other entities or other measurements. |
| Isolated single-trial failures | 6/7 each | Per-trial noise | Medium | Other trials of the same task are correct; no shared clue or geometry pattern. |

No blocking gold-answer defect was found, but five construction/robustness
findings remain: two numeric strict-comparison gaps (`57d7e059`,
`e20f6576`), one self-satisfying clue (`0ad5eff3`), one seam-edge contract
conflict (`9b496a7b`, also carried by `386e1240` and `a6fd1d74`), and one
rank-tie gap (`a6fd1d74`). In each case the intended answer is correct under
one reading, but the task is not robustly solvable from the prompt and the
geometry a model can measure. These are construction fixes, not gold changes.

One low-severity metadata note: the region target candidate set is not filtered
by the target binding's `region_sign`. `e1f536b4` starts with four added and
two removed regions, and `70263aa4`'s answer-equivalent set includes an added
region for a removed-material question. The answers are identical, but
`before_count` and `answer_equivalent_size` describe a larger set than the
question. Filter by sign or document why the sign-agnostic set is intentional.

## Recommendations

1. **Fix the clear-case margin for comparisons and aggregations.** The
   `predicate_margin` check must also measure the gap between the target value
   and the reference operand that decides an existential comparison, and it
   must apply the 1% rule to aggregation/rank clues. A strict comparison whose
   operands are equal within tolerance, or a rank ordinal inside a tie cluster,
   should be rejected or re-thresholded. Affected: `57d7e059` (X = 77.0),
   `e20f6576` (Z = 11.0), and `a6fd1d74` (fifth-smallest Y in a 1e-7 cluster).
   Run the check over the whole release; these are the ones the canary exposed.
   This is a dataset change, not a prompt change.
2. **Reject a clue whose only satisfier is the target itself.** `0ad5eff3`'s
   last clue is a self-angle that no other face satisfies; the `clue_narrows`
   check sees a 2 -> 1 reduction and passes. Either exclude the target from the
   reference set for angle relations and re-threshold the clue, or reject the
   clue when no non-self witness exists. Owner: `task-structure.md` §2.2 and
   the `03b` `clue_narrows` validity rule.
3. **Add a rank-set convention sentence.** For rank answers only, state before
   the program that each clue removes the candidates that fail it, that the
   last clue only identifies the target, and that the ranked set is the
   candidates that survive the clues before it. This addresses the whole-set
   rank in `6f01add1`, `76b7c011`, `bf352139`, the CadQuery trial on
   `0ad5eff3`, and the text-only trials on `57d7e059` without changing any
   gold. The owning docs are `docs/dataset/requirements/prompt-content.md`
   (rank answer) and `generator/config/prompts.yaml`; the prompt version bumps.
4. **Add a material-universe convention sentence.** State four rules the
   constructor relies on but the prompt does not state: "a CadQuery operation's
   added material" is one operation's material, not the final solid or the
   union of operations; a volume-neutral transform such as `rotate` adds no
   region; the operation that creates the first body adds the whole body; and
   a condition on "a CadQuery operation's added material" selects the
   operations that satisfy it, with the comparison holding for at least one
   selected operation. This addresses `e1f536b4` and the reference-universe
   half of `70263aa4`. The owning docs are `prompt-content.md` (material
   words) and `reference-forms.md` (region); the transform rule is already in
   `graph-content.md` §2.
5. **Clarify face-reference wording for `f7dc4021`.** "Touches the right of the
   axis-aligned bounding box" should read "lies in the right extreme plane" (a
   face that merely reaches the extreme with an edge does not touch it), and
   the prompt should state that a reference set may contain the target, or the
   constructor should reject an angle clue whose only witness is the target
   itself. The graph already implements "lies in"; the prompt does not.
6. **Make Count-on-face seam-free and render the seam rule.** The golds for
   `386e1240`, `9b496a7b`, and `a6fd1d74` count a seam edge, while the docs
   say a seam is not an edge of the solid and the prompt renders the seam rule
   only for edge/vertex targets. `9b496a7b`'s three failures answer 2, the
   seam-excluded count; the gold is 3. Either exclude seam edges from a face's
   `edge_count` and add the seam sentence for Count-on-face, or state that the
   seam counts. The current docs lean toward excluding it; that would change
   the three golds to 5, 2, and 6. `05` should refuse a Count-on-face row whose
   target has a seam unless the prompt carries the chosen rule.
7. **State answer precision.** `195c7741` fails only because `numpy` rounds a
   correct coordinate to two decimals while the grader projects the gold to
   four significant figures. Add the precision rule to the coordinate
   instruction or relax the coordinate tolerance. Owning docs:
   `eval/prompts/prompts.yaml` and `docs/eval/implementation/runner.md`.
8. **State the CadQuery tool budget.** The NumPy mode prompt states its
   ten-turn budget; the CadQuery mode prompt does not, and the model learns it
   only from the eight-turn nudge. `70263aa4` and `f7dc4021` both used all
   their turns and submitted under pressure. Add the same budget sentence to
   the CadQuery mode text. This is an arm-fairness change, not a task change.
9. **Tag execution-dependent constructs in the evaluation report.** Add a
   per-task tag for `extrude` with `both`, `transformed`/`rotate` on a non-XY
   face, a `cutBlind`/`cutThruAll` whose distance sign makes it a no-op, and
   fillet/seam topology. The area/angle slice is almost entirely
   execution-dependent: `no_tools` is being scored on predicting what CadQuery
   does, not only on resolving the clues. The tag can be derived from the
   `01d`/`02a` AST, so no pipeline stage changes. Owner:
   `docs/eval/implementation/runner.md` and the arm-comparison rule in
   `plans/nov/21/manual-verification-protocol.md`.
10. **Do not change the other count, area, angle, or face-target tasks.** The
    kernel arm reproduces their golds; the failures are model selection errors.
    The answer-equivalent notes are present where needed. The exceptions are
    the seam rule (item 6) and the `f7dc4021` wording (item 5), which are
    prompt/contract fixes, not gold changes.
11. **Treat the NumPy arm as arithmetic, not geometry.** It is useful for
    count/centroid arithmetic after selection, not as a substitute for the CAD
    kernel. Its count failures are mostly OCC topology guesses, and its
    position failures include answer-assembly slips. The arm comparison should
    not read them as task defects. If the arm stays, pin `numpy<2` or alias
    `np.trapz`, and consider giving it a geometry primitive rather than bare
    NumPy.

## Artifacts and reproduction

The run record
[`2026-12-08-step10-canary.md`](2026-12-08-step10-canary.md) holds the exact
commands, model configuration, concurrency, cost, and hashes. The analysis used:

- `runs/manual_verification/canary-step10-2026-12-08/report.json` — combined
  report.
- `runs/manual_verification/canary-step10-2026-12-08/{no_tools,cadquery,numpy}/eval/`
  — attempts, grades, responses, and transcripts.
- `runs/manual_verification/canary-step10-2026-12-08/sample.parquet`,
  `prompt-only.parquet`, `selection.json`, and `task-ids.txt`.
- `runs/manual_verification/p1-tail-focused-2026-12-07/step10/runs/run0001/03b-construct-task-definitions/parts/`
  — typed task definitions and clue chains.
- `runs/manual_verification/p1-tail-focused-2026-12-07/step10/runs/run0001/02b-execute-cadquery/parts/`
  — runtime states, regions, effects, entities, and topology.
- The archived first start under
  `runs/manual_verification/canary-step10-2026-12-08/partial-402-run1/` is
  excluded: it is the HTTP 402 balance stop, not a second sample.

The geometry checks used the repository's CadQuery 2.8.0 environment. The
analysis scripts were read-only and are not part of the repository; the
canonical reproduction commands remain those in the run record.

## Limitations

- The screen has 54 tasks and 7 trials per task; it is not a failure-rate
  estimate. The failure classes are diagnostic, not prevalence estimates.
- The `isolated` / `weak` / `systematic` labels are a reading aid, not a
  significance test. A 6/7 task is probably noise; a 0/7 or 1/7 task is not.
- The transcripts are the model's visible reasoning; a model can omit the step
  that actually decided its answer. The verdicts rely on the typed clue chain
  and the executed geometry, not on the transcript alone.
- The seam finding in `9b496a7b` (and the same conflict in `386e1240` and
  `a6fd1d74`) depends on reading "a seam is not an edge of the solid" as
  applying to a face's edge count. The prompt renders the seam rule only for
  edge/vertex targets, so the owner should confirm the intended scope before
  changing the golds.
- The `a6fd1d74` tie finding applies the docs' 1% clear-case rule to an
  aggregation clue. The constructor's `validity_record` reports the
  aggregation as exact, so the rule is not currently implemented for that
  clue type; the finding is a contract reading, not a code check that failed.
- The strict-comparison findings in `57d7e059` and `e20f6576` depend on the
  exact CadQuery/OCP build. They were reproduced with CadQuery 2.8.0/OCP
  7.9.3.1, the version the canary used.
- The region reading in `e1f536b4` was checked against the `02b` region table
  and an executed program; the final-state face and edge readings were checked
  against `02b` fingerprints. A full `02c` graph review was not needed for the
  verdicts.
