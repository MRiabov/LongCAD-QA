# New Benchmarks, Datasets and Evaluation Methodology for AI on CAD (25 Aug – 25 Nov 2026)

Scope: work first posted to arXiv between 2026-08-25 and 2026-11-25 inclusive. Earlier
benchmarks (MUSE, CADBench, BenchCAD, Text2CAD-Bench, ComCADBench, OmniMech, CADENA-Bench)
appear only as labelled baselines. Every claim carries an arXiv ID or URL and a date.

## 1. Summary (≈150 words)

The window's defining shift is from "does it produce a shape?" to "is the artifact
engineering-correct, and can we prove it?". New releases cluster in three places:
industrial/agentic authoring (Parametric CAD Bench v3, RealCADBench, IndustrialCAD-1400,
CADWorld, EngiWorld), engineering-drawing understanding (CivilCADBench, LED-BENCH,
Blueprint2CAD/BlueCAD-30K, Hand2CAD), and verifiable-artifact evaluation (FunCADBench,
S2Bench, CNCGEN, Done Is Not Correct). Scale is modest but provenance is more real:
12,632 industrial intents, 2,183 expert-reviewed drawing questions, 1,301 engineering
tasks, 215K ABC-derived sketch pairs, 1.5M executable programs. The sharpest methodological
contribution is DrawScore's proof that IoU/Chamfer/F-score down-weight local errors
polynomially, plus demonstrated DeepCAD parameter-prior exploitation and B-rep encoder
collapse under re-partitioning. Saturation is uneven: drawing *understanding* is near
saturated (>90%), while design, layer recovery, GUI CAD and multi-software engineering
sit at 17–61%. No survey or contamination audit of CAD evaluation appeared in the window.

## 2. Benchmark and dataset catalogue

### 2.1 In-window releases (25 Aug – 25 Nov 2026)

