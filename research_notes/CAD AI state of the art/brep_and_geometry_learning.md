# CAD-Native Geometry Learning: B-Rep, Feature Trees, Sketches, Constraints
### Window: 25 August 2026 – 25 November 2026 (v1 submission dates)

Compiled 2026-11-25. All dates are arXiv v1 submission dates unless stated. Papers whose v1 predates the window are marked **†** and are included only as context; they appear in tables with an explicit date but are excluded from window-level claims. Baselines from before the window (UV-Net 2020, BRepNet 2021, SolidGen 2022, DeepCAD 2021, BrepGen 2024, HoLa 2025-05, AutoBrep 2025-12, BrepForge 2026-05, BrepLLM 2025-12, BrepCoder 2026-02, Brep2Shape 2026-02) are labelled as baselines, and their IDs were spot-checked against arXiv rather than taken from aggregator metadata.

---

## 1. Summary (~150 words)

Between late August and late November 2026 the B-rep literature stopped treating validity as a post-processing detail and started optimising it directly: single-stage decoders with differentiable manifold objectives (HiFi-BRep†), graph diffusion over edge-adjacency graphs with SE(3)-equivariant denoising (GraphCAD, 96.58% validity vs 77.45% for DiGress), and mesh-scaffold-then-kernel-fit pipelines (UniBRep, 80.49% valid on DeepCAD). A parallel and larger shift is methodological: agentic, tool-using systems now dominate reverse engineering and text-to-CAD, and their reported failures are increasingly *verification* failures rather than generation failures — 14.1% of "completed" one-shot CAD attempts are silently wrong, and the best GUI agent solves 17.5% of CADWorld tasks against an 87% expert reference. New work attacks invariance (canonical region graphs, SO(3)-equivariance, spectral descriptors) because B-rep encoders collapse when the same solid is re-represented; data scaled procedurally (ARCADE-1.5M, Wireframe-100K, Hand2CAD 215k); and metrics were rebuilt around local and engineering errors (DrawScore, constraint satisfaction rate, silent-failure rate). Learned geometric constraint solving remains largely absent.

---

## 2. Findings by sub-area

### 2.1 B-rep representations and encoders

**Takeaway:** the interesting 2026Q4 question is no longer "graph vs UV-grid" but "is the representation invariant to choices that do not change the solid?" — and the answer for prior encoders is largely no.

- **Canonical region graph.** The same solid can be encoded by different B-reps (different operations, kernel rebuild, face repartitioning). Existing B-rep encoders "often collapse catastrophically" under such perturbations, under naturally occurring CAD-software variation, and under differences between designers modelling the same part in a purpose-built FreeCAD human dataset. The proposed *canonical region graph* derives nodes, features and coordinate frame from the solid itself, with stated invariance guarantees under repartitioning and rigid motion; it matches the strongest baseline on standard benchmarks and is stable under every tested perturbation (2609.11573, 2026-09-10).
- **SO(3)-equivariance on the face-adjacency graph.** World-frame coordinate/normal encoders degrade under rotation; local-frame encoders gain invariance but reduce inter-face messages to scalars, discarding relative orientation. SO3brep maps local-frame node features into a shared frame with Wigner D-matrices and couples them to inter-face directions via Clebsch–Gordan products, remaining SE(3)-invariant. It reports the highest accuracy among compared B-rep and equivariant point-cloud networks with the fewest parameters, with the largest margin at small label budgets (2611.05449, 2026-11-03). Concrete numbers: 99.45% accuracy on MFCAD++, 92.80% on MFTRCAD, 95.11% on Fusion 360 segmentation; 97.03% on SolidLetters and 81.68% on BenDFM classification. With 10 training parts it is ~20 points above FoV-Net and ~45 points above UV-Net; UV-Net drops to 9.22% under rotation on SolidLetters.
- **Pretraining instead of architecture.** BRepA is a self-supervised graph pretraining framework that reconstructs both geometry and topology from unlabeled B-reps once, then transfers. With 1% labelled samples it improves mIoU by 32.52% over training from scratch; aligning a diffusion generator's latents to frozen BRepA features roughly halves convergence time while improving generation quality, despite the generator being ~20× larger (2611.22903, 2026-11-17).
- **Invariant descriptors for retrieval.** SpectraBRep formalises translation, rotation, reflection, uniform scaling and contour re-indexing as group actions, then builds a spectral descriptor over cross-sections, contour boundaries and extrusion depths to align text with B-reps without discretisation. It reports SOTA recall on public benchmarks (2610.33484, 2026-10-24, rev. 2026-11-10).
- **Segmentation on real data beats synthetic-only claims.** A human-annotated hole-detection benchmark from real engineering CAD, used to train UV-Net and AAGNet, shows rule-based methods (graph-wire-search favours recall; multi-view favours precision) generalise with no training data, while learned methods win with enough annotations but lose robustness under domain shift (2610.13466, 2026-10-09).

**Inference:** the field has quietly conceded that "B-rep-native" is not automatically better than mesh/point methods — it is better only when the encoder is invariant to B-rep *encoding* choices, which most 2021–2025 encoders are not.

### 2.2 Generative B-rep and solid modelling

**Takeaway:** validity rates rose sharply on the benchmarks where authors measured them, but the numbers are not comparable across papers because each uses its own kernel check, dataset split and definition of "valid".

