# Unimplemented fixes

**Status:** ephemeral ledger, 2026-11-30. A fix listed here is already written
into the docs — a contract was patched or a decision was recorded — but the code
does not implement it. The entry is smaller than a plan work item and is not a
contract, an open question, or a missing contract. The owning document is
authoritative; if its contract changes, the entry changes or is deleted.

## What belongs here

- a doc sentence that states a behaviour the code contradicts;
- a decided wording, guard, or field the code does not produce;
- a doc-only fix that needs no new milestone, dataset revision, or decision.

## What does not

- an absent or contradictory contract:
  [`missing-contracts.md`](missing-contracts.md);
- a decision the owner has not made: [`open-questions.md`](open-questions.md);
- work that needs a milestone, a schema change, or a new pipeline stage: the
  implementation plan.

## Lifecycle

One entry per gap, numbered `UF-N`. An entry names the owning doc, the doc
sentence, the code location, the observed behaviour, the verification that
would close it, and its status. Statuses:

- `open` — the doc is decided and the code is missing;
- `blocked` — an open question or missing contract decides whether the doc
  stands;
- `withdrawn` — the doc changed instead of the code.

Delete an entry when the verification passes; do not keep closed entries as
history. A fix that needs a milestone belongs in the plan, with at most a
one-line pointer here.

## Open

### UF-19 — The request carries the static operation order, not the row-ranked one