| Name | Date | Task | Size | Licence | Host | Metrics |
|---|---|---|---|---|---|---|
| **Parametric CAD Bench v3** (2611.02659) | 2026-11-02 | Agentic parametric CAD authoring: text→CAD create, create+edit, engineering-drawing→CAD, in pinned FreeCAD | 100 tasks = 30 create + 30 create-and-edit + 40 drawing reconstruction | [unverified] — not stated in abstract | cadbench.ai (live leaderboard V1–V3); dataset on HF + Harbor (`hub.harborframework.com/datasets/gnucleus-ai/cad-bench/v3`); validator `github.com/gNucleus-AI/freecad-validator` | Mean continuous task reward (geometry similarity + specification consistency); not binary success. Sept 24 2026 snapshot, 13 model-agent systems, best 61.03% (Claude Code + Opus 5.5), image-to-CAD 84.66% |
| **CivilCADBench** (2611.28853) | 2026-11-21 | Civil engineering drawing sets: understanding, reconstruction (print→editable CAD), design | 2,183 expert-reviewed questions; 232 pages; 28 sets; 19 design tasks; >250,000 CAD entities | [unverified] | agenticivil.com/civilcadbench (leaderboard, code, data, sample viewer) | Deterministic scorer vs designers' source files on geometry, layers, text, dimensions. 7 frontier MLLMs: >90% understanding and single-page reconstruction, 60% layer assignment, 48% design |
| **RealCADBench** (2609.03773) | 2026-09-03 (v2 09-04) | Intent→program CAD from real industrial intents; text, 2D drawings, product photos, renders; part and assembly | 12,632 tasks / 19 factory-automation categories; eval slice 1,770 (1,745 part + RCB-Assm25) | [unverified] | arXiv only at time of writing [unverified] | Executability, Solid IoU, Surface IoU, rubric-based visual-semantic VLM Judge. 9 frontier models: executability 0.565–0.812, Solid IoU 0.2841–0.5379, Surface IoU 0.112–0.217. No model leads all four |
| **IndustrialCAD-1400** (2610.24789) | 2026-10-17 | Text→industrial assembly synthesis with components, interfaces, dimensions, service features | 1,400 requests; 400 equipment categories; 40 domains; 250 four-case design families; median 17 named roles and 6 numeric targets per family; 5 stratified panels | [unverified] | arXiv only [unverified] | Reference-free view assessment (front/isometric/top): visible-component, arrangement, interface fulfilment; controlled numeric responsiveness |
| **CADWorld** (2609.16251) | 2026-09-14 | Long-horizon GUI computer use in FreeCAD: sketching, part modeling, assembly, CAM, FEM, measurement, mesh, technical drawing | 200 tasks / 11 workflow categories | [unverified] | cad-world.github.io (page states "This is not a live leaderboard") | Task-specific executable checks on saved FreeCAD artifacts: geometry, parametric structure, constraints, manufacturing state, simulation. 7 agents; best 17.5% vs 87.0% expert reference |
| **EngiWorld** (2609.37686) | 2026-09-29 | Full engineering design loop across CAD, CAE, CAM, BIM, EDA, 3D visualization; GUI + CLI | 1,301 expert-curated tasks; 6 domains; 26 software platforms; 6 task types. Leaderboard reports a 306-task main eval (158 CLI, 148 GUI) | [unverified] | engiworld.github.io (leaderboard, dataset, environment images) | Artifact-centric domain-verifier suite (geometric validity, physical feasibility, rule compliance); continuous specification attainment. Best EngiScore 44.3; 3.6% of multi-software attempts succeed |
| **FunCADBench** (2610.26861) | 2026-10-19 | Functional CAD mechanisms verified by physical simulation (FunCAD-Harness) | 46 mechanism families, multi-step/interdependent operations | [unverified] | arXiv only [unverified] | Candidate-specific physical tests; functional success rate. Shows failures invisible to visual inspection |
| **S2Bench** (2611.28197) | 2026-11-20 | Scene-level Scan-to-BIM as agentic 3D coding | 128 real scenes / 5 domains; 1,028 reconstructions; public + proprietary scans; expert reference models | [unverified] | project page (URL in abstract, not resolved here) [unverified] | Coverage within 5 cm, mIoU, engineering-conformance checks. Best agent 96% coverage @5 cm but only 63% mIoU; ≤38% of scenes pass all engineering checks |
| **Blueprint2CAD / BlueCAD-30K** (2611.02433) | 2026-11-02 | Drawing↔render correspondence: same part or not, across viewpoints | BlueCAD-30K: 29,925 Zero-to-CAD models → 6-viewpoint clean + dimensioned drawings, renders, surface-type metadata; 10,000-model retrieval gallery | Derived from Zero-To-CAD (HF `ADSKAILab/Zero-To-CAD-1m`, Apache-2.0); benchmark licence [unverified] | arXiv; WACV 2027 (LVR) | Recall@1 (up to 65% known viewpoint, 43% unknown); 6 zero-shot VLMs 0.52–0.67 verification accuracy |
| **LED-BENCH** (2610.19571) | 2026-10-14 | Fine-grained understanding and multi-region evidence integration over large-format engineering drawings (mechanical, architectural, transportation) | Size not stated in abstract [unverified] | [unverified] | arXiv only [unverified] | Accuracy. 11 MLLMs (8 proprietary, 3 open); GPT-5.6 Sol 52.65% average |
| **Hand2CAD** (2611.28646) | 2026-11-21 | Freehand 1–3 view orthographic drawing → sketch-extrude CAD program | 215K ABC-derived synthetic pairs + 1,000 real three-view sets by CAD-trained participants | ABC-derived; benchmark licence [unverified] | "will release dataset, code, evaluation scripts" [unverified] | Procedural accuracy, compiled geometry, CAD-kernel validity; real-drawing held-out |
| **MHCAD** (2611.11470) | 2026-11-08 | Standard mechanical part requirements with explicit structure, reference-free STEP/B-rep evaluation | 300 requirements derived from *Machinery's Handbook* | [unverified] | arXiv [unverified] | Structural Yield: 82.7% (MHCAD), 87.2% on external CADPrompt subset |
| **Done Is Not Correct** benchmark (2611.10063) | 2026-11-06 | Semantic correctness of LLM-written parametric CAD under explicit specs; silent-failure and calibration measurement | 13 specification tasks; 4 models from 4 vendors; 156 attempts per architecture; reference solutions + graded attempt corpus | [unverified] (benchmark, harness, per-attempt records, 3D viewer released) | project page + archive (URLs in abstract) [unverified] | Kernel-checked B-rep properties vs published tolerance bands; silent-failure rate; completion-claim precision; ECE. Single-shot: 98% claimed done, 14.1% silently wrong, ECE 0.32; measure-then-claim loop: 3.2% silent, precision 64%→96% |
| **CNCGEN-Dataset** (2609.39738) | 2026-09-30 | Machining process planning + toolpath generation from B-rep, with evolving stock state | ~50k verified synthetic machining flows + 800 held-out real CNC records | [unverified] | arXiv [unverified] | Residual material, overcut, workpiece geometry vs adapted CNC baselines |
| **ARCADE-1.5M** (2609.03799, StepCAD) | 2026-10-01 | Executable CAD programs for mesh→CAD code generation with geometry-guided search | 1.5M programs; sequences >150 counted operations; 12.5M intermediate state-action transitions | [unverified] | ghadinehme.com/stepcad.github.io | IoU, validity; up to 87.2% relative IoU gain over strongest baseline |
| **IntentCAD-100K + IntentCAD-Edit-1K** (2611.03449) | 2026-11-02 | Intent-oriented text→CAD with recoverable semantic features, reusable parameters, parametric relations; zero-shot intent-preserving editing | 100K text–code pairs; 1K edit cases | [unverified] | github.com/JinboYang94/Intent2CAD | Invalid rate 2.39%→0.22%, 99.96% API recovery; relation-aware editing |
| **OpenRealCAD** (2608.30617) | 2026-08-31 | Real-photo image→CAD reconstruction under domain shift | 392 3D-printed objects, four-view photographs + ground-truth command sequences | [unverified] | arXiv [unverified] | Command/parameter accuracy; documents DeepCAD parameter-frequency bias |
| **CC3D Cross-Sections** (2610.33575, CADonatello) | 2026-10-24 | Part-aware parametric reconstruction from real noisy multi-part scans; cross-section→sketch domain adaptation | Size not stated in abstract [unverified] | [unverified] | arXiv [unverified] | Reconstruction quality on real reverse-engineering benchmarks; multi-part decomposition |
| **GERD** (2609.22688, DIP-CAD) | 2026-09-19 | Design-intent-preserving parametric CAD from images; explicit geometry references and sketch constraints | Size not stated in abstract [unverified] | [unverified] | arXiv [unverified] | mIoU static generation (+11.1% on GERD-EVL, +5.6% DeepCAD subset); mIoU under parameter edits (+7.0%, +4.2%) |
| **PhysicsBench** (2608.24056) | 2026-08-25 | Unified leaderboard for generative + predictive engineering models (CAD/CFD/FEA) | 7 tasks; 9 datasets; 66 models; 28 configurations; data scales S–XL | [unverified] | leaderboard.narnia.ai; github.com/Narnialabs/leaderboard | Distributional geometry distances, physical-field/scalar accuracy, field- and shape-validity; BenchRank PageRank over head-to-head dominance graph |
| **EJBench** (2611.21707) | 2026-11-16 | Engineering *judgement* (software-agnostic): match test results to operating points, choose runs before sign-off, rank duties by peak temperature | 3 task families from a conjugate heat transfer battery cold-plate campaign | [unverified] | train/val/test splits, harness, leaderboard released [unverified] | Score vs converged simulation ground truth. 10 frontier models; best GPT-6 Astra 0.71; confidence not discriminative; Qwen3.5-9B LoRA+RL 0.071→0.106 |
| **MKA** (2611.25228) | 2026-11-18 | End-to-end professional knowledge work over visually dense files incl. CAD blueprints; deliverable files | 200 tasks / 10 economic sectors | [unverified] | arXiv [unverified] | Expert-weighted rubric autorater (96.2% criterion agreement, κ=0.91); WSR and Climb-WSR. Best Climb-WSR 56.6% (Claude Fable 5.2), 54.3% Gemini 4 Carbon |
| **Real-World CAD Segmentation Benchmark** (2610.13466) | 2026-10-09 | Fastener-relevant hole detection on real engineering CAD; rule-based vs learning-based B-rep segmentation | Human-annotated; size not stated in abstract [unverified]; also trains UV-Net and AAGNet | [unverified] | arXiv [unverified] | IoU at varying thresholds, cross-domain generalisation, data-size sensitivity; rule-based generalises without training, learned models degrade under domain shift |
| **LMBuild** (2610.04292) | 2026-10-03 | Buildable, functional structures: part decomposition, joints, materials, build sequence | Curated benchmark repurposing established CAD datasets + Wikipedia knowledge; 30 systems evaluated | [unverified] | arXiv [unverified] | Structural soundness, functional affordance, design quality, physical realization |