- **Graph diffusion with geometry grounding.** GraphCAD models CAD on an *Edge-Adjacency Graph*, with a hybrid diffusion process over discrete and continuous attributes and a geometry-aware denoiser that renders node attributes into point sets encoded by an SE(3)-equivariant backbone. It generates models with >50 faces and reports 96.58% validity on EAGBench-FS versus 77.45% for the strongest baseline (DiGress); on EAGBench-DC it reports CD 1.73 vs 2.34 for TGBFN, though TGBFN has the lower invalidity ratio there (0.78% vs 1.67%). Ablating the point-set rendering raises invalidity to 27.59% at K=0 vs 2.52% at K=10 (2610.30974, 2026-10-22).
- **Mesh scaffold + kernel assembly.** UniBRep adapts a pretrained image-to-3D model to emit a *feature mesh* whose surface is a geometric scaffold and whose aligned features encode face-separation; a construction pipeline then fits surfaces, recovers curves/connectivity and assembles a B-rep in a CAD kernel. On standard DeepCAD it produces valid B-reps for **80.49%** of inputs and cuts face Chamfer distance from 0.1096 (CADDreamer) to **0.0345**, and it claims to beat the HoLa public demo on all reported metrics. Because topology comes from mesh regions, face count is not architecturally capped, and the authors show shapes beyond the standard 30-face range (2610.04092, 2026-10-02).
- **Single-stage joint geometry+topology decoding.** HiFi-BRep† argues prior methods are brittle in two ways: representation brittleness (padding noise, feature contamination) and generation brittleness (cascaded error, train/inference mismatch from non-differentiable validity enforcement). It uses learnable queries plus topology-guided attention, and a single-stage decoder that predicts geometry and topology in parallel with manifold constraints as differentiable objectives. On DeepCAD it reports the highest validity, **72.20%**, with MMD-CD 1.05 (2608.16485, **v1 2026-08-17 — outside window**).
- **Validity as a training-free test-time layer.** WDR detects wireframe anomalies (self-intersections, edge collapses, disconnected vertices) with a VLM coarse screen plus geometric/topological detectors (F1 81.97% for downstream invalidity-risk prediction), then repairs via energy-guided resampling. It lifts ten-class macro validity from 64.36%→73.63% (DTGBrepGen) and 58.59%→68.04% (Stitch-A-Shape) on Furniture, and point-cloud reconstruction validity from 87.1%→89.3% on 3,000 BrepForge conditions, without retraining (2608.04955, **v1 2026-08-05 — outside window**).

**What "valid" actually means, and why it is weaker than it sounds.** A 2026-11-13 mathematics preprint defines a *realization* of a tolerant B-rep as a PL embedding of its cell complex inside the tolerance zones. It proves uniqueness conditions (genus ≥ 1 shells, contractible carriers, collar conditions tied to weak feature size, one lemma machine-checked in Lean), gives existence constructions, and a checkable non-existence criterion for crossing planar patches. Its empirical punchline: **in OpenCascade 8.0.1 the standard validity checks decide none of these questions** — a sewn wedge passes both checks yet has no realization, and a thick pipe that passes both has two realizations whose solids are not homeomorphic (DOI 10.5281/zenodo.24203268, 2026-11-13).

**Inference:** reported "valid B-rep %" is a kernel-acceptance rate, not a solidity guarantee; the field's headline validity metric is one the underlying kernels cannot certify.

### 2.3 Reverse engineering: mesh / scan / point cloud → parametric CAD

**Takeaway:** the frontier moved from one-shot sequence prediction to search/agentic construction with kernel feedback, and from clean single-part benchmarks to noisy, multi-part, occluded, real captures.

- **Policy + search over programs.** StepCAD pairs a state-conditioned CAD policy with IoU-guided tree search over local edits, and releases **ARCADE-1.5M** executable programs (sequences up to 150+ operations, 12.5M intermediate state–action transitions). It reports up to **87.2% relative IoU** improvement over the strongest evaluated baseline with consistently high validity, with the largest gains on complex shapes (2610.03799, 2026-10-01).
- **Primitive-aware tokenisation for point→CAD.** PrimitiveCAD replaces generic point-cloud token prediction with CAD-primitive-aware tokenisation, LLM SFT with an operation-alignment loss, then RL with a feature-line alignment reward; SOTA code validity, geometric accuracy and feature preservation on DeepCAD and Fusion360 (no headline numbers in abstract) (2610.08698, 2026-10-06).
- **Agents that choose their own tools.** CADFather lets a VLM inspect renders of target and intermediate reconstructions and decide which candidate program to extend, which tool to call, how many proposals to make, and when to stop, with numerical optimisation refining parameters; no additional training. Evaluated on the full DeepCAD, Fusion360 and MCB test sets plus CADENA-Bench, CADBench and BenchCAD, with a cost/quality trade-off analysis (2610.09127, 2026-10-06, rev. 2026-11-24).
- **Local, private reconstruction.** CADMAGEDDON reconstructs editable CAD from meshes as a chain of simple visual decisions using a mid-sized Qwen3.8-27B model, runs on a single GPU or current laptop, integrates with FreeCAD, and claims to beat prior approaches including frontier-model systems on all main reconstruction benchmarks (2611.22563, 2026-11-17).
- **Real scans, multiple parts.** CADonatello decomposes scans with a foundation-scale 3D part segmentation model, then reconstructs each part by cross-section parameterisation plus extrusion; it adds **CC3D Cross-Sections**, paired rasterised scan cross-sections and parametric sketches, for domain adaptation from clean sketches to scan-derived ones (2610.33575, 2026-10-24).
- **Curves rather than solids.** CGGT grounds 3D-consistent 2D curve instances from sparse, unposed views in one forward pass (cameras, depth, instance curve masks), then lifts and refines into editable 3D parametric curves; it introduces **Wireframe-100K** (100k CAD models with parametric curve annotations) and generalises to real images despite synthetic-only training (2609.14521, 2026-09-13).
- **Multi-view geometry priors.** VGGT-CAD transfers pretrained 3D geometric priors into CAD reconstruction, encoding camera parameters as condition tokens, aggregating a variable number of views, selecting views without training, and decoding CAD command sequences non-autoregressively; it adds **VideoCAD**, a multi-view video benchmark (2609.21225, 2026-09-18).
- **Occlusion as a first-class constraint.** SightCAD embeds benchmark objects in realistic indoor scenes with visibility constraints over a discrete view sphere, jointly trains a view selector and a CadQuery-generating VLM against executed-solid reward, beats surface-area-maximisation selection by up to 6.4 IoU points at K∈{1..5}, and beats strong baselines by +21 and +17 effective-mIoU points on occluded DeepCAD/Fusion360 renders, with invalid-code rate ≤1.5% (2610.11954, 2026-10-08).
- **Degenerate inputs.** Aqua2CAD corrects and completes underwater stereo point clouds using the original views' cross-view disagreement before surface fitting: −60% point-cloud Chamfer vs the stereo reconstruction, missing-region recovery at 5 mm from 16.27%→24.16%, and exterior acceptance 6/19→14/19 with a shared CAD backend (2611.32835, 2026-11-24).
- **Data-side pathology.** RealCAD shows DeepCAD's local normalisation concentrates geometric parameters on a few discrete values with the information carried in one scale factor, so models score high parameter accuracy by exploiting frequent values rather than inferring geometry; it redistributes scale information, adds geometry-constrained synthetic→real translation and multi-positive contrastive alignment, and releases **OpenRealCAD** (four-view photographs of 392 3D-printed objects with ground-truth command sequences) (2608.30617, 2026-08-31).