**Owner docs:**
[`d-fill-scheduler.md#request-shape`](pipeline/03-task-generation/03b-construct-task-definitions/d-fill-scheduler.md#request-shape),
which defines `preferred_operations` as the operation hint ranked by the
operation rows, and
[`operation-balance-final.md` §4](../../../plans/dec/02/operation-balance-final.md#4-step-3--the-row-ranked-preference),
which says "The request carries the ranked list".
**Status:** open.

`fillScheduler.buildDeficits` computes
`s.preferredOps[key] = s.preferredOperations(key)`, the normalized-deficit
ranking, but `fillScheduler.batch` builds the request with
`preferredOperations: s.fill.OperationPreference`, the static pilot order
(`generator/internal/stages/03-task-generation/03b-construct-task-definitions/fill_scheduler.go`).
`s.preferredOps` is never read, so the cover search runs with the declared
tie-break list instead of the live ledger order the contract describes.

**Observed (2026-12-03, 56-task step-9 release).** The release carries 333 clue
occurrences: angle 55.6%, centroid 18.6%, area 10.2%, adjacent_to 9.9%,
categorical 5.7%. The plan's step-9 occurrence targets are centroid 56.6%,
angle 18.9%, area 18.9%, adjacent_to 5.7%. The kept fact pool is
centroid-heavy (66.3% centroid, 18.0% angle), and the static order puts angle
second and centroid last, so the first cover is 60.9% angle. Under the final
deficit order (centroid first) the first cover is 74.3% centroid and 5.0%
angle. The measurement is the gitignored artifact
`runs/manual_verification/step9-operation-mix-2026-12-03/`.

**Not a one-line fix.** Centroid-first loses a cover for 71 of 146 witnesses
inside the 20,000-expansion cap, because the centroid subtree consumes the
shared budget before the angle branch. The wiring needs a per-operation
expansion share or a pruning change; the same starvation is `HD3`'s remaining
justification in
[`high-step-depth.md` §3.6](../../../plans/dec/02/high-step-depth.md#36-the-operation-order-and-the-shared-budget).

**Verification.** A request for a step whose ledger underfills centroid carries
centroid first, and a fill run moves the operation-occurrence mix toward the
plan targets without reducing the accepted task count.

### UF-8 — A clue-bearing CadQuery profile task is still constructible

**Owner docs:**
[`task-structure.md` §2.4.1](../requirements/task-structure.md#241-answer-meaning-and-the-graph),
[`shortcut-resistance.md`](../requirements/shortcut-resistance.md#gold-task-review),
and
[`DS-REQ-49`](../requirements/decisions.md#ds-req-49--a-construction-only-subject-is-not-a-task-target).
**Status:** open.

`DS-REQ-49` makes a CadQuery profile target ineligible: its only answer meanings
are area or perimeter, read from the sketch, so a clue does not rescue it. `03b`
rejects only a 0-clue profile task
(`Test03bZeroClueProfileTargetIsRejected`); a clue-bearing profile target still
reaches construction and can write a `TargetCadQueryProfile` definition.

**Observed.** The 0-clue test passes, but the projection and construction path
do not reject `TargetCadQueryProfile` when the definition carries a clue. The P0
gold record is rejected, yet the constructor would accept the same cell with a
clue.

**Verification.** A construction attempt for `TargetCadQueryProfile` +
`AnswerArea` with at least one clue is rejected as `no_cover` (or the cell is
not requested), a new test pins it, and the CadQuery profile cell stays a P0
gap until a shape-derived reading lands.

### UF-13 — A CadQuery selector result has no reference phrase

**Owner docs:**
[`reference-forms.md` §P1](../requirements/views/reference-forms.md#p1) and
[`03b` construction](pipeline/03-task-generation/03b-construct-task-definitions/a-construction.md).
**Status:** open.

The P1 matrix marks the CadQuery selector result reference phrase missing, and
`04` has no phrase for it. The verified record reads the CadQuery selector
result only as the task target, so its clue refers to the selected edge, not to
a CadQuery selector result. A task that reads one CadQuery selector result from
an earlier clue has no prompt form.

**Observed.** A relation or comparison reference whose category is
`cadquery_selector_result` renders no phrase.

**Verification.** `reference-forms.md` defines the phrase, `prompts.yaml` and
`04` implement it, and a record whose clue reads a CadQuery selector result set
renders.

### UF-12 — The production search never binds an intermediate state

**Owner docs:**
[`DS-REQ-08`](../requirements/decisions.md#ds-req-08--tasks-refer-to-the-final-solid-state-in-p0)
and
[`03b` construction](pipeline/03-task-generation/03b-construct-task-definitions/a-construction.md).
**Status:** open.

`TaskDefinition.state_scope` and `state_operation` now carry an intermediate
state, `graphView.withState` binds it, and the verified
`intermediate-state-volume-after-cut` oracle constructs through
`constructGiven`. No construction request names a state operation: the fill
scheduler and support table have no state-scope dimension, so the production
search still projects only the final state.

**Observed.** A release built by the scheduler has no intermediate-state task;
the cell is constructor evidence only.

**Verification.** A construction request that carries a state operation produces
an intermediate-state definition through the search path, and the release
contains one.

### UF-14 — The clue search does not enumerate aggregated references

**Owner docs:**
[`03b` construction](pipeline/03-task-generation/03b-construct-task-definitions/a-construction.md)
and [`task-structure.md` §2.2](../requirements/task-structure.md#22-task-clue).
**Status:** open.

`task-structure.md` makes `aggregated` a clue reduction form, and
`prompt-content.md` §4.2 gives the phrase “the largest of the faces from clue
1”. `03b` evaluates an aggregated reference a pinned chain names, and the P1
`face-adjacent-to-largest` oracle constructs through `constructGiven`. The
production search does not enumerate one: `relationSpecs` and `objectSets` build
only filtered references, so a `constructWitness` search cannot discover a chain
that reads an aggregated set.

**Observed.** `evaluateCheckFor`/`referenceSetFor` support `Aggregation`, and
`Test03bP1TaskConstructionOracleRecords` constructs the record, but no
`evaluatedClue` carries a fact whose reference is an earlier clue's aggregated
set.

**Verification.** A fixture whose target is identified only by an aggregated
reference gets a definition from the search path, and the support table records
`aggregated` as supported.

### UF-17 — The clue search never binds an earlier clue's set

**Owner docs:**
[`03b` construction](pipeline/03-task-generation/03b-construct-task-definitions/a-construction.md)
and [`task-structure.md` §2.2](../requirements/task-structure.md#22-task-clue).
**Status:** open.

`task-structure.md` lists `selected_in_earlier_clue` as a P0 clue reduction
form, and `references.go::referenceSetFor` resolves it when a typed chain names
it. The search does not propose one: `facts.go::relationSpecs` and
`facts.go::comparisonSpecs` build every reference from `graph.objectSets()`,
which is a graph-static filtered set, so no `evaluatedClue` carries a
`selected_in_earlier_clue` reference. The support table records the form as
unsupported at every step. `constructGiven` and the pinned oracle chains reach
it because they receive the typed chain, so the form has evaluator coverage but
no search coverage.

**Observed.** A release built by the search contains no
`selected_in_earlier_clue` clue at any step; a multi-clue task restates each
condition as a filtered reference. That is equivalent while the earlier set is
one filtered condition, and not equivalent once it is the intersection of
several clues.

**Verification.** A fixture whose target is identified only by a relation to
the set an earlier chain left gets a definition from the search path, and the
support table records `selected_in_earlier_clue` as supported.

### UF-18 — The shortcut-resistance failure row omits the verdict detail

**Owner docs:**
[`shortcut-resistance.md` §Rejection](../requirements/shortcut-resistance.md#rejection)
and
[`03b` construction](pipeline/03-task-generation/03b-construct-task-definitions/a-construction.md#shortcut-resistance).
**Status:** open.

`shortcut-resistance.md` says a rejected definition's failure row records the
dependency operation count, the topology flag, and the reason. The failure
record's dedupe key is `(pipeline_stage, program_id, task_id, input_sha256,
reason_code)`, and every shortcut-resistance rejection of one program shares
that key while its count and reason differ, so `detail` cannot vary without
breaking the merge (`failure-record.md#dedupe-key`). `03b` therefore writes the
canonical detail `the definition failed shortcut_resistance`; the count,
topology flag, and reason are not persisted for a rejected definition.

**Observed.** Two plan revisions wrote `verdict=unknown count=0
topology=false reason=state_unresolved` and `verdict=fail count=2
topology=false reason=below_min_without_topology` under one failure id, and
`05` blocked the 2026-12-03 tail-mix dev run with `columns disagree`. The
canonical detail makes the merge well-defined; the row still omits the three
fields the requirement asks for.

**Verification.** A rejected definition's failure row carries the dependency
count, the topology flag, and the reason while repeated rejections still merge
into one row; or the requirement moves those fields to the ledger stop detail
and the validity record and drops them from the failure row.

### UF-16 — The step-capacity bound does not count an aggregated named-set read

**Owner docs:**
[`03b` construction](pipeline/03-task-generation/03b-construct-task-definitions/a-construction.md)
and [`task-structure.md` §2.2](../requirements/task-structure.md#22-task-clue).
**Status:** open.

An aggregated read of a named reference set contributes the reduction as one
more reference condition step than a direct read
(`factSpec.clueReferenceSteps`), and `03b` now emits it. The search's capacity
estimate, `steps.go::maxClueStepCapacity`, still counts only
`maxNamedSetClues` steps per reader, so `maximumTaskSteps` and
`minimumCluesForSteps` ignore the reduction.

**Observed.** The census's maximum step count is low by up to
`maxNamedSetDeclarations`, and a step count that two aggregated readers could
reach may be searched with a higher clue minimum.

**Verification.** The capacity counts the reduction for the set categories a
graph can supply, or the bound is documented as a deliberate under-estimate for
the tier it serves.

### UF-11 — A feature added-material volume answer is not resolvable

**Owner docs:**
[`DS-REQ-48`](../requirements/decisions.md#ds-req-48--a-feature-targets-volume-is-its-material-change-region)
and
[`task-structure.md` §2.1](../requirements/task-structure.md#21-task-target).
**Status:** open.

`DS-REQ-48` makes a feature's volume the volume of the region it adds or
removes. `03b` resolves only `removes_material`: `featureRegionVolume`,
`answerCandidates`, and the rank and aggregation orderings read the removed
region, so a feature that only adds material is not an answer candidate. The
verified P1 records are all removed-material tasks, and the question form
`dataset.question.feature_volume` says “remove”.

**Observed.** An added-material feature target plus `AnswerVolume` has no
projection and no prompt question.

**Verification.** A feature added-material volume record constructs, and the
question selects the added-material wording from the target's region sign.

### UF-10 — A resumed run can keep a family in two splits

**Owning doc:** [`03a` replan]
(pipeline/03-task-generation/03a-allocate-task-quotas/d-replan.md#resume) and
[`05` validation](pipeline/05-validate-and-export-release.md); the rule is
`05`'s split isolation check in
`generator/internal/stages/05-validate-and-export-release/validate.go`
(`validateTable`).

**Status:** open; the code is patched (2026-12-04) and the resume run
verification is pending.

**Doc sentence.** A family has exactly one split
([`05`](pipeline/05-validate-and-export-release.md)), and a plan revision keeps
a family that already has accepted tasks in its split
([`d-replan.md`](pipeline/03-task-generation/03a-allocate-task-quotas/d-replan.md#resume),
[`c-quota-allocation.md`](pipeline/03-task-generation/03a-allocate-task-quotas/c-quota-allocation.md#program-capacity-and-split-assignment)).

**Code.** `runAllocation` supplied `PreviousFamilyAssignment` only when
`override != nil && override.ParentPlanVersion > 0`
(`generator/internal/run/pipeline_stage_03a.go`). A resumed run that re-derived
the initial plan called an empty override, and the stale plan revision had
already been removed as stale, so it wrote `allocate_task_quotas.PlanVersion`
again with no pin; the larger program pool could change an existing family's
assignment, and `03b`'s committed definitions kept the old split because the
`03b` resume reads them as accepted.

The patch pins from the durable record. `previousFamilyAssignment` reads the
committed plan (or the forced pass's backup), and `Run` falls back to the
accepted definition's own `AcceptedTask.Split` for a family no plan names. A
re-derivation whose initial part was removed therefore still pins every family
that already has accepted tasks.

**Observed (2026-12-02, a dev sample at steps 5–10).** After the pool grew from
100 to 111 programs and the run was resumed, `03b` held 245 definitions with 8
families in two splits; for example
`abc:00554275_58ada7d4df48ba0f834c7b41` had `split=train` definitions at steps
5–7 and `split=validation` definitions at steps 6–7, while every checked-in
`task-quota-plan-3..9.parquet` assigns that family `train`. `05` refused the
release with `split isolation: family ... is in both train and validation`. A
fresh run over the final 111-program pool passed `05` with 68 families and no
multi-split family, so the defect is in the resume path, not the assignment
rule.

**Verification.** Resume a run whose program pool grows between passes, finish
`05`, and confirm no family has two splits in the release and in
`family-split-registry.parquet`.

### UF-22 — A solid-state target is marked at a point, not drawn as the solid

**Owner docs:**
[`dataset-browser.md#frontend`](devtools/dataset-browser.md#frontend), which
says a task opens "the final solid state with the target and clue-bound
entities in
distinct colours", and says only a target with no face, edge, or vertex geometry
on the final solid, such as a region target, is marked at its graph centroid.
**Status:** open; the owner deferred the patch on 2026-12-04.

`tools/manual-verification/task_bindings.py::build_highlights` calls
`bind_or_point(target_key, target_highlight)` for every target. A solid-state
target has a graph centroid but is not a face, edge, or vertex, so it takes the
point fallback and the whole solid stays neutral. On a multi-body compound the
`T` point sits in empty space between the bodies, and the scene does not show
which geometry the answer is read from. The screenshot in the 2026-12-04 review
of `cadqatask:1f59dd9777d104e6eb016bc769a0e8006ed6c13451347cf56baa3368a9dfd0d3`
shows the seven bodies neutral with the `T` marker between them.

**Verification.** A release task whose target category is `solid_state` draws
the whole final solid in `TARGET_COLOR`, including every body of a compound, and
keeps the `T` point marker only for a target with no solid geometry, such as a
region.

### UF-23 — The 01e manifest counts tier and collection from the selection, not the normalized rows

**Owner docs:**
[`01e-write-external-dataset-manifest.md`](pipeline/01e-write-external-dataset-manifest.md#counts-and-status),
which counts one program per tier and collection "over normalized rows only",
and
[`testing/01e-write-external-dataset-manifest.md`](pipeline/testing/01e-write-external-dataset-manifest.md),
whose failure test reads a normalized row's `source_id`.
**Status:** open.

`NormalizedProgram` carries no `source_id`, `source_collection`, or `tier`
(`generator/internal/iocontracts/program.go::NormalizedProgram`), and
`write_external_dataset_manifest.go::Run` counts `counts_by_tier` and
`counts_by_collection` over every active selection row, including a program that
failed normalization. The contract's "over normalized rows only" and the test's
`source_id` check therefore do not hold. Fix by adding the three provenance
fields to `NormalizedProgram` and counting normalized rows, or by changing the
contract to a selection join and updating both docs.

**Verification.** A run with one active program rejected by `01d` leaves that
program out of `counts_by_tier`, `counts_by_collection`, and `counts_by_family`,
and a normalized row whose `source_id` is absent from the selection fails the
write.

### UF-24 — The P1 oracle records' tolerances are not the derived grading tolerance

**Owner docs:**
[`testing/oracles/task-construction/README.md`](pipeline/testing/oracles/task-construction/README.md),
whose §7 says the recorded tolerance is the derived grading tolerance, and
`DS-REQ-14`, which fixes that tolerance as half a unit in the last stated place
of the projected four-significant-figure answer.
**Status:** open.

Sixteen records record a tolerance that differs from
`HalfUnitDecimalText(value, 4)`, and several are `verified`. The recorded and
derived values:

| Record | Recorded | Derived |
|---|---:|---:|
| `box-bottom-face-area-by-angle` | 0.5 | 0.05 |
| `box-chamfer-slant-angle` | 0.5 | 0.005 |
| `box-extent` | 0.05 | 0.005 |
| `box-top-bottom-distance` | 0.5 | 0.0005 |
| `box-vertex-position` | 0.05 | 0.005 |
| `box-with-hole-edge-length-earlier-clue` | 0.5 | 0.005 |
| `box-with-hole-top-face-centroid` | 0.05 | 0.0005 |
| `stacked-vertex-position-step-8` | 0.05 | 0.005 |
| `p1/face-named-set-nearest-step-7` | 0.005 | 0.05 |
| `p1/feature-clipped-circle-cadquery-profile-provenance` | 0.005 | 0.05 |
| `p1/feature-clipped-largest-removed-volume` | 0.005 | 0.05 |
| `p1/feature-largest-removed-volume` | 0.005 | 0.05 |
| `p1/intermediate-state-volume-after-cut` | 0.005 | 0.5 |
| `p1/intermediate-state-volume` | 0.005 | 0.5 |
| `p1/stacked-vertex-position-step-7` | 0.05 | 0.005 |
| `p1/stacked-vertex-position-step-9` | 0.05 | 0.005 |

`Test03bTaskConstructionOracleRecords` does not read `answer.tolerance`, so the
drift is not caught.

**Verification.** Every record's `answer.tolerance` equals
`HalfUnitDecimalText(answer.value_text, 4)`, and the test asserts the equality.

### UF-25 — A budget-stopped cell is re-scheduled in every batch

**Owner docs:**
[`d-fill-scheduler.md#round`](pipeline/03-task-generation/03b-construct-task-definitions/d-fill-scheduler.md#round),
whose settled-ruling paragraph says a row is not scored while a ruling stands
for the same supply identity, and whose `TG-31` sentence says a construction
underfill with no retryable stop detail is `unknown` and is scored again in the
next round.
**Status:** blocked (`TG-31` decides the opposite of the fix below, so the
verdict rule is the owner's call).

A batch is a new query — the accepted set, each row's `remaining_count`, the
per-program attempt counts and the capability profiles all move between batches
— but it is not a new *program set*. `fillScheduler.candidates` emits one
candidate per program, cell, and step count, `batch` ranks them by normalized
deficit, and a cell whose search ended `search_budget`, `attempt_gate`, or
`no_cover` keeps its remaining count. So the same dry cell tops the ranking
again, the same programs are scheduled again, and nothing records "searched,
nothing here" as terminal: the only stops that close a candidate are
`attempt_gate` and `program_attempt_ceiling`, and both retire a *program*, not
a cell.

**Observed (2026-12-08, `p1-full-10k-rebalanced-2026-12-06`).** Attempts spent
by the ceiling the cell recorded: `147,510` on cells that recorded ceiling zero
against `263` on the cells that reached step 10. Of 5,081 probed cells, 1,544
`measured`, 2,144 `search_budget`, 678 `attempt_gate`, 607 `no_cover`. Batch
boundaries inside one pass came 11 minutes apart at first and then 18 hours
apart for +58 definitions, and the pass ends when the run total is spent
(`max_total_attempts` = `attempts_per_candidate_task` × the plan's candidate
target ≈ 16,680 here, 15,888 spent), not when the demand is met. The wide tail
run `p1-tail-focused-2026-12-07/step8910` shows the same thing across runs: 37
of the 142 definitions in its first batch (26%) already existed in the merged
release, because its selection is a prefix superset of the earlier 1,500-program
sample and the fill had no verdict for those cells.

**The price is paid in reads, not only in re-querying.** On a running pass of
`step8910`, `/proc/<pid>/io` reported 96 GB read against an 8.5 GB graph pool —
about eleven full re-decodes — at roughly 1.1 GB/min with one core pegged.
`constructBatch` decodes every shard that holds a selected program
(`decodeShards(groupProgramsByShard(selected))`), and a batch's programs span
the pool, so each batch pays the whole decode again on its way to accepting a
handful of definitions.

**A running pass is also unobservable.** `03b` writes `parts/`,
`program-capability-profiles.parquet`, `costs.json`, the target ledger, and the
shared `question-memo.parquet` only at a batch flush; on `step8910` all five,
including the 233 MB memo, carried the same minute. The log prints stage
boundaries only, and `--flush-interval` is not a timer — the flush tracker is
consulted when a row is added, so a batch that accepts nothing writes nothing
for hours and the reader cannot tell a slow batch from a stalled one.

**Recommendation.** Three changes, in this order:

1. Record a completed cell search as a settled verdict carrying its stop class
   (`search_budget`, `attempt_gate`, `no_cover`), under the supply identity, and
   have `score` skip it the way it skips `no_request` and `accepted_miss`. Drop
   those verdicts on a supply-identity change, like the other rulings.
2. Rotate programs inside a pass: prefer a program the pass has not scheduled
   since its last acceptance, so a batch covers the unsearched remainder instead
   of re-ranking the same targets. This is what makes "batch" mean a slice of
   the pool rather than a slice of time.
3. Stop the pass on diminishing returns — end it when a batch's
   accepted-per-attempt falls below a floor relative to the first batch — so the
   rest of the run total is not spent confirming known-dry cells.

Cost and visibility have their own small fixes: decode only the shards the batch
actually requests and keep the decoded part alive across batches in the same
pass, instead of re-reading the pool; log one line per batch with its request
count, attempts, accepted count, and decoded shards; and write the target ledger
every N attempts rather than once per batch, which it can afford at its size.

The first change is not local: `TG-31` currently says a budget-stopped underfill
is `unknown` and must be rescored, so the entry is `blocked` until the owner
decides the verdict rule. The second changes scheduling order and therefore the
seed path.

**Verification.** A second batch in the same pass contains no cell whose first
batch ended `search_budget`, `attempt_gate`, or `no_cover`; a rerun of the same
inputs still produces byte-identical parts; and the second batch's
accepted-per-attempt rate stays within one order of magnitude of the first's.

## Withdrawn

### UF-7 — Operation value answers are never supported

**Owner docs:**
[capability coverage](../requirements/views/capability-coverage.md#p0-answer-meanings),
[support derivation](pipeline/03-task-generation/03a-allocate-task-quotas/a-support-derivation.md),
and [`task-structure.md`](../requirements/task-structure.md) §§2.1 and 2.4.
**Status:** withdrawn (2026-12-04). `DS-REQ-54` defers the operation target and
its signed effect answers to P2; `P2-W7` carries the work, and this entry stays
as the P2 defect record.

`capability-coverage.md` gives `operation` the `material_change` and
`topology_change` answer meanings, read from `volume_change` and
`topology_change`; `support-table.json` supports both at steps 1–3; and
`task-structure.md` makes Operation a P0 target and both meanings P0. The code
never offers the cell:

- `censusGraph.candidates` in the `03a` census
  (`generator/internal/stages/03-task-generation/03a-allocate-task-quotas/`)
  returns every operation entity. Operation entities carry no `state_id`, so
  the final-state filter removes none of the CadQuery workplane, CadQuery
  selector, sketch, or path operations.
- `stepBoundFor` then calls `measurementAnswerText` for every candidate.
  `volume_change` and `topology_change` are written only on the operations that
  produce a solid state. One unmeasured operation then rejects the cell for the
  whole program.
- `answerMeaningsForCategory` does list `operation` with the two meanings,
  but the census never emits them; `03b`’s capability profiles carry
  `operation` only with `identity`.

**Observed (run0003).** The release exports 0 operation targets, 0
`material_change`, and 0 `topology_change`. The target ledger has 49 unfilled
`operation` target slots and `capability_deficit` decisions for both meanings.
No program of the 130 in the run has every operation measured, so no program can
offer either cell. The `operation + identity` cell is also unaccepted (27
profiles, 0 accepted attempts); the missing prompt-safe operation description is
tracked by `KI-DS-REQ-21` in
[`dataset-kernel-known-issues.md`](../../../plans/nov/19/dataset-kernel-known-issues.md#ki-ds-req-21--taskdefinition-has-no-prompt-safe-entity-description),
and that is a second blocker, not the cause of the zero for those two answer
meanings.

**Verification.** `MC-116` fixes the operation target phrase and candidate set.
A program whose operation set mixes CadQuery workplane, CadQuery selector, and
solid-producing operations then reports `operation + material_change` and
`operation + topology_change` in its census; `03b` constructs at least one task
for each; the target ledger’s `capability_deficit` rows for the two meanings
disappear.