### 2.2 In-window evaluation protocols / metrics without a new dataset

| Proposal | Date | What it measures | Evidence |
|---|---|---|---|
| **DrawScore** (2611.24681) | 2026-11-18 | Local geometric error weighted by orthographic projection with visible/hidden lines | Formalizes IoU/Chamfer/F-score as integrals; local-error weight decays as (k+q)-th power of size, linear under projection; exposes errors IoU calls near-perfect; works as RL reward and as test-time verifier without 3D ground truth. Code: github.com/UESTC-Simon/DrawScore |
| **G-CSR** (2609.34494, ConCAD) | 2026-09-28 | B-rep geometric constraint satisfaction rate, analytically extracted | Distinguishes structurally distinct but volumetrically similar solids; best IoU/CD and G-CSR on DeepCAD/Zero2CAD |
| **Constraint Intent Tree** (2609.07434, CIT-CAD) | 2026-09-07 | Part decomposition, construction hierarchy, Boolean ops, sketch structure, geometric relations, checked as constraints | Argues IoU misses construction intent; uses mismatch to localize and repair |
| **Canonical region graph** (2609.11573) | 2026-09-10 | Invariance of B-rep representations to re-partitioning and rigid motion | Shows B-rep encoders "collapse catastrophically" when the same solid is represented differently; proposes representation with proven invariance; raises a *benchmark-validity* problem for all B-rep tasks |
| **Silent-failure rate + claim calibration** (2611.10063) | 2026-11-06 | Gap between syntactic success and semantic correctness; ECE of completion claims | 14.1% silent failures single-shot; 3.2% with measure-then-claim; oracle hardening flipped 18/519 verdicts, blind expert audit overturned 3/18 |
| **Artifact-centric continuous scoring** (2609.37686, 2609.16251) | 2026-09-29 / 09-14 | Geometric validity, physical feasibility, rule compliance of final *and intermediate* artifacts; spec attainment instead of binary success | EngiWorld: 3.6% multi-software success; CADWorld: 17.5% vs 87% expert |
| **BenchRank** (2608.24056) | 2026-08-25 | Debiasing correlated quality metrics; rank via PageRank over dominance graph | Top model changes with data scale in 6/7 tasks; no model leads more than one task |