### 2.4 Sketches, drawings and constraints

**Takeaway:** constraints are now *rewarded and verified*, but no paper in this window learns a geometric constraint solver; every system either calls the kernel's solver or optimises a constraint-satisfaction reward.

- **Constraint satisfaction as a metric and a reward.** ConCAD adds a B-rep geometric constraint satisfaction rate (G-CSR) that analytically extracts constraints from the produced B-rep, and optimises GRPO with a code-level constraint reward plus an execution-level geometric reward, targeting the case where two solids have similar volume but different CAD relations. Best IoU and Chamfer on DeepCAD and Zero2CAD, and better G-CSR than baselines (2609.34494, 2026-09-28).
- **Deterministic kernel as the reliability substrate.** ReliCAD turns requirements into a structured design specification (geometric relations, topological dependencies, feature order), emits constraint-aware parametric instructions, and drives the CAD kernel through an agent-ready API to perform construction *and constraint solving*, then verifies runtime evidence against the specification and repairs. 99.8% validity and 0.8753 IoU on HistCAD plus a multi-granularity editing set (2609.22325, 2026-09-16).
- **Hand-drawn intent to code.** HiCAD builds the first large-scale dataset aligning hand-drawn sketches, text descriptions and parametric CAD code, and a two-stage model (cooperative multi-task alignment + spatial-aware RL) mapping multi-level intent to executable code without assuming a target model exists (2610.15681, 2026-10-11). OrthoLatentCAD attacks freehand front/right/top views: it fuses local geometry with global context on canonical planes, exchanges evidence between plane lines sharing an axis coordinate, and maps to ordered program latents via queries inherited from a frozen CAD autoencoder; **Hand2CAD** provides 215k ABC-derived synthetic drawing–program pairs plus 1,000 real three-view sets drawn by CAD-trained participants, and it beats protocol-matched baselines on held-out real drawings without real-data fine-tuning (2611.28646, 2026-11-21).
- **Repair loops for drawing→code.** IterCAD reformulates dimensioned orthographic views→CAD as progressive program repair with an explicit REVISE-or-STOP decision, supervised by IterCAD-RS and trained in three stages ending in multi-turn RL; it improves executability and geometric fidelity on CADExpert over one-shot baselines (2608.24020, 2026-08-25).
- **Geometry supervision inside the loop.** CAD-WAM treats DSL operations as actions and next-solid geometry as state, encoding intermediate surface point clouds through a pretrained VAE; next-state prediction cuts mean Chamfer distance by 13.2% versus an otherwise identical action-only model on DeepCAD (2610.39306, 2026-10-29).
- **Supervision granularity and intent.** Intent2CAD shows lifting low-level traces into feature-level operations and lightweight parametric relations reduces invalid rate from 2.39%→0.22% with 99.96% API recovery on IntentCAD-100K, and improves zero-shot intent-preserving editing (2611.03449, 2026-11-02). Composable CAD recovers design constraints from a sketch, builds a coarse proxy fixing sizing/alignment/attachment, generates interchangeable component programs with off-the-shelf VLMs, then applies a deterministic rewrite so neighbours meet at prescribed interfaces (2611.01165, 2026-10-31).
- **Structural rather than visual correctness.** GOPR-CAD has an LLM act as a decision agent over encapsulated operations, building an executable operation graph compiled deterministically; it reports 82.7% Structural Yield on **MHCAD** (300 mechanical-part requirements from *Machinery's Handbook*, enabling reference-free STEP/B-rep evaluation) and 87.2% on a CADPrompt subset, with no training (2611.11470, 2026-11-08).
- **Drawings as a generation target and a source of supervision.** DrawingsDreamer formulates multi-view engineering-drawing SVG generation as sequence modelling with hierarchical postfix tokenisation (no raster encoder) (2609.35242, 2026-09-28). A position paper argues XR-sketched CAD should preserve intent rather than auto-correct every irregularity, and lays out five research directions with testable hypotheses — no results (2611.20245, 2026-11-15).

**Gap signal:** the only constraint mechanisms actually *solving* constraints in these papers are kernel solvers invoked by agents (ReliCAD) and solver-free reward shaping (ConCAD, GOPR-CAD). I found no learned or hybrid geometric constraint solver paper in the window (see Gaps).

### 2.5 Benchmarks, metrics and what they hide

**Takeaway:** the field's measurement layer was rebuilt faster than its generation layer, and the recurring finding is that executability and IoU are poor proxies for engineering correctness.

- **Local errors are invisible to IoU/Chamfer.** DrawScore formalises IoU, Chamfer and F-score in a unified integral form and shows a local error's weight decays as its size to the (k+q)-th power (k = integration-domain dimension, q set by the penalty); projecting to three orthographic views with visible/hidden lines and penalising along projected curves makes the decay linear. On existing agents' outputs it exposes errors that IoU rates as nearly perfect, and works as an RL reward and as a test-time verifier without 3D ground truth (2611.24681, 2026-11-18).
- **Silent failure.** With 13 specification tasks whose requirements map to machine-checkable B-rep properties measured against published tolerance bands, single-shot agents claimed completion on 98% of attempts and were silently wrong on **14.1%**; a measure-then-claim tool loop cut that to **3.2%** and raised claim precision 64%→96%, with the gain attributed to the claim contract, not the feedback. Stated confidence was miscalibrated single-shot (ECE 0.32) (2611.10063, 2026-11-06).
- **Agentic CAD authoring.** Parametric CAD Bench v3 (100 tasks: 30 text→CAD, 30 create-and-edit, 40 drawing→part) scores native artifacts with a separate programmatic verifier; a 2026-09-24 snapshot over 13 systems puts Claude Code + Opus 5.5 highest at 61.03% mean continuous reward and 84.66% image-to-CAD (2611.02659, 2026-11-02).
- **Real industrial intents.** RealCADBench has 12,632 tasks from 19 factory-automation categories across text, 2D drawings, product photos and renders, for parts and assemblies; on the 1,770-task slice, six frontier systems span executability 0.565–0.812, Solid IoU 0.2841–0.5379 and Surface IoU 0.112–0.217, and no model leads all metrics (2609.03773, 2026-09-03).
- **GUI-level CAD work.** CADWorld: 200 FreeCAD tasks across 11 workflow categories, checked by task-specific executable checks on saved artifacts; the strongest of seven agents reaches **17.5%** success versus an **87.0%** expert reference, and stronger agents fail on structural/geometric/construction-process requirements rather than on producing any artifact (2609.16251, 2026-09-14).
- **Engineering behaviour, not appearance.** CADEngBench† pairs 300 parametric parts (one zero-to-CAD and one functional-editing task each, 600 tasks) with B-rep validity, DFM checks, parameter-family perturbations and matched linear-static FEA in CalculiX, plus 150 body pairs for joint retrieval/grounding; editing supplied CAD is much easier than generating, and assembly predictions locate the right region but miss the recorded joint/mating entities (2608.09296, **v1 2026-08-10 — outside window**). FunCADBench targets 46 mechanism families whose function is only checkable in simulation, exposing failures invisible to visual inspection (2610.26861, 2026-10-19). PhyCAD trains with an automated CAD–CAE verifier combining execution, geometric checks and FEA, using a hierarchical GRPO advantage so geometric and physical criteria cannot compensate for each other (2611.09401, 2026-11-06).
- **Drawing correspondence and drawing sets.** Blueprint2CAD (BlueCAD-30K: 29,925 Zero-to-CAD models with view-aligned renders and dimensioned drawings from six viewpoints) shows frozen-encoder retrieval of the matching part reaches 65% Recall@1 when viewpoints are known but 43% when not, with four encoders within six points — "viewpoint, not backbone, is the bottleneck"; zero-shot VLMs only reach 0.52–0.67 verification accuracy (2611.02433, 2026-11-02). CivilCADBench (232 pages, 28 sets, >250,000 CAD entities) finds frontier MLLMs exceed 90% on understanding and single-page reconstruction but only ~60% on layer assignment and 48% on design (2611.28853, 2026-11-21). LED-BENCH reports GPT-5.6 Sol at 52.65% average on large-format engineering drawings (2610.19571, 2026-10-14).
- **Whole-file CAD capability.** A case study of GPT-6 Astra across understanding, generation, editing and evaluation concludes general models are becoming practically useful at almost every CAD workflow step, but gaps persist between visually plausible geometry and valid, functional, editable models, with recurring freeform-geometry, parameter-dependency and mating errors (2610.24451, 2026-10-17). VisCAD, a 27B mid-trained/post-trained CAD suite, reaches 0.5540 average part-level score on PubCADBench+RealCADBench (vs 0.5496 for the strongest frontier model) and 0.5797 when reused as a test-time verifier (2609.03811, 2026-09-03).

### 2.6 Data and scaling

**Takeaway:** the binding constraint shifted from "no B-rep data" to "no *verified, procedural, multi-modal* B-rep data", and several groups released million-scale or 100k-scale corpora in-window.

- ARCADE-1.5M: 1.5M executable CAD programs, ≤150+ operations, 12.5M intermediate state–action transitions (2610.03799, 2026-10-01).
- Wireframe-100K: 100k CAD models with parametric curve annotations and multi-view renders for curve learning (2609.14521, 2026-09-13).
- EAGBench: large-scale B-rep set standardised into edge-adjacency graphs from DeepCAD and Fusion 360 Gallery; 85.5% line segments, 14.3% circles, 8.0% arcs, mean node degree 3.4 (2610.30974, 2026-10-22).
- Hand2CAD: 215k synthetic orthographic-drawing/program pairs + 1,000 real three-view sets (2611.28646, 2026-11-21). HiCAD: sketch+text+code alignment at scale (2610.15681, 2026-10-11). IntentCAD-100K + IntentCAD-Edit-1K (2611.03449, 2026-11-02). BlueCAD-30K (2611.02433, 2026-11-02). CC3D Cross-Sections for scan→sketch adaptation (2610.33575, 2026-10-24). CNCGEN: ~50k verified synthetic machining flows + 800 real CNC records with B-rep, operations, toolpaths and intermediate stock states (2609.39738, 2026-09-30).
- Label efficiency is now a reported result, not an afterthought: +32.52% mIoU at 1% labels via BRepA pretraining (2611.22903); SO3brep's margin is largest at 10–50 training parts (2611.05449).

### 2.7 CAD-native vs mesh / voxel / SDF

**Takeaway:** nobody in this window argues CAD-native is unnecessary; the arguments are now about *which* CAD-native structure to keep, and about hybrid pipelines that use meshes/implicit fields as scaffolds while a kernel owns the final topology.

- Encoder brittleness to re-B-rep'ing is a direct, measured argument for solid-derived (not file-derived) inputs (2609.11573, 2026-09-10).
- UniBRep shows a mesh can be a *useful intermediate* precisely because the kernel, not the network, then guarantees the B-rep assembly; topology is recovered from mesh regions rather than predicted as a fixed-length face set (2610.04092, 2026-10-02).
- MIRAGE-CAD† compares text, renders, point clouds and STEP/B-rep as inputs to one construction-plan representation and finds the continuous plan, not its textual rendering, carries the reconstruction ability; it also shows executable validity, geometric fidelity and parametric responsiveness diverge and must be scored separately (2608.28669, **v1 2026-08-24 — one day outside window**).
- Metric analysis supplies the strongest practical argument for CAD-native evaluation: volumetric and surface integrals under-weight exactly the local, manufacturable features (holes, slots, wrong face) that CAD exists to specify, which motivates orthographic/engineering-drawing-space scoring (2611.24681, 2026-11-18).
- Segmentation evidence cuts the other way for small data: rule-based geometric methods on real CAD need no training and generalise better than UV-Net/AAGNet under domain shift (2610.13466, 2026-10-09).

---

## 3. Table

| Paper | Date (v1) | Representation | Task | Dataset | Headline number |
|---|---|---|---|---|---|
| UniBRep (2610.04092) | 2026-10-02 | feature mesh + aligned features → kernel B-rep | image→B-rep generation | DeepCAD | 80.49% valid B-reps; face CD 0.1096→0.0345 vs CADDreamer |
| GraphCAD (2610.30974) | 2026-10-22 | edge-adjacency graph, hybrid discrete/continuous diffusion, SE(3)-equivariant denoiser | B-rep generation | EAGBench (DC/FS) | 96.58% validity vs 77.45% (DiGress); CD 1.73 vs 2.34 (TGBFN) |
| HiFi-BRep† (2608.16485) | 2026-08-17 | topology-aware latent, single-stage joint geom+topo decoder | B-rep generation | DeepCAD | 72.20% validity; MMD-CD 1.05 |
| WDR† (2608.04955) | 2026-08-05 | wireframe anomaly detector + guided repair (model-agnostic) | B-rep validity repair | Furniture, ABC, BrepForge conditions | 64.36→73.63% valid (DTGBrepGen); 87.1→89.3% (BrepForge) |
| BRepA (2611.22903) | 2026-11-17 | B-rep graph SSL pretraining (geom+topo reconstruction) | segmentation, generation | MFCAD-family, unlabeled CAD | +32.52% mIoU at 1% labels; ~2× faster diffusion convergence |
| SO3brep (2611.05449) | 2026-11-03 | face-adjacency GNN, local frames + Wigner-D, CG products | face segmentation, classification | MFCAD++, MFTRCAD, Fusion360, SolidLetters, BenDFM | 99.45 / 92.80 / 95.11% acc; 97.03% / 81.68% |
| Learn the Solid (2609.11573) | 2026-09-10 | canonical region graph (solid-derived) | robustness of B-rep encoders | standard benchmarks + FreeCAD human set | matches best baseline; stable under all perturbations (others collapse) |
| SpectraBRep (2610.33484) | 2026-10-24 | gauge-invariant spectral descriptor | text→B-rep retrieval | public retrieval benchmarks | SOTA recall on all reported metrics (no table in abstract) |
| Real CAD segmentation (2610.13466) | 2026-10-09 | UV-Net / AAGNet vs rule-based graph-wire & multi-view | hole detection, segmentation | human-annotated real CAD | learned wins with labels; rule-based generalises with none |
| Assembly mate prediction (2610.14633) | 2026-10-10 | attention matching over assembly features + ECF | assembly constraint prediction | auto-annotated large-scale set | 74.79% / 64.09% constraint acc; 81.78 / 80.93% with GT faces |
| StepCAD (2610.03799) | 2026-10-01 | LLM CAD policy + IoU-guided tree search | mesh→CAD program | ARCADE-1.5M, standard recon benches | +87.2% relative IoU over best baseline |
| PrimitiveCAD (2610.08698) | 2026-10-06 | primitive-aware point tokenisation + LLM SFT/RL | point cloud→CAD | DeepCAD, Fusion360 | SOTA validity/accuracy/feature preservation (no numbers in abstract) |
| CADFather (2610.09127) | 2026-10-06 | agentic tool orchestration + numeric parameter refinement | mesh→CAD program | DeepCAD, Fusion360, MCB, CADENA-Bench, CADBench, BenchCAD | no comparative numbers in abstract; reports quality+validity on six benchmarks with cost/quality analysis |
| CADMAGEDDON (2611.22563) | 2026-11-17 | local agent (Qwen3.8-27B) + geometric tools | mesh→editable CAD | main reconstruction benchmarks | beats prior incl. frontier-based systems (no numbers in abstract) |
| CADonatello (2610.33575) | 2026-10-24 | part segmentation + cross-section sketch → extrude | scan→multi-part CAD | real scans, CC3D Cross-Sections | improved generalisation to noisy multi-part scans |
| CGGT (2609.14521) | 2026-09-13 | curve-grounded transformer, instance curve masks | image(s)→3D parametric curves | Wireframe-100K (100k) | "substantial" gains in accuracy/efficiency under sparse views |
| VGGT-CAD (2609.21225) | 2026-09-18 | pretrained 3D geometry prior + non-AR command decoder | single/multi-view→CAD | VideoCAD | reports gains across observation configurations (no numbers in abstract) |
| SightCAD (2610.11954) | 2026-10-08 | learned view selection + CadQuery VLM, joint training | occluded multi-view→CAD | scene-embedded DeepCAD/Fusion360, T-LESS, MP6D | +21 / +17 effective-mIoU; invalid code ≤1.5% |
| Aqua2CAD (2611.32835) | 2026-11-24 | view-conditioned point correction + completion → CAD | underwater stereo→CAD | OceanSim synthetic | −60% CD; 5 mm recovery 16.27→24.16%; 6/19→14/19 accepted |
| RealCAD (2608.30617) | 2026-08-31 | scale-redistributed command seq + contrastive alignment | image→CAD, real domain | OpenRealCAD (392 objects) | removes parameter-frequency shortcut; better real-domain accuracy |
| ConCAD (2609.34494) | 2026-09-28 | GRPO with code-level constraint + geometry rewards | image→CAD | DeepCAD, Zero2CAD | best IoU/CD; best B-rep G-CSR (constraint satisfaction) |
| ReliCAD (2609.22325) | 2026-09-16 | design spec → constraint-aware instructions → kernel GCS | text→CAD + repair | HistCAD + editing set | 99.8% validity, IoU 0.8753 |
| HiCAD (2610.15681) | 2026-10-11 | multi-task alignment + spatial-aware RL | sketch+text→CAD code | HiCAD (new) | outperforms baselines on multiple tasks (no numbers) |
| OrthoLatentCAD (2611.28646) | 2026-11-21 | orthographic spatial latents ↔ frozen CAD autoencoder queries | hand-drawn 3-view→program | Hand2CAD (215k + 1k real) | beats protocol-matched baselines incl. on real drawings |
| IterCAD (2608.24020) | 2026-08-25 | iterative revise-or-stop program repair, multi-turn RL | dimensioned ortho views→CAD | CADExpert | improves executability + fidelity over one-shot |
| CAD-WAM (2610.39306) | 2026-10-29 | world-action model: DSL actions + predicted next-state geometry | text→CAD | DeepCAD | next-state supervision −13.2% mean CD |
| Intent2CAD (2611.03449) | 2026-11-02 | supervision granularity: semantic + parametric lifting | text→CAD, editing | IntentCAD-100K / Edit-1K | invalid rate 2.39%→0.22%; 99.96% API recovery |
| GOPR-CAD (2611.11470) | 2026-11-08 | operation-graph agent + deterministic compiler | text→CAD | MHCAD (300), CADPrompt subset | 82.7% / 87.2% Structural Yield |
| Composable CAD (2611.01165) | 2026-10-31 | constraint recovery + proxy + per-part programs + rewrite | sketch→composable CAD parts | object/sketch-style suite + 2 user studies | more detailed, composable designs vs VLM-only (no numbers) |
| DrawingsDreamer (2609.35242) | 2026-09-28 | hierarchical postfix tokenisation of SVG, LLM | multi-view engineering drawing generation | drawing corpora | strong fidelity/syntax (no numbers in abstract) |
| Parametric CAD Bench v3 (2611.02659) | 2026-11-02 | native FreeCAD artifacts + programmatic verifier | agentic authoring | 100 tasks | best 61.03% mean reward; 84.66% image-to-CAD |
| RealCADBench (2609.03773) | 2026-09-03 | FreeCAD API programs | intent→program | 12,632 tasks / 19 categories | exec 0.565–0.812; Solid IoU 0.2841–0.5379 |
| CADWorld (2609.16251) | 2026-09-14 | GUI actions in FreeCAD | long-horizon computer use | 200 tasks / 11 categories | 17.5% best agent vs 87.0% expert |
| Done Is Not Correct (2611.10063) | 2026-11-06 | kernel-checked B-rep properties vs tolerance bands | agent self-verification | 13 spec tasks, 156 attempts/model | 14.1% silent failure → 3.2%; claim precision 64→96% |
| DrawScore (2611.24681) | 2026-11-18 | orthographic visible/hidden-line projection | evaluation metric + RL reward | agent outputs | local-error weight decays linearly vs (k+q)-th power |
| Blueprint2CAD (2611.02433) | 2026-11-02 | frozen encoders; drawing↔render | drawing-to-part correspondence | BlueCAD-30K (29,925) | Recall@1 65% (known view) / 43% (unknown); VLM 0.52–0.67 |
| CivilCADBench (2611.28853) | 2026-11-21 | multi-sheet CAD entities | understanding, reconstruction, design | 232 pages, 28 sets, >250k entities | >90% understanding; ~60% layers; 48% design |
| GPT-6 Astra study (2610.24451) | 2026-10-17 | general model, 4 CAD task types | understand/generate/edit/evaluate | designed test cases | practical value but invalid/uneditable outputs persist |
| VisCAD (2609.03811) | 2026-09-03 | 27B model suite + verifier | part + assembly generation | PubCADBench, RealCADBench | 0.5540 vs 0.5496 frontier; 0.5797 with verifier |
| CADEngBench† (2608.09296) | 2026-08-10 | B-rep validity + DFM + FEA | parametric design, assembly | 600 tasks + 150 body pairs | editing ≫ generating; joint grounding fails |
| FunCADBench (2610.26861) | 2026-10-19 | simulation-verified mechanisms | functional CAD synthesis | 46 mechanism families | exposes failures invisible to visual inspection |
| PhyCAD (2611.09401) | 2026-11-06 | CadQuery + CAD–CAE verifier, hierarchical GRPO | physics-aware text→CAD | new text+loads+constraints set | improves joint geometric+physical satisfaction (no numbers) |
| CNCGEN (2609.39738) | 2026-09-30 | B-rep + object-referenced operations + stock states | machining planning, toolpaths | 50k synthetic + 800 real CNC | reduces residual material and overcut vs adapted baselines |
| S2Bench (2611.28197) | 2026-11-20 | agentic scan→BIM coding | scene-level scan→engineering model | 128 scenes, 1,028 reconstructions | 96% coverage within 5 cm but 63% mIoU; ≤38% pass all checks |

---

## 4. Where the field actually moved

1. **Validity became a training objective, then a test-time service.** Earlier multi-stage pipelines deferred topology to post-processing (BRepGen-style, as characterised in HiFi-BRep†'s related work); in-window papers put manifold constraints in the decoder (HiFi-BRep†), diffuse over graph structure with SE(3) grounding (GraphCAD), or bolt a detector/repair layer onto frozen generators (WDR†). Reported valid rates on *self-selected* benchmarks now sit at 72–97%.
2. **"Valid" was problematised from below.** The tolerant-B-rep preprint shows OpenCascade 8.0.1's own validity checks accept B-reps with no realization and B-reps with two non-homeomorphic realizations (2026-11-13). Combined with DrawScore (2026-11-18) and silent-failure measurement (2026-11-06), the measurement layer is now openly ahead of the generative layer.
3. **The dominant architecture became an agent around a kernel, not a network around a dataset.** StepCAD, CADFather, CADMAGEDDON, SightCAD, GOPR-CAD, ReliCAD, CRAFT, TraceCAD†, CADENA† all generate *programs or operations* and let an OCC/FreeCAD/CadQuery kernel own geometry. The differentiator moved from the decoder to the verifier and the repair policy.
4. **Invariance and representation-choice robustness became first-class.** Canonical region graphs (2026-09-10), SO(3) equivariance (2026-11-03), spectral gauge invariance (2026-10-24) and the DeepCAD parameter-bias audit (2026-08-31) all attack the same failure: models keying on encoding artefacts rather than the solid.
5. **Data scaled in the procedural/verified direction, not just in raw count.** ARCADE-1.5M, Wireframe-100K, Hand2CAD 215k, IntentCAD-100K, CNCGEN 50k, EAGBench — all ship *programs, operations or intermediate states*, not just meshes plus captions.
6. **Failure analysis migrated into the metric.** G-CSR (constraint satisfaction from B-reps), Structural Yield, DrawScore, silent-failure rate, FEA-matched checks, mechanism simulation — five distinct 2026Q4 answers to "IoU is not engineering".
7. **Reverse engineering went real.** OpenRealCAD, CC3D Cross-Sections, occluded/embedded scenes, underwater stereo, multi-part scans: the object of study is now a noisy captured artefact, not a DeepCAD test split.

---

## 5. Open problems

1. **No shared validity oracle.** Every paper's "valid %" uses its own checker, kernel version and dataset; GraphCAD's 96.58%, UniBRep's 80.49% and HiFi-BRep's 72.20% are not comparable. The tolerant-B-rep result (2026-11-13) implies even kernel acceptance is not a solidity certificate.
2. **Watertight/manifold ≠ manufacturable.** Nothing in-window demonstrates a generative model whose outputs are guaranteed manufacturable; DFM appears only as an LLM redesign loop (2609.05559, 2026-09-03) or as a benchmark check (CADEngBench†), never as a generative guarantee.
3. **Learned geometric constraint solving is missing.** In-window systems *reward* constraint satisfaction (ConCAD), *extract* it as a metric, or *call* a kernel solver (ReliCAD). No paper proposes a learned or hybrid constraint solver; sketching remains downstream of 2D→program generation. [Search-scope caveat: arXiv cs.GR/cs.CV listings + OpenAlex queries; a solver paper in a venue not indexed by those would be missed.]
4. **Design intent vs geometry.** G-CSR, intent-preserving editing and "semantically equivalent" reconstructions are only now being formalised; RealCADBench reports no model leading on all four metrics, and Parametric CAD Bench v3 reports a different leader depending on the composite.
5. **Assemblies and mating.** Best reported assembly-constraint accuracy is 74.79% without ground-truth faces (2026-10-10); CADEngBench† and CADWorld both find joint/mating grounding is where agents fail, not shape generation.
6. **Multi-part and scan-native reconstruction.** CADonatello's contribution is largely a dataset (CC3D) because none existed; Aqua2CAD still needs "manually revised face groups" for solid assembly, i.e. a human in the loop.
7. **Scale of real, licensed industrial data.** In-window releases are synthetic (ARCADE, Hand2CAD, EAGBench), re-rendered (VideoCAD, BlueCAD-30K), or tiny-real (OpenRealCAD 392 objects, 800 CNC records). The privacy motivation for CADMAGEDDON (2026-11-17) is itself evidence that the real data cannot be pooled.
8. **Failure attribution.** Silent-failure work shows agents' self-reports are unusable (ECE 0.32); whether the residual 3.2% failures are perception, planning or kernel-tolerance problems is not yet separated.
9. **Benchmark leakage / saturation risk.** Several 2026 papers evaluate on DeepCAD test splits that have been used since 2021; StepCAD and GraphCAD introduce larger sets precisely because of this, but no cross-benchmark transfer study exists in-window.

---

## 6. Sources

All arXiv links verified by fetching the abstract page on 2026-11-25; dates are the "Submitted on" v1 date shown there.

**B-rep representation / encoders**
- 2609.11573 Learn the Solid, Not the File — https://arxiv.org/abs/2609.11573 (2026-09-10)
- 2611.05449 SO(3)-Equivariant Learning on CAD B-Reps — https://arxiv.org/abs/2611.05449 (2026-11-03)
- 2611.22903 BRepA — https://arxiv.org/abs/2611.22903 (2026-11-17)
- 2610.33484 SpectraBRep — https://arxiv.org/abs/2610.33484 (2026-10-24)
- 2610.13466 Real-world CAD segmentation benchmark — https://arxiv.org/abs/2610.13466 (2026-10-09)

**Generative B-rep**
- 2610.04092 UniBRep — https://arxiv.org/abs/2610.04092 (2026-10-02)
- 2610.30974 GraphCAD — https://arxiv.org/abs/2610.30974 (2026-10-22)
- 2608.16485 HiFi-BRep — https://arxiv.org/abs/2608.16485 (v1 2026-08-17, outside window)
- 2608.04955 WDR — https://arxiv.org/abs/2608.04955 (v1 2026-08-05, outside window)
- Tolerant B-rep solidity (Zenodo, journal article) — https://doi.org/10.5281/zenodo.24203268 (2026-11-13)
- Baselines for comparison: HoLa 2504.14257 (2025-05), BrepGen 2401.15563, SolidGen 2203.13944 (2022), AutoBrep 2512.03018 (2025-12), BrepForge 2605.19411 (2026-05)

**Reverse engineering**
- 2610.03799 StepCAD — https://arxiv.org/abs/2610.03799 (2026-10-01)
- 2610.08698 PrimitiveCAD — https://arxiv.org/abs/2610.08698 (2026-10-06)
- 2610.09127 CADFather — https://arxiv.org/abs/2610.09127 (2026-10-06)
- 2611.22563 CADMAGEDDON — https://arxiv.org/abs/2611.22563 (2026-11-17)
- 2610.33575 CADonatello — https://arxiv.org/abs/2610.33575 (2026-10-24)
- 2609.14521 CGGT / Wireframe-100K — https://arxiv.org/abs/2609.14521 (2026-09-13)
- 2609.21225 VGGT-CAD / VideoCAD — https://arxiv.org/abs/2609.21225 (2026-09-18)
- 2610.11954 SightCAD — https://arxiv.org/abs/2610.11954 (2026-10-08)
- 2611.32835 Aqua2CAD — https://arxiv.org/abs/2611.32835 (2026-11-24)
- 2608.30617 RealCAD / OpenRealCAD — https://arxiv.org/abs/2608.30617 (2026-08-31)

**Sketches, drawings, constraints**
- 2609.34494 ConCAD — https://arxiv.org/abs/2609.34494 (2026-09-28)
- 2609.22325 ReliCAD — https://arxiv.org/abs/2609.22325 (2026-09-16)
- 2610.15681 HiCAD — https://arxiv.org/abs/2610.15681 (2026-10-11)
- 2611.28646 OrthoLatentCAD / Hand2CAD — https://arxiv.org/abs/2611.28646 (2026-11-21)
- 2608.24020 IterCAD — https://arxiv.org/abs/2608.24020 (2026-08-25)
- 2610.39306 CAD-WAM — https://arxiv.org/abs/2610.39306 (2026-10-29)
- 2611.03449 Intent2CAD — https://arxiv.org/abs/2611.03449 (2026-11-02)
- 2611.11470 GOPR-CAD / MHCAD — https://arxiv.org/abs/2611.11470 (2026-11-08)
- 2611.01165 Composable CAD — https://arxiv.org/abs/2611.01165 (2026-10-31)
- 2609.35242 DrawingsDreamer — https://arxiv.org/abs/2609.35242 (2026-09-28)
- 2611.20245 From XR Sketches to CAD (position) — https://arxiv.org/abs/2611.20245 (2026-11-15)

**Benchmarks / evaluation**
- 2611.02659 Parametric CAD Bench v3 — https://arxiv.org/abs/2611.02659 (2026-11-02)
- 2609.03773 RealCADBench — https://arxiv.org/abs/2609.03773 (2026-09-03)
- 2609.16251 CADWorld — https://arxiv.org/abs/2609.16251 (2026-09-14)
- 2611.10063 Done Is Not Correct — https://arxiv.org/abs/2611.10063 (2026-11-06)
- 2611.24681 DrawScore — https://arxiv.org/abs/2611.24681 (2026-11-18)
- 2611.02433 Blueprint2CAD / BlueCAD-30K — https://arxiv.org/abs/2611.02433 (2026-11-02)
- 2611.28853 CivilCADBench — https://arxiv.org/abs/2611.28853 (2026-11-21)
- 2610.19571 LED-BENCH — https://arxiv.org/abs/2610.19571 (2026-10-14)
- 2610.24451 GPT-6 Astra CAD study — https://arxiv.org/abs/2610.24451 (2026-10-17)
- 2609.03811 VisCAD — https://arxiv.org/abs/2609.03811 (2026-09-03)
- 2608.09296 CADEngBench — https://arxiv.org/abs/2608.09296 (v1 2026-08-10, outside window)
- 2610.26861 FunCADBench — https://arxiv.org/abs/2610.26861 (2026-10-19)
- 2611.09401 PhyCAD — https://arxiv.org/abs/2611.09401 (2026-11-06)
- 2611.28197 S2Bench (scan→BIM) — https://arxiv.org/abs/2611.28197 (2026-11-20)
- 2609.39738 CNCGEN — https://arxiv.org/abs/2609.39738 (2026-09-30)
- 2610.14633 Assembly feature mate prediction — https://arxiv.org/abs/2610.14633 (2026-10-10)
- 2609.05559 LLM-aided DFM redesign — https://arxiv.org/abs/2609.05559 (2026-09-03)
- Adjacent-window context: 2608.28669 MIRAGE-CAD (2026-08-24), 2608.00799 CADENA (2026-08-01), 2608.03062 TraceCAD (2026-08-04)

**Explicitly out of scope, verified as pre-window (used only as baselines):** BrepLLM 2512.16413 (2025-12), BrepCoder 2602.22284 (2026-02), Brep2Shape 2602.07429 (2026-02), Masked BRep Autoencoder 2603.14927 (2026-03), Pointer-CAD V2 2606.29301 (2026-06), Zero-to-CAD 2604.24479 (2026-04).
