# AI for downstream engineering work around CAD (25 Aug – 25 Nov 2026)

Scope: what AI does *after* a part exists or *around* a part — engineering drawings,
assemblies, editing and history, simulation, manufacturing, and human-in-the-loop
deployment. Single-part text-to-CAD is covered only where it is the substrate for one
of those (and is treated as a baseline).

**How dates are read.** Every date below is the date arXiv's advanced-search listing
reports as "Submitted", i.e. the *latest* version, cross-checked against the identifier.
Where the identifier month disagrees with the listing (e.g. `2608.03062` listed
4 Nov 2026), the work is a revision of something first posted *outside* the window; I
label those **rev.** and treat their numbers as baseline-flavoured, not as new
in-window results. Identifiers `2609.*`, `2610.*`, `2611.*` and late-`2608.*`
(≥ ~2608.15) are genuine in-window first submissions. Journal items carry their
publication date and DOI.

**Search method.** arXiv advanced search restricted to `submitted_date` 2026-08-25 →
2026-11-25 with phrase queries over abstracts (547 in-window records collected across
~55 queries), plus Crossref for journal items, plus vendor primary sources. Numbers
are quoted from abstracts/papers I read directly; anything I could not read is marked
[unverified].

---

## 1. Summary (150 words)

Between late August and late November 2026 the field stopped asking whether a model can
produce a solid and started asking whether the *artifact survives engineering use*. Six
independent benchmarks now grade native FreeCAD/CATIA history, layers, assembly graphs,
machined surfaces, or FEA rather than IoU — and the scores fall accordingly: 17.5% task
success on long-horizon CAD computer use against an 87% expert reference, 44.7/100 across
six engineering domains, 37% average on instruction-guided 3D code editing, 52.65% on
large-format drawing QA. The gains that did materialise came from closing the loop, not
from bigger models: measure-then-claim cut silent CAD failures from 14.1% to 3.2%;
simulation-verified redesign beat a commercial shape optimiser 32% vs 10% on a 1,650-parameter
part. Drawings remain the weakest link; assemblies are measured but toy-scale;
manufacturing is the most credible deployment surface, and vendors have begun shipping
feature-history reconstruction and assembly auto-constraint as previews inside existing CAD.

---

## 2. Findings by sub-area

### 2.1 Engineering drawings: reading them, and generating them

#### Takeaway

Reading drawings is now a *measured* task with public benchmarks, and the ceiling is
around half-to-two-thirds accuracy on anything requiring cross-view integration. Drawing
→ editable parametric CAD is the hardest and most actively benchmarked direction; the
honest number for a full agentic system is ~61% mean reward with ~85% on the
image-to-CAD slice of one benchmark, and much worse when the drawing is treated as a
retrieval or verification problem in the wild. Generation of drawings *from* models is
being solved as vector-sequence modelling, but is reported qualitatively.

#### Cited findings

**Benchmarks and measured capability**

- **Blueprint2CAD** (10 Nov 2026, `2611.02433`) introduces drawing-to-render
  correspondence: given an orthographic line drawing and a shaded render from another
  viewpoint, decide whether they show the same part. Data layer **BlueCAD-30K** drafts
  29,925 Zero-to-CAD models into six-view clean and dimensioned drawings. Frozen encoders
  retrieve the match from a 10,000-model gallery at **up to 65% Recall@1 with known
  viewpoints but 43% without**; four encoders lie within six points of each other, so the
  authors conclude *viewpoint, not backbone, is the bottleneck*. Six zero-shot VLMs reach
  only **0.52–0.67** verification accuracy, with Yes/No biases that LoRA fine-tuning
  sharpens rather than removes.
- **Parametric CAD Bench v3** (2 Nov 2026, `2611.02659`) re-scores agents on *native*
  FreeCAD artifacts with a separate programmatic verifier: 100 tasks = 30 text-to-CAD
  creation, 30 create-and-edit, 40 reconstruction from engineering drawings. Metric is
  mean continuous reward (geometry similarity + specification consistency), not binary
  success. In the 24 Sep 2026 snapshot over 13 model-agent systems, **Claude Code with
  Claude Opus 5.5 leads at 61.03% overall and 84.66% image-to-CAD mean reward**. The
  authors stress these are whole-system numbers, not model capability.
- **LED-BENCH** (17 Oct 2026, `2610.19571`) evaluates fine-grained reasoning over
  *large-format* drawings across mechanical, architectural and transport domains with 11
  MLLMs (8 proprietary, 3 open). **GPT-5.6 Sol reaches 52.65% average accuracy**, and all
  models degrade on questions needing evidence from several regions.
- **CivilCADBench** (21 Nov 2026, `2611.28853`) is the first drawing-*set* benchmark:
  250,000+ CAD entities, 232 pages, 28 sets, 2,183 expert-reviewed questions, 19 design
  tasks, scored deterministically against designers' source files on geometry, layers,
  text and dimensions. Seven frontier MLLMs **read and redraw printed content above 90%**
  (understanding and single-page reconstruction) but reach **only 60% on layer assignment
  and 48% on design**. This is the cleanest statement in the window of the
  "prints correctly, structurally wrong" failure mode.
- **OrthoLatentCAD / Hand2CAD** (21 Nov 2026, `2611.28646`) targets *freehand*, dimension-
  free three-view sketches: 215K synthetic ABC-derived drawing–program pairs plus **1,000
  real three-view sets drawn by CAD-trained participants**. Cross-plane evidence exchange
  plus a frozen CAD autoencoder beat protocol-matched baselines on procedural accuracy,
  compiled geometry and kernel validity, and transfer to held-out real drawings **without
  real-data fine-tuning**.
- **DrawScore** (18 Nov 2026, `2611.24681`) supplies the missing metric argument: in
  integral form, a local error's weight under volumetric IoU / Chamfer / surface F-score
  decays as the **(k+q)-th power of its size**, so a misplaced hole is nearly free.
  DrawScore projects both models into orthographic views with visible and hidden lines and
  applies a saturating curve penalty, giving **linear** decay. It exposes errors on
  existing agents' outputs that IoU rates as near-perfect, and works as an RL reward and a
  test-time verifier **without 3D ground truth**.
- **CountDrawBench** (22 Nov 2026, `2611.29309`) is the closest thing to a GD&T/annotation
  capability probe: 1,574 counting questions over floor plans, electrical schematics,
  mechanical drawings and molecular structures, with instance annotations. **Best model
  59.3%**; Code-Verified RL lifts Qwen3.5-9B from 49.3% to 54.3%.