### 2.3 Baselines from before the window (clearly out of scope, for comparison)

| Name | Date | Note |
|---|---|---|
| MUSE (2605.28579) | 2026-05-27 | Manufacturable/functional/assemblable text-to-CAD; 3-stage code→geometry→design-intent rubric with VLM judge validated by human annotation |
| CADBench (2605.10873) | 2026-05-11 | 18,000 samples, 6 families (DeepCAD, Fusion 360, ABC, MCB, Objaverse), 5 modalities, 6 metrics; notes rankings change across metrics. HF `DeCoDELab/CADBench` (no licence tag) |
| BenchCAD (2605.10865) | 2026-05-12 | 17,900 execution-verified CadQuery programs, 106 industrial part families; VQA, code QA, image→code, instruction editing |
| Text2CAD-Bench (2605.18430) | 2026-05-18 | 600 curated examples, 4 complexity levels |
| ComCADBench (2606.13239) | 2026-06-11 | Agents on real industrial CAD software (COM-as-action) |
| OmniMech (2608.05539) | 2026-08-06 | 251,000 dimensioned/toleranced 2D drawings with native CAD, 4 tasks |
| CADENA-Bench (2608.00799) | 2026-08-01 | Mechanical-part reverse engineering; HF `kulibinai/cadena-bench` (MIT) |
| TriView2CAD (2506.00568) | 2025-10-20 | 200K synthetic + 3K real orthographic projections |
| CADPrompt (2410.05340) | 2025-02-28 | 200 prompts + expert code |
| DeepCAD / ABC / MFCAD++ | pre-2025 | Still the default lineage; no new version appeared in the window |

## 3. Metric quality, correlation and saturation

### 3.1 What is demonstrably wrong with Chamfer / F-score / IoU

- **Local errors are polynomially discounted.** DrawScore formalizes IoU, Chamfer and
  surface F-score in one integral form and shows a local error of size *s* carries weight
  decaying as *s*^(*k*+*q*), where *k* is the integration domain's dimension and *q*
  comes from the penalty function; a misplaced hole or a slot on the wrong face is
  therefore almost free (2611.24681, 2026-11-18). Its fix — orthographic projection with
  visible/hidden lines — yields only linear decay, matching the engineering intuition
  that a wrong hole is a wrong part. Controlled experiments confirm the predicted decay
  orders, and it flags errors in outputs that IoU rates as near-perfect.
- **Parameter accuracy on DeepCAD is partly a prior, not perception.** RealCAD shows
  DeepCAD's local normalization concentrates several geometric parameters at a few
  discrete values, with scale information in a single factor, so a model can post high
  parameter accuracy by emitting frequent values (2608.30617, 2026-08-31). This is the
  window's only explicit benchmark-validity/contamination finding.
- **The same solid, different B-rep, different answer.** B-rep encoders are not robust to
  face re-partitioning, kernel rebuilds or designer modelling style; performance
  "collapses catastrophically" on an in-house FreeCAD human dataset (2609.11573,
  2026-09-10). Any B-rep benchmark that samples one representation per solid is
  measuring representation luck alongside geometry.
- **Execution ≠ correctness.** 98% of single-shot attempts claimed completion while
  14.1% were silently wrong; stated confidence was miscalibrated (ECE 0.32) and a
  four-model ablation attributes the fix to the claim contract, not the feedback
  (2611.10063, 2026-11-06).
- **Metrics disagree about who is best.** On RealCADBench no model leads all four
  metrics, and the best regime-balanced composite comes from a different model than the
  leaders on the four components (2609.03773, 2026-09-03). PhysicsBench finds the top
  model changes with data scale in 6 of 7 tasks and no model leads more than one task,
  and explicitly debiases correlated metrics with BenchRank (2608.24056, 2026-08-25).

### 3.2 New metrics being proposed, and how well they correlate

- **Geometric constraint satisfaction (G-CSR)** extracts constraints analytically from
  the B-rep and separates volumetrically similar but structurally different solids; it
  is reported alongside IoU/CD rather than validated against human judgement
  (2609.34494, 2026-09-28).
- **Structural yield** evaluates against explicit part structure with no reference
  geometry, reaching 82.7% on 300 *Machinery's Handbook* requirements (2611.11470,
  2026-11-08).
- **Silent-failure rate + claim precision + ECE** is the only proposal here tied to a
  self-audited oracle with a blind expert audit (2611.10063, 2026-11-06).
- **Manufacturability/physics**: FunCADBench verifies mechanisms by simulation
  (2610.26861, 2026-10-19); CNCGEN scores residual material and overcut from simulated
  machining (2609.39738, 2026-09-30); EngiWorld/CADWorld check rule compliance and
  physical feasibility of saved artifacts (2609.37686; 2609.16251).
- **Rubric VLM judges** are now standard for design intent (RealCADBench Judge;
  CivilCADBench deterministic scorer is the exception). Human-agreement figures for a
  rubric judge appear only in the out-of-window MUSE (2605.28579: validated by human
  annotation) and in MKA's autorater (96.2% criterion agreement, κ=0.91, 2611.25228) —
  but MKA grades deliverables, not CAD geometry.