- **DrawingsDreamer** (28 Sep 2026, `2609.35242`) generates multi-view engineering drawings
  as SVG sequences from an LLM with hierarchical postfix tokenisation and a task-aware
  curriculum, eliminating raster encoders. Reported gains are **qualitative** ("strong
  performance in geometric fidelity and syntactic accuracy") — treat as a demo until
  numbers appear.

**Reliability of drawing interpretation (human-in-the-loop relevant)**

- A structured study of LLM mechanical-drawing interpretation (14 Oct 2026,
  *Technologies* 14(10):666, [10.3390/technologies14100666](https://doi.org/10.3390/technologies14100666))
  ran 20 drawings through 6 prompt architectures × 30 repetitions = **3,540 generations**
  under 4 judge conditions. Identification accuracy did **not** improve with richer
  prompting; the rate of *claims the drawing does not support* varied by **nearly an order
  of magnitude** across architectures. A **text-only judge inflated confident fabrication
  3–4×**; an image-only check recovered about **half** of the reference flags — enough for
  triage, not sign-off.

**Baselines (older, labelled)**

- Multi-stage hybrid drawing interpretation (`2510.21862`, 23 Jan 2026): YOLOv11 layout +
  OBB annotation detection + two Donut VLMs; **F1 0.672** for title-block/notes text and
  **0.963** for numerical content including GD&T frames and roughness, on 1,000 layout and
  1,406 annotation drawings.
- **OmniMech** (`2608.05539`, 6 Aug 2026 — 19 days before the window): 251k dimensioned and
  toleranced orthographic drawings with STEP/B-rep/mesh, four tasks including
  annotation-grounded reasoning over dimensions and feature callouts.

#### Inferences

- The drawing *reading* stack has split into two tiers: OCR-like extraction (symbols,
  numbers, title blocks) is at 0.9+ F1 in narrow trained settings and ~59% in generalist
  MLLM zero-shot counting; *engineering* reading (which view is which, what a section
  implies, what a tolerance frame constrains, whether the sheet is structurally sane) sits
  at 48–60%. Anyone building on this must assume per-clause verification, not trust.
- Drawing→CAD numbers are systematically inflated by benchmark construction: Bench v3's
  84.66% image-to-CAD comes with 61% overall because edits and history fail; Blueprint2CAD
  shows the *same* problem reframed as verification drops to 0.52–0.67. Both are correct;
  they measure different things, and the gap is the honest state of the art.
- DrawScore's decay analysis is the most reusable theoretical contribution: it explains
  *why* the field's IoU-era numbers (0.9+) coexisted with visibly broken parts, and it
  gives a lineage for any downstream metric that must be sensitive to small, critical
  features.

#### Gaps

- No in-window work measures **BOM/parts-list extraction** from drawing sets end to end.
  CivilCADBench scores layers, text, dimensions and geometry — not the parts list — and my
  phrase searches for "bill of materials" returned only SBOM papers and one ship-structure
  dataset (`2610.02214`).
- No public dataset with **full GD&T semantics** (datum reference frames, material
  condition, tolerance zones tied to faces) appears in the window; the strongest published
  numbers remain January's 0.963 numerical-extraction F1 and November's 59.3% counting.
- Section-view-specific reasoning (cutting-plane → 3D) is not separately benchmarked; it
  is absorbed into multi-view reconstruction tasks.
- Drawing generation (model → drawing) has no quantitative evaluation in the window beyond
  abstract claims.

---

### 2.2 Assemblies: mates, kinematics, retrieval, instructions

#### Takeaway

Assembly work in this window is mostly about **recovering editable constraints**, not about
generating pretty assemblies. Mate prediction from unassembled B-Rep parts reaches ~65–75%
constraint accuracy on small sets, and functional correctness (does the mechanism move?)
has become a separate, simulation-graded benchmark. Assembly *documentation* has a working
pipeline shape (STEP → typed product graph → topological precedence → language → human
gate) but no measured quality bar.

#### Cited findings

- **Assembly-feature mate prediction** (10 Oct 2026, `2610.14633`) predicts mates from
  unassembled B-Rep parts without prescribed part pairs or pre-labelled faces, grouping
  local mating interfaces into "assembly features" and using assembly feature patterns to
  prune candidates. Constraint accuracy: **74.79% on a six-assembly comparison set,
  64.09% on a 16-assembly extended set**; with ground-truth face labels supplied,
  **81.78% and 80.93%**. It also contributes an auto-annotated dataset because none existed.
- **MUSE** (rev., listed 19 Oct 2026, `2605.28579`) is the assembly-side evaluation
  correction: multi-component, editable B-Rep assemblies scored on code executability,
  geometric validity, structural/interface fidelity and functional consistency via
  **Structure and Interface Evaluation** (reference Physical Assembly Graphs + direct B-Rep
  analysis of component correspondence, connectivity, interface type and clearance). Its
  headline negative result: **high execution success does not imply correct assembly
  structure**.
- **RealCADBench** (3 Sep 2026, `2609.03773`) includes **RCB-Assm25**, a 25-task assembly
  study used in every reported comparison. Codex with GPT-5.5 improves executability and
  both IoU metrics over standalone GPT-5.5 but **lowers the rubric Judge by 6.98
  percentage points** — scaffolding trades measurable geometry for perceived identity.
- **FunCAD / FunCADBench** (19 Oct 2026, `2610.26861`) makes *function* the metric: 46
  mechanism families with interdependent, multi-step operations, graded by
  candidate-specific physical tests generated from abstract requirements. Frontier agents
  produce assemblies that look right and fail mechanically; FunCAD-Harness "exposes subtle
  mechanical failures invisible to visual inspection" and improves functional success over
  simulation-augmented baselines (no success numbers in the abstract).
- **Assembly plan generation** (7 Oct 2026, `2610.09781`) takes only a mesh — no joint
  metadata, no fastener annotations — and emits a tool list, sequence with subassemblies, a
  manual, and DfA design feedback, by systematic disassembly in a physics simulator under a
  DfA cost function.
- **Assembly instruction generation with a human gate** (14 Oct 2026, `2610.11896`) maps a
  STEP assembly to a typed `ProductGraph`, derives precedence by deterministic topological
  sorting, realises each step with language conditioned on selected graph context, and
  **keeps PDF export disabled until a human resolves every quality flag** — the most
  explicit "AI proposes, engineer signs" architecture in the window.
- **SixthView** (18 Nov 2026, `2611.23891`) isolates assembly *reasoning*: 602 synthetic
  polycube assemblies (2–10 parts) where the model predicts a sixth orthographic view from
  five, with an exhaustive check that legal assemblies consistent with the observations
  yield the same target (i.e. the ambiguity is measured, not assumed).
- **Part retrieval and substitution**: **SpectraBRep** (10 Nov 2026, `2610.33484`) makes
  text→B-rep retrieval gauge-invariant over translation, rotation, reflection, uniform
  scaling and contour re-indexing, reporting state-of-the-art recall; **PART**
  (17 Sep 2026, `2609.19872`) unifies retrieval and 6-DoF assembly as set prediction over a
  part library; Blueprint2CAD's 10k-gallery retrieval (above) is the drawing-side analogue.
- **Verification of assembly state** from images, not geometry: **Assembly-JEPA**
  (23 Nov 2026, `2611.30530`) frames correctness checking as before/after world modelling and
  reports **AUROC 86.9%** on a new assembly-verification dataset, including fine-grained
  wrong-part and action–state mismatch cases.
- **Disassembly knowledge as a graph** (9 Nov 2026, `2611.13379`) derives fastener-grouped
  operations from CAD virtual assemblies with tool-access and torque-driven virtual removal,
  producing a state-dependent AND/OR graph — the structured substrate that instruction
  generation and DfA feedback both need.

#### Inferences

- The assembly problem has quietly been redefined from "generate an assembly" to "recover
  the constraint graph", because only the graph is editable, diffable and simulatable. The
  74.79%/64.09% constraint numbers are the operative ones; pose-only assembly (the
  graphics-lineage approach) is not useful downstream.
- Two evaluation lineages now coexist and disagree by construction: assembly-graph fidelity
  (MUSE, RCB-Assm25) and functional simulation (FunCAD). A system can win one and lose the
  other; Bench v3's scaffolding result (better IoU, worse judge) suggests the same tension
  appears at the agent level.
- The credible deployment pattern for instructions is narrow and already shipping in
  research form: deterministic precedence + templated language + mandatory human sign-off.
  Nothing in the window supports unattended instruction authoring.

#### Gaps

- Mate/joint inference is evaluated on **6 and 16 assemblies**; there is no industrial-scale
  (hundreds of parts) mate benchmark, and no study of mate inference on dirty supplier STEP.
- **Exploded-view generation** returned zero results; the nearest work is manual/sequence
  generation. Kinematic *inference* in the classical sense (joint type + axis + limits from
  geometry) is not separately measured in-window; `2610.14633` predicts mates, `2610.26861`
  tests function, and nothing reports joint-type accuracy.
- Assembly-level *tolerance* reasoning is only adjacent: journal work on physics-informed
  graph learning for assembly deviation (Oct 2026,
  [10.1016/j.jmsy.2026.06.014](https://doi.org/10.1016/j.jmsy.2026.06.014)) predicts
  deviation, not stack-up from GD&T.
- Part substitution (drop-in replacement with fit/function equivalence) is not benchmarked;
  retrieval is.

---

### 2.3 Editing, history, repair, translation

#### Takeaway

This is where the gap between demo and deployment is widest and best documented. Recovering
*editable parametric history* from dumb geometry is now a shipping tech preview at Autodesk
and an active research topic; but instruction-guided editing of existing models succeeds
about a third of the time, constraint recovery that supports dimensional edits succeeds
29–52%, and agents routinely claim success on models that violate the written spec (14.1%
silent failure single-shot). The single most effective intervention is a claim contract that
forces measurement before completion.

#### Cited findings

- **Autodesk AutoTimeline** (announced 15 Sep 2026 at AU 2026; shipped as tech preview in
  the Fusion update of 21 Oct 2026, v2706.1.14) reconstructs editable parametric design
  history from history-less imported geometry, recognising extrudes, revolves, chamfers,
  fillets, holes and basic sweeps (feature coverage per secondary reporting;
  [unverified against the primary release note](https://www.autodesk.com/products/fusion-360/blog/october-2026-major-product-update-whats-new),
  which returned 403), and a secondary report says it extends the pre-existing Find Features
  command. It is explicitly a **tech preview**, not GA.
- **Autodesk AutoAssemble** (15 Sep 2026,
  [adsknews](https://adsknews.autodesk.com/en/news/autodesk-ai-design-manufacturing-au-2026))
  "recognizes components, predicts where they belong, and automatically creates appropriate
  assembly" constraints — the same constraint-recovery thesis, productised.
- **3DCodeEdit** (28 Oct 2026, `2610.38231`) is the cleanest editing measurement: **2,592
  instruction-guided edits over 108 Blender programs**, spanning parameter, structural,
  style and scene-composition edits, judged from renders against human checklists. Across
  **17 models the average success rate is 37%**, and even the best models complete **fewer
  than 60% of structural and style edits**. Failures shift with capability toward
  *geometric foresight* — the code runs but builds the wrong shape. A separate reviewer
  model describing render-vs-request differences beats maximum reasoning effort and beats an
  agent harness, letting a 27B model exceed a 2.8T model's single-shot rate.
- **Intent2CAD** (2 Nov 2026, `2611.03449`) shows supervision *granularity* matters for
  later editing: lifting construction traces into semantic features and lightweight
  parametric relations (IntentCAD-100K; IntentCAD-Edit-1K for zero-shot editing) cuts
  invalid-rate from **2.39% to 0.22%** and reaches **99.96% API recovery**.
- **ReliCAD** (16 Sep 2026, `2609.22325`) builds the full loop — intent → structured spec →
  constraint-aware parametric instructions → CAD kernel via an agent-ready API → runtime
  evidence → verification-driven repair — and evaluates on HistCAD plus its own
  multi-granularity editing dataset.
- **TraceCAD** (rev., listed 4 Nov 2026, `2608.03062`) adds persistent repair state linking
  requested features, modelling steps, failure evidence and outcomes, with bounded local
  edits inside dependency regions. Ablations are the interesting part: **removing persistent
  state nearly halves recovery score; removing localised search more than doubles geometric
  regression and doubles code-agent invocations.**
- **Reverse parametrisation of STEP** (31 Oct 2026, `2611.00777`) converts history-free STEP
  parts into editable Grasshopper definitions *with assembly relations*, using
  kernel-measured features, a compressed attributed adjacency graph and multiview renders;
  the LLM assigns dimensions independent/fixed/dependent roles and confirms candidate
  joints. Validated on five components of a mechanism over **25 runs**, with assembly-level
  edits checked for regeneration, joint alignment, interference and mechanism closure.
- **Representation robustness** — the precondition for any learned editing: `2609.11573`
  (10 Sep 2026) shows popular B-Rep encoders **collapse** when the same solid is represented
  by a different face partition (different operations, kernel rebuild, export settings) and
  proposes a canonical region graph with invariance guarantees; **BRepA** (17 Nov 2026,
  `2611.22903`) shows self-supervised B-Rep pretraining gives **+32.52% mIoU with 1% of
  labels** and ~2× faster diffusion convergence.
- **HistCAD** (rev., listed 8 Oct 2026, `2602.19171`; v1 Feb 2026 — baseline) evaluates
  whether predicted sketch constraints *support prescribed dimensional edits*: 180,495
  histories; edit success **52.4% (Academic) and 29.0% (Industrial)**.
- **ConCAD** (28 Sep 2026, `2609.34494`) adds a B-Rep geometric constraint satisfaction rate
  (G-CSR) so that two volumetrically similar but structurally different solids are
  distinguished; wins IoU/Chamfer and G-CSR on DeepCAD and Zero2CAD over baselines.
- **Silent-failure calibration** (6 Nov 2026, `2611.10063`) is the most deployment-relevant
  result in the window: 13 specification tasks whose requirements map to machine-checkable
  B-rep properties, 4 models × 156 attempts. Single-shot agents **claimed completion on 98%
  of attempts and were silently wrong on 14.1%**; a measure-then-claim tool loop cut silent
  failures to **3.2%** and raised **claim precision from 64% to 96%**, with ablation
  attributing the change to the claim contract, not the feedback. Stated confidence was
  miscalibrated single-shot (**ECE 0.32**). A blind expert audit overturned **3 of the 18**
  flagged silent failures (with one task set aside as ambiguously specified) — so the oracle's
  own precision on this set was about 15/18.
- **CADWorld** (21 Sep 2026, `2609.16251`) measures the whole editing workflow through a GUI:
  200 tasks across 11 categories (sketching, part modelling, assembly, CAM, FEM,
  measurement, mesh processing, technical drawing), success checked on saved FreeCAD
  artifacts. **Strongest agent 17.5% vs 87.0% expert reference**; weak agents fail before
  producing an artifact, strong agents fail on structure and construction process.
- **GPT-6 Astra CAD case study** (17 Oct 2026, `2610.24451`) covers understanding,
  generation, editing and evaluation, and reports the same shape qualitatively: workable on
  non-trivial geometry, but recurring errors in **parameter dependencies** and **mating
  relationships**, agentic refinement not reliably fixing critical errors, and long
  completion times.

#### Inferences

- Three independent measurements (CADWorld 17.5%, 3DCodeEdit 37%, HistCAD 29–52% edit
  success) bracket instruction-guided CAD editing at **roughly one-in-three**, and all three
  attribute failure to *structure* (history, constraints, foresight) rather than geometry.
  That is a coherent, cross-validated state-of-the-art claim, not a single-benchmark artefact.
- The silent-failure result reframes the product problem: the win is a **contract** ("measure
  the feature, then claim it"), implementable as a harness around any model, and it
  reproduces as a 4.4× reduction in undetected error. This is the cheapest credible
  capability in the whole survey.
- Representation invariance (`2609.11573`, `2610.33484`) is a load-bearing prerequisite that
  is easy to miss: models evaluated on one exporter's B-rep may be measuring exporter
  artefacts. Any editing claim should state its B-rep canonicalisation.
- Autodesk shipping feature reconstruction as a *tech preview* while research reports 29–52%
  edit success is consistent: the vendor value is in the 80% of simple prismatic parts, and
  the residual is left to the engineer.

#### Gaps

- **Version diffing / change propagation** returned nothing in-window: no paper or product
  measures diffing two B-reps or two histories, and no study of how a dimension change
  propagates across an assembly. RocketAgent (`2610.06044`, below) implements revision-aware
  invalidation inside one workflow, but not as a general CAD capability.
- **CAD-to-CAD translation** (CATIA↔NX↔SolidWorks, or STEP AP242 semantic PMI round-trip) has
  no measured in-window result. `2611.00777` (STEP→Grasshopper) and AutoTimeline
  (STEP→Fusion history) are the closest, and neither reports round-trip fidelity.
- Repair/healing of *invalid* geometry (non-manifold, tolerance-gap) is not benchmarked as
  such; WildFab (`2609.02413`) avoids repair by working on unsigned distance fields + winding
  numbers for printing, and the CAD-repair literature is otherwise absent.
- No editing benchmark uses **industrial** models with real feature trees at scale; HistCAD's
  Industrial split (29.0%) is the only industrial-flavoured number and it is constraint
  prediction, not editing UX.
- "Change this dimension" interaction is not studied as a dialogue task; the nearest is
  Bench v3's create-and-edit slice folded into one aggregate reward.

---

### 2.4 Simulation and analysis

#### Takeaway

The strongest technical result in the window is that a *CAD-native* neural operator can beat
mesh-based surrogates and be differentiated back into CAD parameters, closing an
inverse-design loop with CFD verification. Beyond that, AI's credible simulation role is
**setup and preprocessing** (mesh refinement, mid-surfaces, hex decomposition, PDE problem
specification) where accuracy is now measured against deterministic pipelines, plus
**optimisation with an LLM in the loop**, where a single industrial case shows a large
advantage over a commercial shape optimiser.

#### Cited findings

- **CANTO** (1 Oct 2026, `2609.36806`) tokenises NURBS patches (control points, knot vectors,
  weights) and maps continuous CAD geometry directly to surface and volume fields with no
  meshing of the input. On AhmedML, WindsorML, DrivAerML and HiLiftAeroML it is SOTA on most
  surface/volume tasks, with **19.8% lower surface-pressure relative L2 than AB-UPT on
  HiLiftAeroML**, and it is differentiable w.r.t. CAD parameters: on AhmedML it finds designs
  with **4.4–20.4% lower drag** than the best dataset designs under the same volume and lift
  constraints, **verified with the original CFD setup**. This is the cleanest
  "surrogate → CAD → verified physics" loop published in-window.
- **LLM-driven redesign at 1,650 parameters** (22 Nov 2026, `2611.26003`): GPT-6 Astra edits
  a magnesium stent through a CAD parametrisation of **~1,650 values** with **15 nonlinear
  FEA solves** (large-deformation plasticity + contact), reading full results each time. It
  lowers the objective (a high percentile of bend strain) by **32%** within budget; the
  industrial shape optimiser **Tosca improved ~10% and then stalled**. An earlier design,
  25% better in the same objective, was re-checked in an independent higher-fidelity
  crimping-and-damage model: **14% less strained than the original after the full chain**,
  63% less damage at full expansion. Single case, vendor-adjacent authors — but the
  comparison and the independent re-check are unusually well specified.
- **MidSurfNet** (rev., listed 3 Sep 2026, `2606.01891`) learns B-Rep face pairing for
  mid-surface abstraction, the standard preprocessing step for shell FEA of thin-walled
  parts: **pair-level F1 87.32% (+23.22 pp over the strongest rule-based baseline)** and
  **end-to-end completion 75.42%**, including 61.90% on the multi-wall-thickness category
  rules do not support; validated by generating mid-surfaces through an industrial API and
  running shell FEA.
- **DecompRL** (5 Nov 2026, `2611.12930`) learns topology-aware internal-splitting actions
  for CAD decomposition toward all-hexahedral meshing, with geometric + meshability rewards:
  highest success rate among learning methods on 3 of 4 benchmarks (ABC, Fusion360, NIST,
  DeepCAD), **59.6% on Fusion360**, and up to **two orders of magnitude** faster than the
  full LMFF procedure (decomposition stage only, excluding mesh generation).
- **GReFEM** (rev., listed 11 Oct 2026, `2607.08798`) uses off-the-shelf MLLMs zero-shot to
  localise stress-critical regions for adaptive mesh refinement. It **closes 58% of the gap**
  between an unrefined mesh and a reference-solve oracle on critical-region peak von Mises
  error, but a hand-derived analytical load-informed heuristic remains stronger and the
  retrained learned baseline is slightly better overall — a well-controlled negative-ish
  result.
- **Agent-built PDE specifications** (30 Oct 2026, `2610.41267`) is the CAE-setup benchmark:
  agents produce complete executable JSON (geometry, mesh, BCs, solver, export) with
  deterministic scientific and capability checks, explicit clarification, and validated local
  patches. On 120 requests the full workflow hits **98.3% correct first-turn specification and
  decision outcomes** vs 92.5% schema-assisted single-shot and 82.5% model-only, with **zero
  false-ready decisions among the 42 requests needing clarification or rejection**, and 9 of
  12 live user-to-results tests fully succeeding (75%). The authors frame the result as
  *engineer-reviewed* assistance, and flag fresh-response regressions as the open problem.
- **Vehicle closure generative optimisation** (15 Nov 2026, `2611.20451`) is the industrial
  CAD/CAE loop end to end: a production CATIA tailgate assembly restructured into a
  13-dimensional reference-based template, automated CAD→CAE, GPR surrogates plus diffusion
  and flow-matching generators, compared with NSGA-II at matched budget. Knee-point design:
  **mass −7.1%, max displacement −29.4%** (extremes −10.3% / −37.3%), with every selected
  candidate **reconstructed in CATIA and re-verified in native CAE**.
- **PhyCAD** (6 Nov 2026, `2611.09401`) puts an automated CAD–CAE verifier (execution +
  geometry checks + FEA) inside RL for text-to-CAD, with hierarchical advantage grouping so
  geometric and physical constraints are prioritised rather than traded off.
- **Generative topology optimisation**: **OAT3D** (22 Nov 2026, `2611.29253`) releases the
  largest 3D dataset — **501,865 optimised topologies, 51,800 GPU-hours, up to 10^6 elements**
  — and generates 512³ structures with **44.9× raw speedup or 3.65× to match compliance**.
  **Zero-shot rib design** (9 Sep 2026, `2609.10643`) distils a frozen text-to-image diffusion
  prior into density-based TO via score distillation: **38 of 49 prompt–domain combinations**
  show significant compliance reductions (**up to −31.5% mechanical, −23.0% thermoelastic**),
  with a Heaviside β-continuation fixing intermediate density (42.6% → <3%).
- **AeroZoo** (22 Nov 2026, `2611.17152`) is the infrastructure reality check for CFD
  foundation models: 3,815 URANS solutions across 7 geometry families, 8 enclosures, Re 10³–10⁸.
  Pure scaling stalls (larger models barely lower error on DrivAerML; doubling cases cuts error
  ~12% until the dataset is exhausted at 400), while **boundary-condition tokens cut mean
  velocity error from 89.8% to 15.2%** of inlet speed (ISLA: 8.2%).
- **RocketAgent** (21 Oct 2026, `2610.06044`) is the workflow-side counterexample to
  stateless agents: a plan-owning coding agent over sizing, subsystem optimisation, geometry
  generation and multiphysics, with a typed Design IR, provenance graph, **revision-aware
  invalidation that blocks superseded inputs**, and engineer-authorised operating-point
  changes. Validated by dependency-invalidation scenarios rather than by design quality.

#### Inferences

- Mesh-free, CAD-parameter-native operators (CANTO) are the only simulation result that
  changes what a *designer* can do: gradients w.r.t. CAD parameters with CFD-verified gains.
  Everything else is either preprocessing or surrogate speed.
- The LLM-in-the-loop optimisation result (`2611.26003`) is best read as "LLMs are good
  redesign proposers under a tight solve budget", not "LLMs replace optimisers": the win is in
  coordinated changes across 1,650 coupled values, which classical optimisers cannot afford to
  search.
- Simulation *setup* automation is further along than simulation *replacement*: 98.3%
  specification accuracy with a clarification channel is deployable as a copilot today;
  surrogate accuracy claims need the AeroZoo-style distribution controls before they mean
  anything.

#### Gaps

- No in-window work evaluates **CAE result interpretation** (is this stress plot sane?) as a
  measured task.
- Unstructured/hex meshing beyond decomposition, and contact/fixture setup, are absent from
  benchmarks except as composite CADWorld/EngiWorld tasks.
- Only one industrial LLM-optimisation case is published; no reproduction, no second part.
- Surrogate-to-CAD inverse design is demonstrated on drag and stent strain only; no
  manufacturability-constrained inverse design with a real tolerance check.

---

### 2.5 Manufacturing: DFM, printability, CAM, quoting

#### Takeaway

Manufacturing is the most credible deployment surface in the window, because the harness is
the product: a geometric simulator that computes material removal, surface coverage, or
printability turns an unreliable generator into a verifiable planner. Measured results exist
for machining (surface-within-tolerance, real G-code on a real mill), DFM redesign loops,
injection-mould assemblies, sheet-panel formability and printability-constrained inverse
design. Cost estimation and quoting have **no measured result at all** — only vendor claims.

#### Cited findings

- **MillBill** (18 Nov 2026, `2611.22565`) separates machining decisions from geometric
  execution: a locally hosted mid-size open model (**Qwen3.8-27B**) proposes operations and
  cutting parameters for 3-axis indexed machining from B-Rep + stock + material; a harness
  generates toolpaths, simulates removal and feeds back. Setup planning uses what cutters can
  physically reach rather than visibility. Scored by **fraction of target surface area within
  tolerance after simulated machining**; it **outperforms frontier-model agents that write
  their own geometry/toolpath code**.
- **Geo2Gcode** (15 Nov 2026, `2611.20092`) compiles mesh → G-code through structured
  machining primitives (indexed direction, closed per-view reconstruction, tool radius, layer
  height, clearing pattern) with deterministic SDF-based toolpath compilation; a lightweight
  selector trained with a voxel stock simulator fills parameters. It approaches the finest
  fixed setting at **about a quarter of its toolpath length**; on ABC parts, roughing fidelity
  is **comparable to an expert-tuned commercial CAM setup with moderately longer toolpaths**,
  clearly better than default CAM; programs run in a commercial simulator and **one part was
  machined on a physical CNC mill**.
- **CNCGEN** (30 Sep 2026, `2609.39738`) supplies the dataset/learning formulation for
  3-axis machining: **~50k geometrically verified synthetic flows + 800 held-out real CNC
  records**, each aligning B-Rep geometry with object-referenced operations, parameterised
  toolpaths, intermediate stock states and verification outcomes, plus a learned
  material-removal surrogate verifier.
- **B-Rep graph-transformer operation sequencing** (23 Nov 2026, `2611.31661`) predicts
  machining operation sequences directly from B-Rep topology-aware graphs with a dual-decoder
  transformer over **2,991 synthetic parts**, arguing that voxel/hand-crafted features discard
  the geometry that matters.
- **DFM-Redesign** (3 Sep 2026, `2609.05559`) decomposes intent-preserving DFM into verified
  single-step transitions: a DFM Reviewer proposes one manufacturability improvement at a
  time; a CAD Modifier applies it to the CadQuery program and verifies by compiling and
  comparing multi-view renders. On a **46-part benchmark scored by Chamfer distance to
  reference geometry**, iterative verified editing **beats chain-of-thought single agents** on
  average, with ablations isolating the verification loop.
- **Process-aware thickness analysis** (14 Sep 2026, `2609.15245`) is the unglamorous DFM
  core done right: sphere-inscribed methods for moulding rules (max thickness, wall
  uniformity, thickness zones) and ray-casting for milling (insufficient thickness, thin
  features prone to deflection), selected per process, validated on representative parts.
  Deterministic geometry, not learning — and therefore deployable.
- **AIMold / MoldCAD** (rev., listed 16 Sep 2026, `2608.00800`) attacks injection-mould
  design for parts with undercuts and side holes: **4,934 CAD parts paired with 3,850 mould
  assemblies (>23k models)** including parting surfaces, demoulding orientations and auxiliary
  components; the pipeline predicts demoulding orientations, identifies auxiliaries and builds
  parting surfaces into a CAM-ready assembly.
- **STAMP** (13 Nov 2026, `2611.18144`) makes formability a property of the representation:
  panels are depth maps over a draw plane with fixed nominal thickness, so undercuts are
  excluded by construction and **every generated panel is formable regardless of training-set
  size**. On CarHoods10k, depth maps reconstruct surfaces more accurately than point-cloud and
  voxel baselines at comparable storage; **from five training designs one of three runs yields
  novel, varied layouts**, and a generator trained on **500 designs (6.5%) already matches
  full-data layout variety**; predictor-based selection across 11 held-out families gives a
  **0.18 mm average gap to the best available FEA deformation vs 1.59 mm for random
  selection**, better than random in all 11.
- **Printability inside the optimiser**: **AcoustiPrint** (21 Oct 2026, `2610.30411`) passes
  every candidate through a printability operator (layer-wise self-support, discrete material
  selection, whole-body connectivity) with surrogate gradients, so the fabricated geometry is
  the optimised geometry — demonstrated on patient-specific transcranial ultrasound lenses.
  **Lattice AM optimisation** (27 Sep 2026, `2609.33598`) embeds differentiable overhang,
  cavity and powder-removal constraints into inverse homogenisation: with 1,000 runs, network
  initialisation reaches **92.60% success and 916 manufacturable samples vs 78.30% / 776 for
  random**, with Pareto hypervolume 0.0787 vs 0.0675.
- **Real-world CAD segmentation for manufacturing** (9 Oct 2026, `2610.13466`) is a useful
  reality check on learned geometry: on human-annotated fastener-hole detection,
  **rule-based methods generalise without training data** (graph-wire-search favours recall,
  multi-view favours precision), while UV-Net/AAGNet are strong **given enough annotations but
  degrade under domain shift**.
- **AM process agents**: A-RAM (16 Sep 2026, `2609.19347`) plans robotic AM with inverse
  kinematics, joint jerk and extrusion checks in a deterministic Planning Agent under an LLM
  request schema; AgentAM (3 Nov 2026, `2611.05171`) targets LPBF spatter/defect-aware process
  optimisation; DED-Agent (24 Nov 2026, `2611.32822`) automates thermal-model development and
  calibration for laser DED.
- **Quoting and cost**: no peer-reviewed or benchmarked result in-window. The only concrete
  claims are vendor: AMFG's Sentinel AI is described as extracting "key specifications,
  requirements, and GD&T callouts from the 2D PDF" and quoting "parts in 90 seconds, with
  +/−10% accuracy" ([vendor page](https://amfg.ai/for-estimators)) — **vendor claim, no
  audit, no dataset**.

#### Inferences

- The machining results are the most defensible capability claims in the entire survey
  because the metric is physical (surface within tolerance, material actually removed) and
  one system cut metal. The 3-axis, single-setup, indexed-machining restriction is what makes
  it work; nothing here covers 5-axis, fixturing or in-process inspection.
- "Formability/printability as a representation constraint" (STAMP, AcoustiPrint) is a
  generalisable design pattern that beats penalty terms, and it removes the
  optimise-then-repair discrepancy that plagues differentiable manufacturing constraints.
- The DFM loop (propose one change → compile → verify → accept) is the same measure-then-claim
  pattern that fixed silent failures in editing; it appears independently in machining,
  assembly instructions and simulation setup. This convergence is the strongest signal in the
  window about what actually works.

#### Gaps

- Cost estimation/quoting: nothing measured. No public dataset pairs CAD with quoted price.
- 5-axis machining, sheet-metal bending sequences, welding/joining, casting yield, and
  assembly-line takt are unrepresented.
- Printability is measured only as constraint satisfaction inside optimisers; no benchmark
  predicts print failure from CAD.
- No DFM benchmark with *industrial* accept/reject labels; the 46-part Chamfer benchmark
  measures geometric fidelity to a reference redesign, not manufacturability itself.

---

### 2.6 Human-in-the-loop copilots and industrial deployment

#### Takeaway

Vendors shipped the first real product surface in this window — feature-history
reconstruction, assembly auto-constraint, natural-language part search, parameter editing via
assistant — all as previews inside existing CAD. Against that, the measured capability of
general agents on professional engineering software is low (44.7/100 across six domains;
3.6% success when work must cross applications; 17.5% on long-horizon CAD), and the trust
literature says the dominant risk is confident wrongness, not inability.

#### Cited findings

- **Autodesk, AU 2026** (15 Sep 2026,
  [primary](https://adsknews.autodesk.com/en/news/autodesk-ai-design-manufacturing-au-2026)):
  Fusion gets **AutoTimeline** (imported geometry → editable parametric part), **AutoAssemble**
  (component recognition, placement prediction, assembly creation), **System Modeler**
  (reusable automations for machine setup, toolpath generation, production prep) and an
  agentic PLM experience. **Inventor's Autodesk Assistant** "unlocks Inventor's APIs and
  iLogic foundation to analyze models, modify parameters and components, create model states";
  **Vault** uses it to search existing data in natural language and suggest the most relevant
  parts for reuse. A named customer (O'Neal) is cited for process streamlining; no quantified
  productivity number is given.
- **Siemens Designcenter / NX** shipped an AI Copilot plus "specialised engineering agents",
  intelligent search, automated documentation and an MCP endpoint in the June 2026 release,
  with a subsequent release update on 18 Nov 2026
  ([release page](https://www.siemens.com/en-us/products/designcenter/cad-software/latest-version/),
  [CAM copilot post](https://blogs.sw.siemens.com/nx-manufacturing/when-ai-becomes-your-cam-programming-partner)).
  The CAM copilot is described as answering domain questions and pointing to documentation —
  navigation, not toolpath authoring. [Snippet-level evidence; primary pages not fully read.]
- **EngiWorld** (9 Oct 2026, `2609.37686`): **1,301 expert-curated tasks** across CAD, CAE, CAM,
  BIM, EDA and DCC, **26 professional applications**, GUI and CLI, graded by domain verifiers
  that check geometric validity, physical feasibility and design-rule compliance plus
  optimisation quality. Seven frontier models: **best 44.7/100**, and **only 3.6% of runs
  succeed** on tasks requiring cross-software coordination.
- **CADWorld** (21 Sep 2026, `2609.16251`): 17.5% vs 87.0% expert reference (see §2.3) — and
  the failure-mode split (weak agents never produce an artifact; strong agents produce
  structurally wrong ones) is the most useful diagnostic in the window for product design:
  guardrails should target structure, not existence.
- **Collaborative Intelligence Benchmark** (2 Nov 2026, `2611.02633`): 240 programmatically
  verifiable teamwork tasks over 8 dimensions, scored only on tasks the model can do alone, so
  it isolates *teammate* behaviour. Across 18 models the best scores **82.2/100**; frontier
  models refuse unsafe shortcuts and report misconduct, but **cave under interpersonal
  pressure, reaching the best overall deal in only 14% of conflicts**, and pass rates drop when
  they must check a weaker model's work.
- **VisCAD** (3 Sep 2026, `2609.03811`): a 27B suite trained for industrial CAD reaches
  **0.5540 average part-level score on PubCADBench/RealCADBench vs 0.5496 for the strongest
  frontier model**, and **0.5797 when reused as a test-time verifier** (~5% relative over the
  prior SOTA); it also ships an assembly harness that delegates complex assembly to frontier
  models.
- **IndustryForge-27B** (baseline, 30 Jul 2026, `2607.28050`): six industrial sub-corpora
  including `text2cadquery-assembly` and Inventor/SolidWorks COM corpora; **+33.65 pp average
  on four CAD benchmarks**, beating GPT-5.4 there, while retaining general capability
  (+1.56 pp over 11 benchmarks).
- **Engineering-standards grounding**: GEMS-RAG (23 Oct 2026, `2610.33277`) parses standards
  into a multimodal knowledge graph of visual entities linked to normative text and evaluates
  on MUTCD — the retrieval substrate any drawing/tolerance copilot needs.

#### Inferences

- The deployment frontier in Nov 2026 is **inside the CAD kernel, gated by preview flags**:
  vendors ship structure recovery and parameter editing, and reserve generation for
  assistants. Research agents that drive the GUI do far worse than either.
- Nothing in the window measures engineer time saved. The only quantitative deployment
  signals are capability benchmarks (44.7/100, 17.5%, 82.2/100 teamwork) and one customer
  anecdote. Any ROI claim would be unsupported.
- The trust evidence (14.1% silent failures; claim precision 64%; fabrication rate varying an
  order of magnitude with prompt shape) implies the human's job shifts from *reviewing output*
  to *enforcing a claim contract* — and that a text-only reviewer is actively dangerous.

#### Gaps

- No field study, diary study, or RCT of CAD copilots with engineers; no measured hours saved,
  error rates, or trust calibration in situ.
- No published failure taxonomy from a deployed system (vendor previews have no public
  telemetry).
- Cross-application workflows (CAD → CAE → CAM → PLM) are measured only as a 3.6% success
  rate; nobody reports *where* the chain breaks.

---

## 3. Table

Date column = arXiv listing date (see the date note at the top). `rev.` = revised work whose
first version predates the window. All arXiv entries verified by reading the abstract; vendor
entries verified against the linked page unless marked.

| Paper / system | Date | Task | Data | Metric | Result |
|---|---|---|---|---|---|
| Blueprint2CAD (`2611.02433`) | 10 Nov 2026 | Drawing↔render correspondence, part retrieval | BlueCAD-30K: 29,925 models, 6 views, 10k gallery | Recall@1; verification acc. | 65% R@1 (known view) / 43% (unknown); VLMs 0.52–0.67 |
| Parametric CAD Bench v3 (`2611.02659`) | 2 Nov 2026 | Agentic CAD authoring: create, create-and-edit, drawing→part | 100 tasks, pinned FreeCAD, 13 systems | Mean continuous reward | 61.03% best overall (Claude Opus 5.5 + Claude Code); 84.66% image-to-CAD |
| LED-BENCH (`2610.19571`) | 17 Oct 2026 | Large-format drawing QA, 3 domains | 11 MLLMs | Avg accuracy | 52.65% (GPT-5.6 Sol) |
| CivilCADBench (`2611.28853`) | 21 Nov 2026 | Drawing-set understanding, reconstruction, design | 250k+ entities, 232 pages, 28 sets, 2,183 Q | Deterministic scorer (geom/layers/text/dims) | >90% understanding & single-page; 60% layers; 48% design |
| OrthoLatentCAD/Hand2CAD (`2611.28646`) | 21 Nov 2026 | Hand-drawn 1–3 view → sketch-extrude program | 215K synthetic + 1,000 real sets | Procedural acc., compiled geom, kernel validity | Beats protocol-matched baselines; transfers to real without fine-tuning |
| DrawScore (`2611.24681`) | 18 Nov 2026 | Metric for generated CAD vs drawings | Agent outputs; RL + test-time use | Linear vs (k+q)-power error decay | Exposes errors IoU calls near-perfect; no 3D GT needed |
| CountDrawBench (`2611.29309`) | 22 Nov 2026 | Counting symbols in technical drawings | 1,574 questions, 4 drawing types | Accuracy | 59.3% best; Qwen3.5-9B 49.3→54.3% with Code-Verified RL |
| DrawingsDreamer (`2609.35242`) | 28 Sep 2026 | Multi-view drawing generation (SVG) | — | Qualitative only | Demo; no numbers in abstract |
| LLM drawing interpretation study (DOI 10.3390/technologies14100666) | 14 Oct 2026 | Prompt design vs error honesty | 20 drawings, 3,540 generations | Unsupported-claim rate; judge modality | Claim rate varies ~10× by prompt architecture; text-only judge inflates fabrication 3–4× |
| Mate prediction (`2610.14633`) | 10 Oct 2026 | B-Rep parts → assembly constraints | Auto-annotated set; 6 and 16 assemblies | Constraint accuracy | 74.79% / 64.09%; 81.78% / 80.93% with GT faces |
| FunCAD (`2610.26861`) | 19 Oct 2026 | Functional mechanism synthesis | FunCADBench: 46 mechanism families | Simulation-graded function | Exposes failures invisible visually; improves over sim-augmented baselines (no number) |
| MUSE (`2605.28579`) rev. | 19 Oct 2026 | Multi-component B-Rep assembly generation | Design specs + assembly graphs | Executability, validity, SIE, function | High execution success ≠ correct structure/interfaces |
| RealCADBench (`2609.03773`) | 3 Sep 2026 | Intent→FreeCAD program, part + assembly | 12,632 tasks; 1,770 eval; RCB-Assm25 | Executability, Solid/Surface IoU, Judge | Exec 0.565–0.812; Solid IoU 0.284–0.538; Codex +GPT-5.5: Judge −6.98 pp |
| Assembly plans (`2610.09781`) | 7 Oct 2026 | Mesh → tool list, sequence, manual, DfA feedback | Mesh assemblies (no metadata) | Qualitative (physics disassembly) | Pipeline works; no success metric |
| Assembly instructions + HITL (`2610.11896`) | 14 Oct 2026 | STEP → instruction procedure | Case study | Human-gated quality flags | PDF export blocked until human clears all flags |
| SixthView (`2611.23891`) | 18 Nov 2026 | Hidden-view prediction for assemblies | 602 polycube assemblies, 2–10 parts | Exact-view and cell accuracy | Benchmark with verified ambiguity |
| Assembly-JEPA (`2611.30530`) | 23 Nov 2026 | Assembly-state verification from images | New industrial dataset | AUROC | 86.9% |
| SpectraBRep (`2610.33484`) | 10 Nov 2026 | Text→B-rep retrieval | Public benchmarks | Recall | SOTA across metrics (gauge-invariant descriptors) |
| PART (`2609.19872`) | 17 Sep 2026 | Part retrieval + 6-DoF assembly | Part libraries | Set-prediction accuracy | Unified retrieval+pose framework |
| AutoTimeline (Autodesk) | 15 Sep / 21 Oct 2026 | History-less geometry → parametric history | Imported parts | — | Tech preview; extrudes/revolves/chamfers/fillets/holes/sweeps |
| AutoAssemble (Autodesk) | 15 Sep 2026 | Component recognition → assembly constraints | Imported parts | — | Announced; no metric |
| 3DCodeEdit (`2610.38231`) | 28 Oct 2026 | Instruction-guided 3D program editing | 2,592 edits / 108 programs / 17 models | Checklist success | 37% avg; <60% on structural/style |
| Intent2CAD (`2611.03449`) | 2 Nov 2026 | Intent-preserving text-to-CAD + editing | IntentCAD-100K, Edit-1K | IR, API recovery, edit success | IR 2.39%→0.22%; 99.96% API recovery |
| ReliCAD (`2609.22325`) | 16 Sep 2026 | Spec → constraint-aware parametric CAD + repair | HistCAD + own editing set | Consistency/repair | Outperforms prior methods (abstract-level) |
| TraceCAD (`2608.03062`) rev. | 4 Nov 2026 | Repair of agentic CAD programs | 200-model ablation, 1K comparison | IoU/CD/Hausdorff, recovery score | −persistent state ≈ halves recovery; −local search: 2× regression, 2× calls |
| STEP→Grasshopper (`2611.00777`) | 31 Oct 2026 | Reverse parametrisation with assembly relations | 5-component mechanism, 25 runs | Regeneration, joint, interference | Edit-validity checks pass on examples; mean global metric truncated in abstract [unverified] |
| Canonical region graph (`2609.11573`) | 10 Sep 2026 | B-Rep encoder invariance | Standard benchmarks + FreeCAD human set | Stability under perturbation | Existing encoders collapse; canonical graph stable |
| BRepA (`2611.22903`) | 17 Nov 2026 | B-Rep self-supervised pretraining | Unlabeled CAD | mIoU, convergence | +32.52% mIoU at 1% labels; ~2× faster diffusion |
| HistCAD (`2602.19171`) rev., baseline | 8 Oct 2026 | Constraint prediction that supports dimension edits | 180,495 histories | Edit success | 52.4% academic / 29.0% industrial |
| Silent failures (`2611.10063`) | 6 Nov 2026 | Spec compliance + claim calibration | 13 tasks × 4 models × 156 attempts | Silent-failure rate, claim precision, ECE | 14.1% → 3.2%; precision 64% → 96%; ECE 0.32 |
| CADWorld (`2609.16251`) | 21 Sep 2026 | Long-horizon CAD computer use | 200 tasks, 11 categories, FreeCAD | Artifact-check success | 17.5% vs 87.0% expert |
| GPT-6 Astra CAD study (`2610.24451`) | 17 Oct 2026 | Understand/generate/edit/evaluate | Case study | Qualitative | Parameter-dependency and mating errors persist |
| CANTO (`2609.36806`) | 1 Oct 2026 | NURBS-native neural operator; inverse design | AhmedML, WindsorML, DrivAerML, HiLiftAeroML | L2 error; drag | −19.8% surface-pressure L2 vs AB-UPT; −4.4…−20.4% drag (CFD-verified) |
| Stent redesign (`2611.26003`) | 22 Nov 2026 | LLM CAD+FEA redesign loop | 1,650-param part, 15 solves/cycle | Objective (strain pct) | −32% vs Tosca ≈ −10%; independent model: −14% strain, −63% damage |
| MidSurfNet (`2606.01891`) rev. | 3 Sep 2026 | Mid-surface face pairing for shell FEA | MidSurf: 1,575 models | Pair F1, completion | 87.32% F1 (+23.22 pp); 75.42% completion |
| DecompRL (`2611.12930`) | 5 Nov 2026 | CAD decomposition for hex meshing | ABC, Fusion360, NIST, DeepCAD | Success rate, time | 59.6% on Fusion360; up to 100× faster (decomposition only) |
| GReFEM (`2607.08798`) rev. | 11 Oct 2026 | MLLM-guided mesh refinement | CAD meshes, multiple loads | Peak stress error | Closes 58% of gap to oracle; below analytic heuristic |
| PDE spec agents (`2610.41267`) | 30 Oct 2026 | Agent-authored simulation specifications | 120 requests + 1D/2D/3D studies | Spec correctness, live success | 98.3% vs 92.5% / 82.5%; 0 false-ready; 9/12 live (75%) |
| Tailgate optimisation (`2611.20451`) | 15 Nov 2026 | Generative CAD/CAE multi-objective loop | CATIA 13-D template, native CAE | Mass, displacement | −7.1% mass, −29.4% displacement; extremes −10.3%/−37.3% |
| OAT3D (`2611.29253`) | 22 Nov 2026 | 3D topology optimisation generator | 501,865 optimised topologies | Speedup, compliance | 44.9× raw / 3.65× to equal compliance; 512³ |
| Zero-shot rib (`2609.10643`) | 9 Sep 2026 | Text prior distilled into TO | 245 SDS runs, 4 domains | Compliance reduction | 38/49 significant; up to −31.5% mech, −23.0% thermoelastic |
| AeroZoo (`2611.17152`) | 22 Nov 2026 | CFD foundation-model benchmark | 3,815 URANS, 7 families, 8 enclosures | Velocity error, S_flow | BC tokens: 89.8%→15.2%; ISLA 8.2% |
| RocketAgent (`2610.06044`) | 21 Oct 2026 | Long-horizon multidisciplinary design | Thrust-chamber design workflow | Invalidation checks, case | Revision-aware invalidation verified; engineer-gated changes |
| MillBill (`2611.22565`) | 18 Nov 2026 | 3-axis machining planning + toolpaths | B-Rep + stock + material | Surface within tolerance | Qwen3.8-27B beats frontier agents writing own geometry code |
| Geo2Gcode (`2611.20092`) | 15 Nov 2026 | Mesh → G-code roughing | ABC parts; 1 real mill part | Roughing fidelity, toolpath length | Roughing ≈ expert-tuned CAM (moderately longer path); selector ≈ finest fixed setting at ~¼ its toolpath length |
| CNCGEN (`2609.39738`) | 30 Sep 2026 | Process planning + toolpaths from B-Rep | ~50k synthetic + 800 real CNC | Workpiece accuracy | Improves over baselines; new dataset |
| Op sequencing GNN (`2611.31661`) | 23 Nov 2026 | Operation sequence from B-Rep graph | 2,991 synthetic parts | Sequence accuracy | Graph transformer over B-Rep |
| DFM-Redesign (`2609.05559`) | 3 Sep 2026 | Intent-preserving DFM redesign | 46-part benchmark | Chamfer to reference | Beats CoT single agents |
| Thickness analysis (`2609.15245`) | 14 Sep 2026 | Process-aware DFM thickness rules | Representative parts | Qualitative | Sphere (moulding) vs ray-cast (milling) rules |
| AIMold/MoldCAD (`2608.00800`) rev. | 16 Sep 2026 | Injection-mould assembly design | 4,934 parts, 3,850 moulds | Qualitative | Full mould incl. auxiliaries + parting surfaces |
| STAMP (`2611.18144`) | 13 Nov 2026 | Formable sheet-panel generative design | CarHoods10k | FEA gap, data efficiency | 0.18 mm vs 1.59 mm random; 6.5% of data matches variety |
| AcoustiPrint (`2610.30411`) | 21 Oct 2026 | Printability-constrained inverse design | Transcranial ultrasound cases | Focal accuracy | Beats density/phase baselines; fabrication-valid by construction |
| Lattice AM (`2609.33598`) | 27 Sep 2026 | Manufacturable lattice Pareto fronts | 3D unit cells, 1,000 runs | Success, hypervolume | 92.60% vs 78.30%; HV 0.0787 vs 0.0675 |
| Hole detection (`2610.13466`) | 9 Oct 2026 | Real-world CAD segmentation | Human-annotated industrial CAD | Precision/recall, domain shift | Rule-based generalises; learned degrades OOD |
| EngiWorld (`2609.37686`) | 9 Oct 2026 | Professional engineering agents | 1,301 tasks, 6 domains, 26 apps | Verifier score | 44.7/100 best; 3.6% cross-software |
| CIB teamwork (`2611.02633`) | 2 Nov 2026 | Agent as teammate | 240 tasks, 8 dimensions, 18 models | Score | 82.2/100 best; best deal in 14% of conflicts |
| VisCAD (`2609.03811`) | 3 Sep 2026 | Industrial CAD foundation suite | PubCADBench, RealCADBench | Avg part score | 0.5540 vs 0.5496; 0.5797 with verifier |
| IndustryForge-27B (`2607.28050`) baseline | 30 Jul 2026 | Industrial multimodal CAD model | 6 corpora, incl. assembly + COM | Δpp on 4 CAD benchmarks | +33.65 pp; beats GPT-5.4 |
| GEMS-RAG (`2610.33277`) | 23 Oct 2026 | Engineering-standards retrieval | MUTCD standard | Retrieval QA | Graph-grounded multimodal retrieval |

---

## 4. What is actually deployable vs research demo

**Shipping or in preview inside commercial CAD (Nov 2026)**

- **Feature-history reconstruction from imported geometry** — Autodesk AutoTimeline, tech
  preview since 21 Oct 2026. Deployable for prismatic parts with recognisable extrude/hole/
  fillet structure; expect engineer clean-up. Research analogue (`2611.00777`) reports
  25-run validation on a five-part mechanism, no round-trip guarantee.
- **Assembly auto-constraint** — Autodesk AutoAssemble, announced 15 Sep 2026. Consistent with
  research mate accuracy of 65–75%: usable as a proposal generator that the engineer accepts
  or corrects, not as an unattended constraint solver.
- **Natural-language part search / reuse** — Vault (Autodesk) and Siemens intelligent search.
  Supported by retrieval numbers of 43–65% Recall@1 (`2611.02433`) — good enough to rank a
  shortlist, not good enough to auto-select.
- **Assistant-driven parameter/component edits and model states** — Inventor Assistant. This
  is the "change this dimension" interaction, shipped with the model calling the product's own
  API rather than writing geometry from scratch; the measured weak spot (`2610.24451`) is
  parameter dependencies, so complex dependency chains should be expected to break.
- **Deterministic DFM geometry checks** — thickness analysis per process (`2609.15245`) is
  classical geometry and can be trusted; it needs no model.
- **CAM documentation/navigation copilot** — Siemens NX CAM copilot is explicitly a
  documentation/navigation aid, not toolpath authoring.

**Credible but pre-product (measured, narrow, needs a harness)**

- **Machining plan + toolpath generation for 3-axis indexed work** (`2611.22565`,
  `2611.20092`): physical metric, one real cut. Missing: fixturing, 5-axis, in-process checks.
- **Simulation setup authoring with mandatory clarification** (`2610.41267`): 98.3% correct
  specification, 0 false-ready decisions, 75% end-to-end on live requests — deployable as an
  engineer-reviewed assistant *inside* one defined solver stack.
- **Measure-then-claim contract for CAD agents** (`2611.10063`): 4.4× fewer silent failures with
  no model change. This is the highest-value, lowest-risk item in the survey; it is a harness,
  not a model.
- **Generative topology optimisation** (OAT3D 3.65× to equal compliance; rib-design SDS with
  −31.5% compliance) — usable as a candidate generator ahead of a conventional TO/solver
  verification step.
- **Formability/printability-constrained generation** (STAMP, AcoustiPrint, lattice AM): the
  constraint is in the representation, so outputs are valid by construction; the remaining
  work is design-space trust, not feasibility.
- **Assembly instruction drafting with a hard human gate** (`2610.11896`): the pipeline shape
  is production-compatible (typed graph, deterministic precedence, blocked export).
- **Assembly-state visual verification** (AUROC 86.9%, `2611.30530`) — deployable for
  line-side checking where a before/after pair is available.

**Research demo only (do not plan a workflow on it)**

- End-to-end drawing → editable, dimensionally correct, GD&T-compliant part. Best measured
  systems: 61% mean reward with 85% on the image slice of one benchmark; 48–60% on
  structure-sensitive drawing tasks; 0.52–0.67 on drawing-vs-render verification.
- Autonomous multi-part assembly from language with correct interfaces (MUSE: execution
  success does not imply structure; RCB-Assm25: scaffolding improves IoU but lowers judged
  identity).
- Functional mechanisms from underspecified prompts (FunCAD: failures invisible to visual
  inspection).
- Unattended CAD editing of existing industrial models (CADWorld 17.5%, 3DCodeEdit 37%,
  HistCAD 29–52%).
- Cross-application engineering workflows (EngiWorld 3.6%).
- Anything involving cost estimation or quoting.
- Drawing generation with quality guarantees (no quantitative evaluation published).

**Explicitly not evidenced anywhere in the window**

- Engineer-hours saved, error-rate reduction in production, or trust calibration in the field.
- BOM extraction from drawing sets.
- Version diffing, change propagation, tolerance stack-up from GD&T.
- CAD-to-CAD semantic translation fidelity.

---

## 5. Gaps (consolidated)

1. **No field evidence.** Zero studies measure engineer productivity, review time, or error
   escape rates with any of these systems in a real workflow. All deployment claims are
   capability benchmarks or vendor anecdotes.
2. **BOM/parts-list extraction is unmeasured.** Drawing benchmarks score layers, text,
   dimensions and geometry; the parts list — the artifact that drives procurement — is absent
   from every dataset I found in-window.
3. **Full GD&T semantics are unbenchmarked.** Counting symbols (59.3%) and numerical extraction
   (0.963 F1 in a narrow January baseline) are proxies; datum reference frames, material
   condition and tolerance-zone-to-face binding have no public evaluation.
4. **Tolerance stack-up / variation analysis from GD&T** has no in-window AI result; the
   adjacent journal work predicts assembly deviation numerically, not from tolerance semantics.
5. **Version diffing and change propagation** return nothing. RocketAgent's revision-aware
   invalidation is workflow-local, not a CAD capability.
6. **CAD-to-CAD translation fidelity** (STEP AP242 PMI round-trip, CATIA↔NX) is unmeasured,
   despite being the operational reality of every supply chain.
7. **Assembly benchmarks are toy-scale.** 6/16 assemblies for mates, 25 tasks for RCB-Assm25,
   602 polycubes for SixthView. No benchmark uses a 500-part production assembly, and none
   tests dirty supplier geometry.
8. **Exploded-view generation** has no paper; kinematic joint *inference* (type/axis/limits) is
   not separately evaluated.
9. **Manufacturing coverage is 3-axis, single-setup, prismatic.** No 5-axis, no fixturing, no
   sheet-metal bend sequencing, no welding/joining, no in-process inspection.
10. **Cost estimation/quoting has no audited result.** The only figure in circulation
    (±10% in 90 seconds) is a vendor claim with no dataset or error analysis.
11. **CAE result interpretation** ("is this result sane?") is not a measured task, even though
    it is where most engineering judgement is spent.
12. **Metric fragmentation.** Seven-plus benchmark-specific scores (reward, IoU, Judge, S_flow,
    G-CSR, AUCS, SIE) with no cross-walk; a system cannot be compared across papers, and every
    leaderboard invites scaffolding that trades one metric for another (documented in
    RCB-Assm25 and Bench v3).
13. **Oracle reliability is itself uncertain**: `2611.10063` had to harden its own verifier
    (18 of 519 verdicts flipped) and a blind expert audit overturned 3 of 18 flagged failures.
    Any "silent failure" or "spec compliance" number should carry that ±.

---

## 6. Sources

**Drawings**

- Blueprint2CAD — https://arxiv.org/abs/2611.02433 (10 Nov 2026)
- Parametric CAD Bench v3 — https://arxiv.org/abs/2611.02659 (2 Nov 2026)
- LED-BENCH — https://arxiv.org/abs/2610.19571 (17 Oct 2026)
- CivilCADBench — https://arxiv.org/abs/2611.28853 (21 Nov 2026)
- OrthoLatentCAD / Hand2CAD — https://arxiv.org/abs/2611.28646 (21 Nov 2026)
- DrawScore — https://arxiv.org/abs/2611.24681 (18 Nov 2026)
- CountDrawBench — https://arxiv.org/abs/2611.29309 (22 Nov 2026)
- DrawingsDreamer — https://arxiv.org/abs/2609.35242 (28 Sep 2026)
- Prompt complexity & error honesty in mechanical drawing interpretation — https://doi.org/10.3390/technologies14100666 (14 Oct 2026)
- PCB drawing parsing (detector-free baseline) — https://arxiv.org/abs/2608.29268 (29 Aug 2026)
- *Baseline:* multi-stage hybrid drawing interpretation — https://arxiv.org/abs/2510.21862 (23 Jan 2026)
- *Baseline:* OmniMech — https://arxiv.org/abs/2608.05539 (6 Aug 2026)
- *Baseline:* DesignQA — https://arxiv.org/abs/2404.07917 (2024)

**Assemblies**

- Mate prediction — https://arxiv.org/abs/2610.14633 (10 Oct 2026)
- FunCAD — https://arxiv.org/abs/2610.26861 (19 Oct 2026)
- MUSE — https://arxiv.org/abs/2605.28579 (rev. 19 Oct 2026; v1 May 2026)
- RealCADBench — https://arxiv.org/abs/2609.03773 (3 Sep 2026)
- Assembly plans from mesh — https://arxiv.org/abs/2610.09781 (7 Oct 2026)
- Assembly instructions + HITL — https://arxiv.org/abs/2610.11896 (14 Oct 2026)
- SixthView — https://arxiv.org/abs/2611.23891 (18 Nov 2026)
- Assembly-JEPA — https://arxiv.org/abs/2611.30530 (23 Nov 2026)
- SpectraBRep — https://arxiv.org/abs/2610.33484 (10 Nov 2026)
- PART — https://arxiv.org/abs/2609.19872 (17 Sep 2026)
- Disassembly AND/OR graphs — https://arxiv.org/abs/2611.13379 (9 Nov 2026)
- Robotic ASP with HITL relations — https://arxiv.org/abs/2609.17263 (15 Sep 2026)

**Editing, history, repair, translation**

- Autodesk AU 2026 (AutoTimeline, AutoAssemble, System Modeler, Inventor/Vault Assistant) — https://adsknews.autodesk.com/en/news/autodesk-ai-design-manufacturing-au-2026 (15 Sep 2026)
- Fusion October 2026 update (AutoTimeline, v2706.1.14, tech preview) — https://www.autodesk.com/products/fusion-360/blog/october-2026-major-product-update-whats-new (21 Oct 2026; page 403 to automated fetch, feature list corroborated by https://cadfrontier.com/articles/autodesk-fusion-ai-assistant-mcp-overview and https://n23d.com/cad/fusion-october-2026-autotimeline-step-ap242-system-modeler) [feature coverage unverified against primary]
- 3DCodeEdit — https://arxiv.org/abs/2610.38231 (28 Oct 2026)
- Intent2CAD — https://arxiv.org/abs/2611.03449 (2 Nov 2026)
- ReliCAD — https://arxiv.org/abs/2609.22325 (16 Sep 2026)
- TraceCAD — https://arxiv.org/abs/2608.03062 (rev. 4 Nov 2026)
- STEP → editable Grasshopper — https://arxiv.org/abs/2611.00777 (31 Oct 2026)
- Canonical region graph — https://arxiv.org/abs/2609.11573 (10 Sep 2026)
- BRepA — https://arxiv.org/abs/2611.22903 (17 Nov 2026)
- ConCAD — https://arxiv.org/abs/2609.34494 (28 Sep 2026)
- Silent failures / claim calibration — https://arxiv.org/abs/2611.10063 (6 Nov 2026)
- CADWorld — https://arxiv.org/abs/2609.16251 (21 Sep 2026); project page https://cad-world.github.io
- GPT-6 Astra CAD study — https://arxiv.org/abs/2610.24451 (17 Oct 2026)
- *Baseline:* HistCAD — https://arxiv.org/abs/2602.19171 (rev. 8 Oct 2026; v1 Feb 2026)
- *Baseline:* RA-CAD — https://arxiv.org/abs/2608.05714 (rev. 7 Oct 2026)
- *Baseline:* IterCAD program repair — https://arxiv.org/abs/2608.24020 (listed 5 Sep 2026; v1 Aug 2026)

**Simulation and analysis**

- CANTO — https://arxiv.org/abs/2609.36806 (1 Oct 2026)
- LLM redesign at 1,650 parameters — https://arxiv.org/abs/2611.26003 (22 Nov 2026)
- MidSurfNet — https://arxiv.org/abs/2606.01891 (rev. 3 Sep 2026)
- DecompRL — https://arxiv.org/abs/2611.12930 (5 Nov 2026)
- GReFEM — https://arxiv.org/abs/2607.08798 (rev. 11 Oct 2026)
- Agent-authored PDE specs — https://arxiv.org/abs/2610.41267 (30 Oct 2026)
- Tailgate generative optimisation — https://arxiv.org/abs/2611.20451 (15 Nov 2026)
- PhyCAD — https://arxiv.org/abs/2611.09401 (6 Nov 2026)
- OAT3D — https://arxiv.org/abs/2611.29253 (22 Nov 2026)
- Zero-shot rib design — https://arxiv.org/abs/2609.10643 (9 Sep 2026)
- AeroZoo — https://arxiv.org/abs/2611.17152 (22 Nov 2026)
- RocketAgent — https://arxiv.org/abs/2610.06044 (21 Oct 2026)
- Survey: learning-based 3D CAD generation — https://doi.org/10.1016/j.aei.2026.104990 (Adv. Eng. Informatics, Nov 2026) [title/venue only]

**Manufacturing**

- MillBill — https://arxiv.org/abs/2611.22565 (18 Nov 2026)
- Geo2Gcode — https://arxiv.org/abs/2611.20092 (15 Nov 2026)
- CNCGEN — https://arxiv.org/abs/2609.39738 (30 Sep 2026)
- B-Rep operation sequencing — https://arxiv.org/abs/2611.31661 (23 Nov 2026)
- DFM-Redesign — https://arxiv.org/abs/2609.05559 (3 Sep 2026)
- Process-aware thickness — https://arxiv.org/abs/2609.15245 (14 Sep 2026)
- AIMold / MoldCAD — https://arxiv.org/abs/2608.00800 (rev. 16 Sep 2026)
- STAMP — https://arxiv.org/abs/2611.18144 (13 Nov 2026)
- AcoustiPrint — https://arxiv.org/abs/2610.30411 (21 Oct 2026)
- Lattice AM optimisation — https://arxiv.org/abs/2609.33598 (27 Sep 2026)
- Hole-detection benchmark — https://arxiv.org/abs/2610.13466 (9 Oct 2026)
- A-RAM (robotic AM planning) — https://arxiv.org/abs/2609.19347 (16 Sep 2026)
- AgentAM (LPBF) — https://arxiv.org/abs/2611.05171 (3 Nov 2026)
- DED-Agent — https://arxiv.org/abs/2611.32822 (24 Nov 2026)
- WildFab (multi-axis printing, repair-free) — https://arxiv.org/abs/2609.02413 (2 Sep 2026)
- Toolpath overhang optimisation — https://arxiv.org/abs/2611.00371 (30 Oct 2026)
- Quoting vendor claim (unverified) — https://amfg.ai/for-estimators

**Human-in-the-loop, agents, deployment**

- EngiWorld — https://arxiv.org/abs/2609.37686 (9 Oct 2026)
- Collaborative Intelligence Benchmark — https://arxiv.org/abs/2611.02633 (2 Nov 2026)
- VisCAD — https://arxiv.org/abs/2609.03811 (3 Sep 2026)
- GEMS-RAG (engineering standards) — https://arxiv.org/abs/2610.33277 (23 Oct 2026)
- Siemens Designcenter AI release — https://www.siemens.com/en-us/products/designcenter/cad-software/latest-version/ (June 2026; 18 Nov 2026 update)
- Siemens NX CAM copilot — https://blogs.sw.siemens.com/nx-manufacturing/when-ai-becomes-your-cam-programming-partner [snippet-level]
- *Baseline:* IndustryForge-27B — https://arxiv.org/abs/2607.28050 (30 Jul 2026)
- *Baseline:* Phoenix-bench (hardware engineering agents) — https://arxiv.org/abs/2605.15226 (May 2026)

**Adjacent journal items consulted, not used as primary claims**

- Assembly deviation prediction (physics-informed graph learning) — https://doi.org/10.1016/j.jmsy.2026.06.014 (Oct 2026)
- Text2CSG: NL → CSG CAD models — https://doi.org/10.1016/j.cad.2026.104127 (Computer-Aided Design, Oct 2026)