- **Correlation evidence is thin.** No in-window paper reports a correlation coefficient
  between a proposed CAD metric and human preference, manufacturing outcome, or expert
  ranking. The strongest surrogate is agreement-at-the-top: DrawScore's qualitative
  "IoU says near-perfect, DrawScore says broken" (2611.24681), and RealCADBench's
  metric-disagreement analysis (2609.03773).

### 3.3 Saturation by sub-skill

| Sub-skill | Best reported | Reading |
|---|---|---|
| Engineering-drawing *understanding* (QA) | >90% CivilCADBench; 52.65% LED-BENCH | Saturated on clean single-sheet civil drawings, far from saturated on large-format multi-domain drawings and evidence integration |
| Single-page CAD reconstruction from print | >90% CivilCADBench | Near saturated |
| Drawing file *structure* (layers) | 60% CivilCADBench | Unsaturated |
| Civil design (new pages) | 48% CivilCADBench | Unsaturated |
| Image-to-CAD authoring | 84.66% reward, Parametric CAD Bench v3 | Nearing saturation under a continuous reward |
| Overall agentic CAD authoring | 61.03% (v3); RealCADBench executability 0.565–0.812, Solid IoU 0.284–0.538 | Large headroom, especially geometry fidelity |
| GUI CAD computer use | 17.5% vs 87.0% expert (CADWorld) | Very far from saturated |
| Multi-software engineering | EngiScore 44.3; 3.6% multi-software success (EngiWorld) | Very far |
| Drawing↔render verification | 0.52–0.67 (Blueprint2CAD) | Barely above chance for several models; viewpoint, not backbone, is the bottleneck |
| Professional deliverables | Climb-WSR 56.6% (MKA) | Unsaturated |

Note the asymmetry: benchmarks that score *rendered or textual artifacts* are approaching
ceiling, while benchmarks that score *persistent editable state, constraints, or
multi-tool workflows* are nowhere near it.

## 4. Gaps

1. **No survey or meta-evaluation of CAD evaluation itself** appeared in-window. Searches
   for `ti:"survey"/"review" AND abs:"CAD"` returned only a CFD boundary-condition review
   (2609.06314) and a robot-design tool (2609.38405). The last general CAD-ML survey
   found is 2024 (2402.17695).
2. **No contamination analysis for CAD benchmarks.** The only related finding is
   parameter-prior exploitation in DeepCAD (2608.30617). No paper checks overlap between
   pretraining corpora and ABC/DeepCAD/Fusion test splits, and no paper audits whether
   LLM agents have memorised published CAD programs.
3. **Licences are largely unstated.** Verified: Zero-To-CAD Apache-2.0
   (`ADSKAILab/Zero-To-CAD-1m`), CADENA-Bench MIT (`kulibinai/cadena-bench`), CADBench
   HF card carries no licence tag (`DeCoDELab/CADBench`). Every in-window benchmark in
   §2.1 is `[unverified]`; no arXiv abstract states a licence, and the project pages
   checked (cadbench.ai, cad-world.github.io, agenticivil.com, engiworld.github.io) do
   not surface one.
4. **No held-out test server.** Leaderboards exist (cadbench.ai, leaderboard.narnia.ai,
   engiworld.github.io, agenticivil.com) but all appear to ship public test sets and
   self-reported runs; CADWorld explicitly says it is "not a live leaderboard".
   Parametric CAD Bench v3's "inspectable result artifacts" and 11 public runs are the
   closest thing to auditability.
5. **Sketch/constraint coverage is a metric, not a benchmark.** Constraints are scored
   inside generation papers (CIT-CAD, ConCAD, DIP-CAD, CADWorld's sketching category) but
   no standalone constraint-satisfaction benchmark with held-out sketch corpora was
   released in-window.
6. **Assembly evaluation is thin.** IndustrialCAD-1400 (1,400 requests) and RCB-Assm25
   (25 tasks) are the only dedicated assembly sets; RealCADBench itself concedes its
   assembly study is small.
7. **No human-preference validation for CAD metrics in-window.** MUSE's human-annotated
   VLM-judge validation (2605.28579) predates the window; Composable CAD's two user
   studies (2611.01165) evaluate a method, not a metric.
8. **No new ABC/MFCAD++ release.** Blueprint2CAD and Hand2CAD both derive from ABC /
   Zero-to-CAD, so lineage concentration and shared-split risk persist.
9. **Benchmark instability.** Parametric CAD Bench shipped a "v2: A Corrected Benchmark"
   (blog, cadbench.ai, 2026-09-08) before v3, indicating earlier versions had defects
   serious enough to invalidate comparisons — a reproducibility caution for anyone
   citing pre-v3 numbers.

## 5. Sources

Primary sources, all accessed 2026-11-25.

**In-window benchmarks and datasets**
- 2611.02659 — Parametric CAD Bench v3 — https://arxiv.org/abs/2611.02659 (2026-11-02); leaderboard https://cadbench.ai/
- 2611.28853 — CivilCADBench — https://arxiv.org/abs/2611.28853 (2026-11-21); https://agenticivil.com/civilcadbench/
- 2609.03773 — RealCADBench — https://arxiv.org/abs/2609.03773 (2026-09-03)
- 2610.24789 — IndustrialCAD-1400 — https://arxiv.org/abs/2610.24789 (2026-10-17)
- 2609.16251 — CADWorld — https://arxiv.org/abs/2609.16251 (2026-09-14); https://cad-world.github.io
- 2609.37686 — EngiWorld — https://arxiv.org/abs/2609.37686 (2026-09-29); https://engiworld.github.io
- 2610.26861 — FunCADBench — https://arxiv.org/abs/2610.26861 (2026-10-19)
- 2611.28197 — S2Bench — https://arxiv.org/abs/2611.28197 (2026-11-20)
- 2611.02433 — Blueprint2CAD / BlueCAD-30K — https://arxiv.org/abs/2611.02433 (2026-11-02)
- 2610.19571 — LED-BENCH — https://arxiv.org/abs/2610.19571 (2026-10-14)
- 2611.28646 — Hand2CAD — https://arxiv.org/abs/2611.28646 (2026-11-21)
- 2611.11470 — MHCAD / GOPR-CAD — https://arxiv.org/abs/2611.11470 (2026-11-08)
- 2611.10063 — Done Is Not Correct — https://arxiv.org/abs/2611.10063 (2026-11-06)
- 2609.39738 — CNCGEN — https://arxiv.org/abs/2609.39738 (2026-09-30)
- 2609.03799 — StepCAD / ARCADE-1.5M — https://arxiv.org/abs/2609.03799 (2026-10-01)
- 2611.03449 — IntentCAD-100K / Intent2CAD — https://arxiv.org/abs/2611.03449 (2026-11-02)
- 2608.30617 — RealCAD / OpenRealCAD — https://arxiv.org/abs/2608.30617 (2026-08-31)
- 2610.33575 — CADonatello / CC3D Cross-Sections — https://arxiv.org/abs/2610.33575 (2026-10-24)
- 2609.22688 — GERD / DIP-CAD — https://arxiv.org/abs/2609.22688 (2026-09-19)
- 2608.24056 — PhysicsBench — https://arxiv.org/abs/2608.24056 (2026-08-25); https://leaderboard.narnia.ai
- 2611.21707 — EJBench — https://arxiv.org/abs/2611.21707 (2026-11-16)
- 2611.25228 — MKA — https://arxiv.org/abs/2611.25228 (2026-11-18)
- 2610.13466 — Real-World CAD Segmentation Benchmark — https://arxiv.org/abs/2610.13466 (2026-10-09)
- 2610.04292 — LMBuild — https://arxiv.org/abs/2610.04292 (2026-10-03)

**Metric and methodology proposals**
- 2611.24681 — DrawScore — https://arxiv.org/abs/2611.24681 (2026-11-18); https://github.com/UESTC-Simon/DrawScore
- 2609.34494 — ConCAD / G-CSR — https://arxiv.org/abs/2609.34494 (2026-09-28)
- 2609.07434 — CIT-CAD — https://arxiv.org/abs/2609.07434 (2026-09-07)
- 2609.11573 — Learn the Solid, Not the File — https://arxiv.org/abs/2609.11573 (2026-09-10)
- 2611.05449 — SO(3)-Equivariant Learning on CAD B-Reps — https://arxiv.org/abs/2611.05449 (2026-11-03)
- 2610.33484 — SpectraBRep — https://arxiv.org/abs/2610.33484 (2026-10-24)

**Methods whose artefacts inform evaluation** (not benchmarks)
- 2610.21755 — DeciCAD — https://arxiv.org/abs/2610.21755 (2026-10-15)
- 2611.22565 — MillBill — https://arxiv.org/abs/2611.22565 (2026-11-17)
- 2611.26003 — LLM redesign of 1,650-parameter part — https://arxiv.org/abs/2611.26003 (2026-11-19)
- 2610.24451 — GPT-6 Astra CAD capability case study — https://arxiv.org/abs/2610.24451 (2026-10-17)
- 2609.29621 — AgenticCADedit — https://arxiv.org/abs/2609.29621 (2026-08-28)
- 2610.04092 — UniBRep — https://arxiv.org/abs/2610.04092 (2026-10-02)
- 2611.22903 — BRepA — https://arxiv.org/abs/2611.22903 (2026-11-17)
- 2610.39306 — CAD-WAM — https://arxiv.org/abs/2610.39306 (2026-10-29)
- 2611.09401 — PhyCAD — https://arxiv.org/abs/2611.09401 (2026-11-06)
- 2611.01165 — Composable CAD — https://arxiv.org/abs/2611.01165 (2026-10-31)
- 2611.20245 — XR sketches to CAD (vision paper) — https://arxiv.org/abs/2611.20245 (2026-11-15)
- 2611.02108 — Multi-view CAD dataset HCI study — https://arxiv.org/abs/2611.02108 (2026-11-01)
- 2611.05758 — Mechanical Engineering Skills library — https://arxiv.org/abs/2611.05758 (2026-11-03)

**Pre-window baselines**
- 2605.28579 — MUSE — https://arxiv.org/abs/2605.28579 (2026-05-27)
- 2605.10873 — CADBench — https://arxiv.org/abs/2605.10873 (2026-05-11); https://huggingface.co/datasets/DeCoDELab/CADBench
- 2605.10865 — BenchCAD — https://arxiv.org/abs/2605.10865 (2026-05-12)
- 2605.18430 — Text2CAD-Bench — https://arxiv.org/abs/2605.18430 (2026-05-18)
- 2606.13239 — ComCADBench — https://arxiv.org/abs/2606.13239 (2026-06-11)
- 2608.05539 — OmniMech — https://arxiv.org/abs/2608.05539 (2026-08-06)
- 2608.00799 — CADENA-Bench — https://arxiv.org/abs/2608.00799 (2026-08-01); https://huggingface.co/datasets/kulibinai/cadena-bench
- 2506.00568 — TriView2CAD — https://arxiv.org/abs/2506.00568 (2025-10-20)
- 2410.05340 — CADPrompt — https://arxiv.org/abs/2410.05340 (2025-02-28)
- 2402.17695 — Geometric Deep Learning for CAD: A Survey — https://arxiv.org/abs/2402.17695 (2024)

**Hosting and licence checks**
- HF dataset `ADSKAILab/Zero-To-CAD-1m` — Apache-2.0 — https://huggingface.co/datasets/ADSKAILab/Zero-To-CAD-1m (checked 2026-11-25)
- HF dataset `kulibinai/cadena-bench` — MIT — https://huggingface.co/datasets/kulibinai/cadena-bench (checked 2026-11-25)
- HF dataset `DeCoDELab/CADBench` — no licence tag — https://huggingface.co/datasets/DeCoDELab/CADBench (checked 2026-11-25)
- Parametric CAD Bench v3 dataset mirror — https://hub.harborframework.com/datasets/gnucleus-ai/cad-bench/v3 (2026-11-25)
- PhysicsBench code/leaderboard — https://github.com/Narnialabs/leaderboard (2026-11-25)
