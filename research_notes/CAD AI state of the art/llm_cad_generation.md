# LLM-based and generative-AI CAD model creation — state of the art, 25 Aug – 25 Nov 2026

Scope: papers first submitted between 2026-08-25 and 2026-11-25 inclusive. Everything older is labelled **[pre-window baseline]**. All in-window entries below are arXiv preprints with no venue recorded in the arXiv metadata as of 2026-11-25 (`Comments:` field empty on every one I checked) — none can be confirmed as accepted at NeurIPS 2026 or SIGGRAPH Asia 2026 from primary sources, so venue status is "preprint" throughout.

---

## 1. Executive summary

In this window CAD generation stopped being a shape-matching problem and became an engineering-verification problem. The dominant recipe is a code-writing VLM that emits CadQuery/FreeCAD/OpenSCAD Python, wrapped in a kernel-in-the-loop agent, and trained with GRPO against rewards that are increasingly *not* Chamfer distance: extracted B-rep constraints ([ConCAD](https://arxiv.org/abs/2609.34494)), finite-element feasibility ([PhyCAD](https://arxiv.org/abs/2611.09401)), projected engineering-drawing error ([DrawScore](https://arxiv.org/abs/2611.24681)), or a symbolic constraint tree ([CIT-CAD](https://arxiv.org/abs/2609.07434)). Two structural shifts matter more than any single number: a genuine CAD-native foundation model ([VisCAD](https://arxiv.org/abs/2609.03811), 27B, ~1M-program mid-training) now edges out frontier VLMs on part-level score, and a locally hosted 27B agent ([CADMAGEDDON](https://arxiv.org/abs/2611.22563)) beats frontier image-to-CAD by a wide margin. Benchmarks moved in the opposite direction and are brutal: best GUI agent 17.5% on FreeCAD ([CADWorld](https://arxiv.org/abs/2609.16251)), 44.3/100 on professional engineering workflows ([EngiWorld](https://arxiv.org/abs/2609.37686)), 58% joint geometric-plus-physical success at best ([PhyCAD](https://arxiv.org/abs/2611.09401)), and surface IoU below 0.22 for every frontier model on industrial intents ([RealCADBench](https://arxiv.org/abs/2609.03773)).

---

## 2. Thematic findings

### 2.1 What new systems appeared, and on what representation

The field has consolidated on **executable Python CAD APIs** as the output representation; the older CAD command-sequence (DeepCAD-style) and direct B-rep tracks survive mainly in reconstruction and in generative-geometry papers.

**CadQuery as the lingua franca.** [IterCAD](https://arxiv.org/abs/2608.24020) (25 Aug 2026) generates CadQuery from dimension-annotated orthographic views. [ExpConCAD](https://arxiv.org/abs/2608.24760) (25 Aug 2026) targets *underspecified* text by inferring missing spatial constraints before emitting CadQuery. [CIT-CAD](https://arxiv.org/abs/2609.07434) (7 Sep 2026) infers a Constraint Intent Tree and uses it both as a generation scaffold and as the verification target. [Intent2CAD](https://arxiv.org/abs/2611.03449) (2 Nov 2026) emits CadQuery whose *supervision granularity* is lifted from primitive calls to semantic features plus named parameters. [SightCAD](https://arxiv.org/abs/2610.11954) (8 Oct 2026) generates CadQuery from a learned subset of feasible views. [PrimitiveCAD](https://arxiv.org/abs/2610.08698) (6 Oct 2026) does point→CadQuery with primitive-aware tokenisation.

**FreeCAD Python.** [RealCADBench](https://arxiv.org/abs/2609.03773) (3 Sep 2026) makes FreeCAD API Python the *benchmark* output format for 12,632 industrial-intent tasks; [VisCAD-M1](https://arxiv.org/abs/2609.03811) (3 Sep 2026) emits FreeCAD Python; [CADMAGEDDON](https://arxiv.org/abs/2611.22563) (17 Nov 2026) and [CADFather](https://arxiv.org/abs/2610.09127) (6 Oct 2026) reconstruct meshes into FreeCAD-compatible programs.

**OpenSCAD / other DSLs.** [CRAFT](https://arxiv.org/abs/2611.00076) (listed 16 Oct 2026) is zero-shot and carries a JSON intermediate representation of symbolic parametric expressions through to OpenSCAD, explicitly to preserve editability. [Procedura](https://arxiv.org/abs/2608.26238) (26 Aug 2026) emits parametric OpenSCAD assemblies with typed mates. [CAD-WAM](https://arxiv.org/abs/2610.39306) (29 Oct 2026) defines operation-level actions in a CAD DSL and predicts the next geometric state alongside the action.

**B-rep-native generative models remain a separate track.** [UniBRep](https://arxiv.org/abs/2610.04092) (2 Oct 2026) adapts a pretrained image-to-3D model to produce a *feature mesh* as an intermediate scaffold, then fits surfaces/curves and assembles an explicit B-rep with a CAD kernel — deliberately avoiding a fixed face-count ceiling. [GraphCAD](https://arxiv.org/abs/2610.30974) (22 Oct 2026) rejects sequence modelling for an Edge-Adjacency Graph with hybrid discrete/continuous diffusion and an SE(3)-equivariant denoiser. No in-window paper I found proposes B-rep *tokens* as a competitive representation for LLM generation; the token-vs-code debate has settled toward code for program synthesis and toward graphs/meshes for direct geometry.

**Model families.** Specialised fine-tunes are small: Qwen3-VL-2B ([ConCAD](https://arxiv.org/abs/2609.34494)), Qwen3.5-9B and Qwen3-VL-8B ([IterCAD](https://arxiv.org/abs/2608.24020)), Qwen3.5-4B as an RL testbed ([DrawScore](https://arxiv.org/abs/2611.24681)), Qwen2.5/3-3B and Ministral-3-3B ([PhyCAD](https://arxiv.org/abs/2611.09401)). The one large domain model is VisCAD-M1 at 27B. Agents are often *training-free* and lean on frozen frontier models ([CADFather](https://arxiv.org/abs/2610.09127), [GOPR-CAD](https://arxiv.org/abs/2611.11470), [CRAFT](https://arxiv.org/abs/2611.00076), [Procedura](https://arxiv.org/abs/2608.26238), [ReliCAD](https://arxiv.org/abs/2609.22325)).

### 2.2 CAD program synthesis: agents that execute, verify and repair

The agentic pattern is uniform and now well-instrumented: propose program → execute in a real kernel → measure something the kernel can measure → repair. What differs is the *feedback signal*.

- **Kernel-measurement loops.** [ReliCAD](https://arxiv.org/abs/2609.22325) (16 Sep 2026) converts requirements into a structured design specification (relations, topological dependencies, feature order), emits constraint-aware parametric instructions through an "agent-ready" kernel API, then localises errors from runtime evidence. It reports VR 99.8%, IoU 87.53, JSD 15.13 on HistCAD versus Codex-5.5-Xhigh at 98.5 / 85.76 / 16.22, with a paired t-test over 1,000 samples (t(999)=4.994, p=6.98e-7). [CADFather](https://arxiv.org/abs/2610.09127) coordinates heterogeneous proposal tools (learned + algorithmic) plus numerical parameter refinement, keeping several candidate programs alive and deciding when to stop, with no additional training.
- **Self-repair with an explicit revise/stop decision.** [IterCAD](https://arxiv.org/abs/2608.24020) makes repair *learnable*: it builds IterCAD-RS, a supervision set containing both repairable intermediate states and already-correct states, then trains in three stages (initial generation, revision learning, multi-turn RL). The paper's own ablation is informative about what does *not* work: adding revision SFT without multi-turn inference **lowers** IoU from 57.42 to 54.46 on the Qwen3.5-9B base.
- **Constraint-driven verification.** [CIT-CAD](https://arxiv.org/abs/2609.07434) extracts constraints from the generated program and diffs them against the intended tree; it reports valid-syntax gains of +3.7 to +38.6 pp and roughly doubles constraint-satisfaction rate (e.g. +90.3% relative on one backbone), with median IoU still only ~22–27% — a useful reminder that syntax validity and design-intent fidelity are far apart.
- **Graph-of-operations, no free-form code.** [GOPR-CAD](https://arxiv.org/abs/2611.11470) has an LLM act as a decision agent over *encapsulated* operations, building an operation graph that a deterministic compiler lowers to a model. This removes the long-code failure mode entirely and is training-free; it reaches 82.7% Structural Yield on its new MHCAD benchmark (300 Machinery's-Handbook-derived requirements) against 37.4% for Text2CAD, 32.7% for Text-to-CadQuery and 20.8% for NURBGen, and 87.2% on an external CADPrompt subset.
- **Multi-agent decomposition with layered recovery.** [CRAFT](https://arxiv.org/abs/2611.00076) quantifies recovery-layer usage: schema repair triggered on 7.2% of samples (100% recovery), SCAD auto-fix 0.7% (100%), VLM self-correction 80.4% triggered but only ~50% recovery, component verification 17.3% triggered. That distribution is itself a finding: cheap structural layers almost never fire, and the expensive visual layer is doing most of the work at coin-flip reliability.
- **Tool-use over geometry, not over code.** [CADFather](https://arxiv.org/abs/2610.09127) and [CADMAGEDDON](https://arxiv.org/abs/2611.22563) both argue the model should make *visual/strategic* decisions and delegate numerics to deterministic geometric tools; [MillBill](https://arxiv.org/abs/2611.22565) (17 Nov 2026) applies the same split to CAM, separating machining decisions from toolpath generation and material-removal simulation.

### 2.3 Reinforcement learning and verifiable rewards

This is where the window's most substantive technical progress sits. Pre-window RL for CAD was essentially cadrille/CAD-Coder-style GRPO with executability plus Chamfer/IoU **[pre-window baseline: [cadrille](https://arxiv.org/abs/2505.22914), 28 May 2025; CAD-Coder, NeurIPS 2025]**. In-window work attacks the reward itself.

- **Constraint rewards extracted from the B-rep.** [ConCAD](https://arxiv.org/abs/2609.34494) introduces G-CSR (Geometric Constraint Satisfaction Rate) over coaxiality, concentricity, tangency, parallelism, perpendicularity and symmetry, computed by bipartite matching of B-rep primitives. It trains GRPO on a *code-level* constraint reward plus a volumetric-IoU reward, and shows the code-level term is what makes the difference: reward on executability+IoU alone slightly *degrades* the SFT model (IoU 0.717→0.700), and using G-CSR directly as the online reward reaches only 0.702 because execution failures gate the signal. DeepCAD: IoU 0.717→0.734, CD 0.011→0.009, IR 0%, G-CSR 0.913.
- **Physics and FEA as the verifier.** [PhyCAD](https://arxiv.org/abs/2611.09401) builds a CAD–CAE pipeline over the Text-to-CadQuery corpus, keeping 77,067 designs that survive FEM, then poses *inverse* design tasks with dimensions redacted and displacement/stress/mass limits derived with a feasibility margin. Its central claim is a reward-design one: flat aggregation of heterogeneous rewards lets one criterion compensate for another, so it introduces a **Hierarchical Balanced Advantage** for GRPO that groups rollouts by verification level and ranks within level. The ablation is the cleanest evidence in the window: non-hierarchical GRPO raises valid-CAD to 98.40% but *drops* joint feasibility from 21.76% to 18.80%; hierarchical GRPO reaches 39.49% joint on the same base. Best model (Ministral-3-3B) reaches 58.05% joint vs 7.29% (Claude Opus 5 direct) and 15.51% (GPT-5.6 Sol direct).
- **Metrics as rewards, with an error-decay theory.** [DrawScore](https://arxiv.org/abs/2611.24681) formalises why IoU/CD/F-score are blind to local features: the weight of a local error decays as the (k+q)-th power of its size, where k is the integration dimension. Integrating over projected drawing curves (k=1) with a saturating penalty gives linear decay, so a misplaced hole stays visible. It validates the predicted decay orders on controlled perturbations (fitted slope within 0.2 of k+q), then uses the score as an RL reward for Qwen3.5-4B and as a *test-time verifier without 3D ground truth*.
- **Search instead of, or on top of, policy gradient.** [StepCAD](https://arxiv.org/abs/2610.03799) (1 Oct 2026) pairs a state-conditioned policy with IoU-guided tree search over local program edits and releases ARCADE-1.5M (1.5M executable programs, ≤150+ operations, 12.5M state-action transitions), reporting up to 87.2% relative IoU improvement. [CAD-WAM](https://arxiv.org/abs/2610.39306) adds next-state prediction as an auxiliary objective, cutting invalidity 0.78%→0.67% and mean CD 1.32→1.14.
- **Test-time compute / verifier scaling.** [VisCAD](https://arxiv.org/abs/2609.03811) reuses its own model as a reranker ("parallel-tts"), lifting the part-level profile average from 0.5540 to 0.5797 — the first credible verifier-scaling result in CAD, though the gain is ~5% relative. [DrawScore](https://arxiv.org/abs/2611.24681) demonstrates best-of-N selection on BenchCAD using only the input drawing, and [CADFather](https://arxiv.org/abs/2610.09127) reports cost-vs-quality trade-offs for multi-proposal agents.
- **What is missing.** No in-window paper reports a *learned* process reward model for CAD, no DPO/preference-optimisation result (all preference-like signals are GRPO with programmatic rewards), and no paper demonstrates reward-hacking resistance beyond [CAD-Judge](https://arxiv.org/abs/2508.04002)'s pre-window warning.

### 2.4 CAD-native foundation models, and zero-shot frontier performance

**A CAD foundation model now exists and is roughly at parity-plus with frontier VLMs on part-level tasks.** [VisCAD](https://arxiv.org/abs/2609.03811) (3 Sep 2026) trains VisCAD-M1 (27B) in three cumulative stages: mid-training on ~1M public CadQuery programs executed and re-rendered as multi-view intents; "robust SFT" on ~150k cleaned e-commerce/crawled product images with teacher-distilled multi-candidate programs; continual SFT on ~10k curated examples in a generate–verify–feedback loop. Result: 0.5540 average part-level profile on PubCADBench + RealCADBench versus 0.5496 for Gemini-3.1-Pro, 0.5450 GPT-5.5, 0.5430 Claude-Opus-4.8, 0.4489 Kimi-K3, 0.3199 Qwen3-VL-32B. The margin over the best frontier model is 0.0044 — inside noise for most rubrics — so the honest reading is "closes the gap and adds verifier scaling", not "beats frontier models". Its assembly half, VisCAD-H1, is a harness around a frontier VLM with BoM extraction and gated per-part planning, evaluated largely qualitatively.

**Frontier zero-shot on part generation is mediocre and metric-dependent.** [RealCADBench](https://arxiv.org/abs/2609.03773) evaluates nine models (six frontier-scale plus three open) on 1,745 industrial part tasks across text, 2D drawings, product photos and renders: executability 0.565–0.812, conditional Solid IoU 0.2841–0.5379, conditional Surface IoU 0.112–0.217. GPT-5.5 executes 93.11% of tasks but its conditional Surface IoU is 0.1393; Kimi K3 has the best IoU yet executes only 34.22%. No model leads all four metrics, and the best composite comes from a *different* model than any single-metric leader — a direct refutation of single-metric leaderboards.

**Frontier zero-shot on image-to-CAD is worse than a local 27B agent.** [CADMAGEDDON](https://arxiv.org/abs/2611.22563) reports BenchCAD IoU of 0.747 (Claude Sonnet 5.5 max), 0.730 (Opus 5.5 max), 0.706 (GPT-5.6 Sol max), 0.355 (Gemini 3.1 Pro thinking) against its own 0.999 with Qwen3.8-27B on one GPU. The mechanism is architectural, not scale: the model chooses *what* to build and *what to fix*, deterministic tools do the geometry.

**Frontier zero-shot on drawings and documents splits sharply by task.** [CivilCADBench](https://arxiv.org/abs/2611.28853) (21 Nov 2026) finds GPT-6-class models answer 89.7–95.3% of drawing-understanding questions and reach 91.7–95.5 F1 on printed content, but only ~62% of correctly placed points land on the correct CAD layer — and layer assignment is exactly what makes a file editable. [IterCAD](https://arxiv.org/abs/2608.24020) and [Ortho2CAD](https://arxiv.org/abs/2607.08891) **[pre-window, 11 Aug 2026]** both report specialised models far ahead of general VLMs on drawing→CAD.

### 2.5 Failure modes and honest negative results

The window contains an unusual amount of well-instrumented negative evidence, which is arguably its most valuable contribution.

- **Token accuracy is not geometry.** [RealCAD](https://arxiv.org/abs/2608.30617) (31 Aug 2026) shows that DeepCAD's local normalisation concentrates parameters on a few discrete values and hides scale in one factor, so models can score high parameter accuracy by exploiting frequent values. Its own fix improves command/parameter accuracy by +7.49/+14.73 pp over CADCrafter on real images **without** a corresponding mCD gain, and with a *higher* invalid ratio — because a few topology-defining parameters dominate final geometry. This is the cleanest statement in the window that the field's token metrics are misaligned with its objective.
- **Local features are invisible to IoU/CD.** [DrawScore](https://arxiv.org/abs/2611.24681) shows 1,188 valid outputs from six model/agent configurations where IoU rates outputs as near-perfect while projected-curve error exposes a misplaced hole or a slot on the wrong face; a 0.9 mm bolt-hole shift leaves surface F-score at 100% while DrawScore drops to 95.94%.
- **GUI agents fail structurally, not just perceptually.** [CADWorld](https://arxiv.org/abs/2609.16251) (200 FreeCAD tasks, 11 workflow categories, executable checks on saved artifacts): best of seven agents 17.5% versus 87.0% expert reference. Weaker agents never save an artifact; stronger ones save a readable project and then fail document structure, geometry and construction process. [EngiWorld](https://arxiv.org/abs/2609.37686) (1,301 tasks, 6 domains, 26 platforms): best EngiScore 44.3/100, only 6 of 168 multi-software attempts succeed.
- **Physics compliance is low even after RL.** [PhyCAD](https://arxiv.org/abs/2611.09401): best model reaches 58.05% joint geometric+physical success; its own limitation section concedes prompts weakly encode broader engineering intent and materials are not varied.
- **Assembly is still mostly unscoped.** [RealCADBench](https://arxiv.org/abs/2609.03773) devotes only a 25-task study (RCB-Assm25) to assemblies; [VisCAD](https://arxiv.org/abs/2609.03811) evaluates assembly largely qualitatively; [Procedura](https://arxiv.org/abs/2608.26238) evaluates assemblies with a blind VLM judge on MechBench-36 and P3D-Bench. [MUSE](https://arxiv.org/abs/2605.28579) **[pre-window, 27 May 2026]** remains the only benchmark explicitly scoring manufacturability/assemblability rubrics.
- **Deeper evaluation can make conclusions worse.** [DepthBenchCAD](https://arxiv.org/abs/2609.15122) (14 Sep 2026) shows that under a fixed budget, auditing each generated program more thoroughly reduces the number of independent generations, and model-level error can *rise*: for one system, going from 4 to 16 edit checks cut program-level MSE to zero while cost-scaled model-level error rose 69.3%; for another it fell 58.3%. It also shows three-level variance design raises interval coverage from 91.81% to 95.26%. Anyone reporting "we ran 16 edits per program" as rigor should read this.
- **Long-horizon and editability.** [GPT-6 Astra case study](https://arxiv.org/abs/2610.24451) (17 Oct 2026) finds recurring errors in freeform geometry, parameter dependencies and mating relations, and that agentic refinement "does not consistently resolve critical errors". [Intent2CAD](https://arxiv.org/abs/2611.03449) and [CRAFT](https://arxiv.org/abs/2611.00076) both show that parametric *structure* has to be supervised or engineered in — it does not emerge from better geometry.
- **B-rep validity is still ~80%, not ~99%.** [UniBRep](https://arxiv.org/abs/2610.04092): 80.49% valid B-reps on the standard DeepCAD benchmark (2,424 models, 7–30 faces); the 181-model 31+ face split is reported separately, which is the honest way to do it.

### 2.6 Head-to-head comparisons

Cross-system comparison is now possible because three papers re-score competitors with shared code.

| Benchmark | Systems compared | Result |
|---|---|---|
| DeepCAD / Fusion360 / MCB / BenchCAD / CADENA-Bench (300-part subsets) | CADENA, CADFather, StepCAD, CADFit, CADMAGEDDON | IoU 0.949/0.980/0.999 (DeepCAD), 0.905/0.960/0.993 (Fusion), 0.827/0.862/0.933 (MCB), 0.895/0.918/0.981 (CADENA-Bench); StepCAD 0.884/0.775/0.674 — [CADMAGEDDON](https://arxiv.org/abs/2611.22563) |
| BenchCAD (1,000 parts) | Claude Sonnet 5.5, Opus 5.5, GPT-5.6 Sol, Gemini 3.1 Pro, agents | 0.747 / 0.730 / 0.706 / 0.355 vs 0.999 — [CADMAGEDDON](https://arxiv.org/abs/2611.22563) |
| CADENA-Bench (3,396 parts) | CAD-Recode, cadrille, CADReasoner, CADEvolve, CADFit, CADENA-SFT/RL, CADFather | IR 0.279/0.008/0.399/0.108/0.188/0.128/0.016/0.000; IoU 0.686/0.688/0.683/0.730/0.757/0.739/0.876/0.909 — [CADFather](https://arxiv.org/abs/2610.09127) |
| DeepCAD test (single-view) | GPT-5.6-Sol, DeepSeek-V4-Pro, Qwen3-VL-2B, CAD-Coder, ReCAD, ConCAD | IR 2/4/98/2/2/0; IoU 0.599/0.466/0.160/0.662/0.723/0.734 — [ConCAD](https://arxiv.org/abs/2609.34494) |
| MHCAD (300 prompts, reference-free STEP checks) | GOPR-CAD, Text2CAD, Text-to-CadQuery, CADFusion, NURBGen, Qwen3-Coder, DeepSeek-V4 | Structural Yield 82.7 / 37.4 / 32.7 / 30.7 / 20.8 / 28.4 / 24.6 — [GOPR-CAD](https://arxiv.org/abs/2611.11470) |
| PubCADBench + RealCADBench | VisCAD-M1 vs 9 frontier/open models | 0.5540 vs 0.5496 best frontier — [VisCAD](https://arxiv.org/abs/2609.03811) |

Caveat that must travel with this table: the same baseline gets different numbers in different papers on the "same" dataset. CADFather is 0.987 on DeepCAD in its own paper (full test set) and 0.980 in CADMAGEDDON's 300-part subset; CADENA-RL is 0.876 on CADENA-Bench in CADFather's table and 0.895 in CADMAGEDDON's. Only within-paper rows are comparable.

---

## 3. Paper table (in-window)

| arXiv | Date | Venue | Representation | Model | Headline result |
|---|---|---|---|---|---|
| [2608.24020](https://arxiv.org/abs/2608.24020) | 25 Aug 2026 (v2 5 Sep) | preprint | CadQuery from orthographic views | Qwen3.5-9B, Qwen3-VL-8B; 3-stage SFT + multi-turn RL | 91.61% IoU, mean CD 0.5387, 99.33% exec (CADExpert); beats CME-CAD 80.71% |
| [2608.24760](https://arxiv.org/abs/2608.24760) | 25 Aug 2026 | preprint | CadQuery | VLM + construction-structure/experience retrieval | experience memory +11.2% VLM score (Qwen3.5-27B), +7.5% (GPT-5); verification cuts invalidity |
| [2608.26238](https://arxiv.org/abs/2608.26238) | 26 Aug 2026 | preprint | OpenSCAD procedural assembly, typed mates | frozen Gemini 3.7 Flash, no 3D training | MechBench-36 (36 many-part objects) + P3D-Bench assembly (203 cases), blind VLM judge |
| [2608.30617](https://arxiv.org/abs/2608.30617) | 31 Aug 2026 | preprint | DeepCAD command sequence | image→CAD with sim2real translation + contrastive | +7.49 pp command / +14.73 pp parameter acc over CADCrafter on real images, **no mCD gain**, higher IR |
| [2609.03773](https://arxiv.org/abs/2609.03773) | 3 Sep 2026 | preprint | FreeCAD API Python | 9 frontier + open models, benchmark | exec 0.565–0.812; Solid IoU 0.284–0.538; Surface IoU 0.112–0.217; no model leads all metrics |
| [2609.03811](https://arxiv.org/abs/2609.03811) | 3 Sep 2026 | preprint | FreeCAD Python (+ assembly harness) | VisCAD-M1 27B; ~1M-program mid-training | 0.5540 vs 0.5496 best frontier; 0.5797 with parallel-TTS verifier |
| [2609.07434](https://arxiv.org/abs/2609.07434) | 7 Sep 2026 | preprint | CadQuery + Constraint Intent Tree | Qwen3-A3B, GPT-5.4-mini + others | valid syntax +3.7…+38.6 pp; constraint satisfaction ~2× ; median IoU still ~22–27% |
| [2609.15122](https://arxiv.org/abs/2609.15122) | 14 Sep 2026 | preprint | evaluation methodology | 5 generation systems, 2 CAD environments | deeper edit auditing can raise model-level error 69.3%; coverage 91.81%→95.26% |
| [2609.15659](https://arxiv.org/abs/2609.15659) | 14 Sep 2026 | preprint | dual-volume part-level 3D (TRELLIS.2) | flow model fine-tune | part-level native 3D, first trained on agent-authored part data (adjacent, not CAD programs) |
| [2609.16251](https://arxiv.org/abs/2609.16251) | 14 Sep 2026 | preprint | FreeCAD GUI computer use | 7 agents, 200 tasks / 11 categories | best 17.5% vs 87.0% expert; failure migrates downstream as agents improve |
| [2609.22325](https://arxiv.org/abs/2609.22325) | 16 Sep 2026 | preprint | CadQuery via kernel API + design spec | agent, verification-feedback repair | HistCAD VR 99.8%, IoU 87.53, JSD 15.13 vs Codex-5.5-Xhigh 98.5/85.76/16.22 (p=6.98e-7) |
| [2609.34494](https://arxiv.org/abs/2609.34494) | 28 Sep 2026 | preprint | CadQuery | Qwen3-VL-2B, GRPO dual-granularity | DeepCAD IoU 0.734, CD 0.009, IR 0%, G-CSR 0.913; Zero2CAD IoU 0.507 |
| [2609.37686](https://arxiv.org/abs/2609.37686) | 29 Sep 2026 | preprint | professional engineering software (GUI+CLI) | 7 frontier models, 1,301 tasks / 6 domains | best EngiScore 44.3; 6/168 multi-software attempts succeed |
| [2610.03799](https://arxiv.org/abs/2610.03799) | 1 Oct 2026 | preprint | CAD program (state-conditioned actions) | policy + IoU-guided tree search; ARCADE-1.5M | up to 87.2% relative IoU improvement over strongest baseline |
| [2610.04092](https://arxiv.org/abs/2610.04092) | 2 Oct 2026 | preprint | B-rep via feature mesh + kernel fitting | pretrained image-to-3D + dual decoders | 80.49% valid B-reps; face CD 0.0345 vs CADDreamer 0.1096; >30-face split reported separately |
| [2610.08698](https://arxiv.org/abs/2610.08698) | 6 Oct 2026 | preprint | point→CadQuery tokens | LLM + primitive-aware tokeniser + RL | DCAD+CADR: mean CD 0.44, IoU 90.9, IR 0.1 (cadrille 1.37/86.6/0.9) |
| [2610.09127](https://arxiv.org/abs/2610.09127) | 6 Oct 2026 (v3 24 Nov) | preprint | FreeCAD-compatible programs from mesh | VLM agent + learned/algorithmic tools, no training | DeepCAD IoU 0.987 vs CADENA-RL 0.966; IR 0 on all sets; CADENA-Bench 0.909 |
| [2610.11954](https://arxiv.org/abs/2610.11954) | 8 Oct 2026 | preprint | CadQuery from K feasible views | DINOv2 view selector + cadrille-init Qwen2-VL 2B, joint RL | +6.4 IoU over surface-area-max view selection, K∈{1..5} |
| [2610.24451](https://arxiv.org/abs/2610.24451) | 17 Oct 2026 | preprint | CAD workflows (understand/generate/edit/evaluate) | GPT-6 Astra empirical study | plausible geometry ≠ valid/functional/editable; mating + parameter-dependency errors persist |
| [2610.26861](https://arxiv.org/abs/2610.26861) | 19 Oct 2026 | preprint | assemblies + physical simulation | frontier agents + FunCAD-Harness | 46 mechanism families; simulation feedback exposes failures invisible to renders |
| [2610.30974](https://arxiv.org/abs/2610.30974) | 22 Oct 2026 | preprint | Edge-Adjacency Graph, hybrid diffusion | SE(3)-equivariant graph denoiser | validity 96.58% vs DiGress 77.45%; models with >50 faces |
| [2610.39306](https://arxiv.org/abs/2610.39306) | 29 Oct 2026 | preprint | CAD DSL actions + latent next-state | LLM backbone + state-prediction head | IR 0.67%, mean CD 1.14; next-state head helps the error tail |
| [2611.00076](https://arxiv.org/abs/2611.00076) | listed 16 Oct 2026 | preprint | JSON IR → OpenSCAD | multi-agent, zero-shot | symbolic preservation 66.8% vs GPT-5.2 47.7%; 13.1 exposed params vs 4.2 |
| [2611.03449](https://arxiv.org/abs/2611.03449) | 2 Nov 2026 | preprint | CadQuery with semantic features + params | SFT on IntentCAD-100K (Qwen2.5-7B, Qwen3.5-9B) | IR 2.39%→0.22%, 99.96% API recovery; better zero-shot intent-preserving edits |
| [2611.09401](https://arxiv.org/abs/2611.09401) | 6 Nov 2026 | preprint | CadQuery + FEA constraints | 3B-class models, hierarchical GRPO | joint geometric+physical 21.76%→39.49% (up to 58.05%); flat GRPO *lowers* joint to 18.80% |
| [2611.11470](https://arxiv.org/abs/2611.11470) | 8 Nov 2026 | preprint | graph of encapsulated operations → compiled | LLM decision agent, training-free | MHCAD Structural Yield 82.7% vs 37.4% Text2CAD; 87.2% on CADPrompt subset |
| [2611.22563](https://arxiv.org/abs/2611.22563) | 17 Nov 2026 | preprint | FreeCAD programs from mesh | Qwen3.8-27B agent, single GPU | IoU 0.999/0.993/0.933 (DeepCAD/Fusion/MCB); BenchCAD 0.999 vs 0.747 frontier |
| [2611.22565](https://arxiv.org/abs/2611.22565) | 17 Nov 2026 | preprint | CAM operations + toolpaths | Qwen3.8-27B agent + geometric harness | 97.4% of surface within τ=0.1 mm; gouge 0.54% vs 1.50% (GPT-6 Astra), 83.0% acc for Opus 5.5 |
| [2611.24681](https://arxiv.org/abs/2611.24681) | 18 Nov 2026 | preprint | metric/verifier on projected drawing curves | Qwen3.5-4B RL + best-of-N | local-error weight decays linearly (vs cubic for IoU); exposes errors at IoU≈1; works as reward and verifier |
| [2611.28853](https://arxiv.org/abs/2611.28853) | 21 Nov 2026 | preprint | civil drawing sets → editable CAD | 7 frontier MLLMs, 232 pages / 28 sets | 89.7–95.3% understanding but only ~62% of placed points on the correct layer |

**Pre-window baselines cited above (context only):** [cadrille](https://arxiv.org/abs/2505.22914) (28 May 2025, multi-modal reconstruction + online RL); [CAD-Recode](https://arxiv.org/abs/2412.14042) (18 Dec 2024); [CADENA](https://arxiv.org/abs/2608.00799) (1 Aug 2026, stepwise reverse engineering with RL — 24 days before the window); [CADFit](https://arxiv.org/abs/2605.01171) (7 Jun 2026); [CADEvolve](https://arxiv.org/abs/2602.16317) (Feb 2026); [MUSE](https://arxiv.org/abs/2605.28579) (27 May 2026); [BenchCAD](https://arxiv.org/abs/2605.10865) (12 May 2026); [CADFS](https://arxiv.org/abs/2605.01925) (3 May 2026, FeatureScript, 15 operations); [IndustryForge-27B](https://arxiv.org/abs/2607.28050) (30 Jul 2026); [UniCAD](https://arxiv.org/abs/2606.05058) (3 Jun 2026); [ASSEMCAD](https://arxiv.org/abs/2607.05123) (6 Jul 2026); [Ortho2CAD](https://arxiv.org/abs/2607.08891) (11 Aug 2026); [Zero-to-CAD](https://arxiv.org/abs/2604.24479) (27 Apr 2026).

---

## 4. What is genuinely new vs incremental

**Genuinely new (would not have been predicted from the pre-window literature):**

1. **Reward hierarchies rather than reward sums.** PhyCAD's demonstration that adding a physics term to a flat GRPO objective *reduces* joint feasibility while raising validity is a real finding about multi-objective RL for verifiable engineering tasks, not just a CAD trick.
2. **Constraint extraction as a dense, execution-free reward.** ConCAD's G-CSR shows that relations parsed from *code* can substitute for kernel-gated signals, with the ablation proving that the kernel-gated version is worse (IoU 0.702 vs 0.734).
3. **A theory of why CAD metrics miss local features, and a metric built from it.** DrawScore's (k+q) decay law turns "IoU is bad for CAD" from folklore into a falsifiable claim, and the metric doubles as reward and as a ground-truth-free verifier.
4. **A CAD-native foundation model with verifier scaling.** VisCAD is the first 27B model trained on ~1M CAD programs that reports parity-or-better against frontier VLMs on a part-level profile, plus a ~5% relative gain from self-reranking.
5. **Agent-over-tools beating frontier end-to-end models.** CADMAGEDDON (0.999 vs ≤0.747 IoU on BenchCAD) and MillBill (97.4% in-tolerance vs 94.3% for a GPT-6 agent) both show the split "model decides, tools measure" dominating monolithic generation — with a locally hosted 27B model.
6. **Computer-use and professional-workflow benchmarks with executable artifact checks.** CADWorld and EngiWorld replace "does it look right" with "does the saved FreeCAD file satisfy constraints/CAM/FEM state", and both produce very low absolute scores.

**Incremental (real but on known trajectories):**

- More agent loops with a VLM judge and nested repair loops (CRAFT, CADFather, ExpConCAD, ReliCAD) — the recipe is CADSmith/CAD-Judge-era **[pre-window]** with better bookkeeping.
- Better tokenisation/alignment (PrimitiveCAD), more operations per program (StepCAD's ARCADE-1.5M, Intent2CAD's feature lifting), bigger synthetic corpora — scale-up along the CADEvolve/Zero-to-CAD axis.
- Graph-based B-rep diffusion (GraphCAD) is a representation improvement over sequence baselines, but unconditional/conditional B-rep diffusion is a 2022–2024 lineage (SolidGen, BrepGen, HoLa).
- Domain fine-tunes of 27B VLMs (VisCAD vs pre-window IndustryForge-27B) — the difference is training-data curation and test-time reranking, not architecture.
- GPT-6-case-study and drawing-understanding papers restate known gaps with better instrumentation.

---

## 5. Open problems

1. **Tolerances and GD&T.** Only MillBill evaluates at an engineering tolerance (τ=0.1 mm, surface-area-in-tolerance). No in-window paper generates or verifies GD&T callouts, fits, or surface finish. This is the largest gap between "CAD generation" and "manufacturing".
2. **Assemblies.** No benchmark with more than 25 assembly tasks and executable checks (RealCADBench's RCB-Assm25); VisCAD-H1 and Procedura rely on judges. Mate validity, kinematic function and interference are checked only in FunCAD's simulation harness for 46 mechanism families.
3. **Parametric editability is measured, not solved.** CRAFT reports symbolic preservation 66.8%; Intent2CAD reports API/relation recovery; neither reports a *downstream edit success* rate against a specification after a nontrivial change, and CADWorld shows agents losing parametric structure in real FreeCAD documents.
4. **Topological validity plateaus.** 80.49% valid B-reps (UniBRep) and 0.1–0.7% invalid programs on reconstruction benchmarks are different regimes; nothing reports validity on freeform/loft/sweep-heavy industrial parts at scale.
5. **Long-horizon reliability.** CADWorld's "death-loop" pattern and EngiWorld's 3.6% multi-software success say the bottleneck has moved from perception to state/strategy maintenance across tools.
6. **Reward hacking and verifier robustness.** All in-window rewards are programmatic and deterministic, which is good, but none reports adversarial pressure; CAD-Judge's pre-window warning stands unaddressed.
7. **Data distribution.** Every dataset in the window is sketch-extrude or CadQuery-API dominated; freeform surfaces (NURBS/loft/sweep) appear only in NURBGen **[pre-window]** and in negative results (GPT-6 freeform errors).
8. **Comparability.** No shared evaluation harness across papers; per-paper re-scoring changes baseline numbers by up to 0.02 IoU on the same benchmark, and DepthBenchCAD shows even the *depth* of evaluation can flip conclusions.

---

## 6. Source list

In-window (all arXiv preprints, no venue listed as of 2026-11-25):
- 2608.24020 — IterCAD: Iterative Program Repair for CAD Code Generation from Orthographic Views — https://arxiv.org/abs/2608.24020
- 2608.24760 — ExpConCAD: Experience-Guided Text-to-CAD Generation from Shape Descriptions with Implicit Spatial Constraints — https://arxiv.org/abs/2608.24760
- 2608.26238 — Procedura: Agentic 3D Modeling with Procedural Control — https://arxiv.org/abs/2608.26238
- 2608.30617 — RealCAD: Towards Real-World Image-to-CAD Reconstruction under Domain Shift and Parameter Bias — https://arxiv.org/abs/2608.30617
- 2609.03773 — RealCADBench: Benchmarking Parametric CAD Modeling from Industrial Design Intents — https://arxiv.org/abs/2609.03773
- 2609.03811 — VisCAD: A Foundation Model Suite with Multimodal Industrial CAD Intelligence — https://arxiv.org/abs/2609.03811
- 2609.07434 — CIT-CAD: Constraint Intent Tree-based CAD Code Generation and Verification — https://arxiv.org/abs/2609.07434
- 2609.15122 — DepthBenchCAD: When Does Deeper Auditing Yield More Reliable Conclusions? — https://arxiv.org/abs/2609.15122
- 2609.15659 — KaiNinja: Extending Native 3D Generators to the Part Level — https://arxiv.org/abs/2609.15659
- 2609.16251 — CADWorld: Computer-Use Benchmark for Long-Horizon Computer-Aided Design — https://arxiv.org/abs/2609.16251
- 2609.22325 — ReliCAD: From Uncertain LLM Generation to Reliable Parametric CAD Modeling — https://arxiv.org/abs/2609.22325
- 2609.34494 — ConCAD: Constraint-Aware Image-to-CAD Generation with Dual-Granularity Rewards — https://arxiv.org/abs/2609.34494
- 2609.37686 — EngiWorld: What Can Frontier Agents Deliver in Professional Engineering Environments? — https://arxiv.org/abs/2609.37686
- 2610.03799 — StepCAD: Mesh-to-CAD Code Generation via LLM Policy and Geometry-Guided Search — https://arxiv.org/abs/2610.03799
- 2610.04092 — UniBRep: Learning Unified Geometry and Topology for Image-conditioned B-Rep Generation — https://arxiv.org/abs/2610.04092
- 2610.08698 — PrimitiveCAD: LLM-Based Point-to-CAD Reconstruction with Primitive-Aware Tokenization — https://arxiv.org/abs/2610.08698
- 2610.09127 — CADFather: Autonomous CAD Reconstruction through Coordinated Tool Use — https://arxiv.org/abs/2610.09127
- 2610.11954 — Look Where You Can: Active View Selection for CAD Reconstruction under Occlusion (SightCAD) — https://arxiv.org/abs/2610.11954
- 2610.24451 — Assessing the CAD Capabilities of General-Purpose AI Models: A Case Study of GPT-6 Astra — https://arxiv.org/abs/2610.24451
- 2610.26861 — Can It Actually Work? Synthesizing Functional CAD Mechanisms — https://arxiv.org/abs/2610.26861
- 2610.30974 — GraphCAD: Geometry-Aware Diffusion on Edge-Adjacency Graphs for CAD Generation — https://arxiv.org/abs/2610.30974
- 2610.39306 — CAD-WAM: Anticipating Geometry for Text-to-CAD Generation — https://arxiv.org/abs/2610.39306
- 2611.00076 — CRAFT: Corrective and Robust Multi-Agent Framework for Text-to-Parametric CAD — https://arxiv.org/abs/2611.00076
- 2611.03449 — Intent2CAD: How Semantic-Parametric Supervision Shapes Text-to-CAD Generation — https://arxiv.org/abs/2611.03449
- 2611.09401 — PhyCAD: Physics-Aware Text-to-CAD Generation via Hierarchical Reinforcement Learning — https://arxiv.org/abs/2611.09401
- 2611.11470 — GOPR-CAD: Graph-of-Operations Progressive Reasoning for CAD Generation — https://arxiv.org/abs/2611.11470
- 2611.22563 — CADMAGEDDON: High-Fidelity CAD Reconstruction with Local Inference — https://arxiv.org/abs/2611.22563
- 2611.22565 — MillBill: A Machining Agent with Geometric Feedback — https://arxiv.org/abs/2611.22565
- 2611.24681 — DrawScore: Evaluating Generated CAD Models against Engineering Drawings — https://arxiv.org/abs/2611.24681
- 2611.28853 — CivilCADBench: Benchmarking Multimodal LLMs for Understanding, Reconstructing, and Designing Civil Engineering Drawings — https://arxiv.org/abs/2611.28853

Pre-window (context / baselines only):
- 2505.22914 — cadrille: Multi-modal CAD Reconstruction with Online Reinforcement Learning — 28 May 2025 — https://arxiv.org/abs/2505.22914
- 2412.14042 — CAD-Recode: Reverse Engineering CAD Code from Point Clouds — 18 Dec 2024 — https://arxiv.org/abs/2412.14042
- 2608.00799 — CADENA: Stepwise CAD Reverse Engineering — 1 Aug 2026 — https://arxiv.org/abs/2608.00799
- 2605.01171 — CADFit: Precise Mesh-to-CAD Program Generation with Hybrid Optimization — 7 Jun 2026 — https://arxiv.org/abs/2605.01171
- 2602.16317 — CADEvolve: Creating Realistic CAD via Program Evolution — Feb 2026 — https://arxiv.org/abs/2602.16317
- 2605.28579 — MUSE: Benchmarking Manufacturable, Functional, and Assemblable Text-to-CAD Generation — 27 May 2026 — https://arxiv.org/abs/2605.28579
- 2605.10865 — BenchCAD: A Comprehensive, Industry-Standard Benchmark for Programmatic CAD — 12 May 2026 — https://arxiv.org/abs/2605.10865
- 2605.01925 — CADFS: A Big CAD Program Dataset and Framework for CAD with LLMs — 3 May 2026 — https://arxiv.org/abs/2605.01925
- 2607.28050 — IndustryForge-27B: A Domain-Enhanced Multimodal Foundation Model for Industrial CAD — 30 Jul 2026 — https://arxiv.org/abs/2607.28050
- 2606.05058 — UniCAD: A Unified Benchmark and Universal Model for Multi-Modal Multi-Task CAD — 3 Jun 2026 — https://arxiv.org/abs/2606.05058
- 2607.05123 — ASSEMCAD: Production-Ready CAD Assembly Generation from Natural Language — 6 Jul 2026 — https://arxiv.org/abs/2607.05123
- 2607.08891 — Ortho2CAD: 3D CAD generation from orthographic drawings using VLMs — 11 Aug 2026 — https://arxiv.org/abs/2607.08891
- 2604.24479 — Zero-to-CAD: Agentic Synthesis of Interpretable CAD Programs at Million-Scale — 27 Apr 2026 — https://arxiv.org/abs/2604.24479
- 2508.04002 — CAD-Judge: Toward Efficient Morphological Grading and Verification for Text-to-CAD — 6 Aug 2025 — https://arxiv.org/abs/2508.04002
- 2505.19713 — CAD-Coder (text-to-CAD with chain-of-thought and geometric reward), NeurIPS 2025 — https://arxiv.org/abs/2505.19713
- 2409.17106 — Text2CAD, NeurIPS 2024 — https://arxiv.org/abs/2409.17106

---

## 7. Method and reliability notes

- Discovery: Hugging Face daily-papers search (`hf papers search`) across ~20 query variants, filtered to `published_at` in [2026-08-20, 2026-11-25]; arXiv abs pages and arXiv HTML (v1) for full text; arXiv API for date-bounded sweeps. The arXiv API and `arxiv.org/search` returned HTTP 429 for part of the session, and Semantic Scholar's API was rate-limited, so **coverage is not exhaustive** — notably cs.SE-only and cs.GR-only venues (SIGGRAPH Asia 2026 proceedings, CAD/JCISE) were not systematically enumerated.
- Every number above was read from the paper body (results section or table), not from an abstract, except where the abstract is the only source (StepCAD's "87.2% relative IoU" figure is abstract-only).
- Venue status: I checked the arXiv `Comments:` field for all 30 in-window IDs on 2026-11-25; none recorded a venue. Any claim that one of these is "accepted at NeurIPS 2026 / SIGGRAPH Asia 2026" is **[unverified]**.
- Several frontier models named in these papers (GPT-5.6 Sol, GPT-6 Astra, Claude Opus 5 / 4.8, DeepSeek-V4-Pro, Kimi K3, Qwen3.8-27B, Gemini 3.1 Pro) are used as baselines by the authors. I did not independently verify their existence or capabilities; treat them as author-reported.
- Two internal inconsistencies I could not resolve: (a) arXiv 2611.00076 carries a November ID but its HTML header states "16 Oct 2026"; I report the header date and flag it. (b) "ReCAD", a baseline in ConCAD's DeepCAD table (IoU 0.723), has no arXiv ID in the paper's reference list as extracted — **[unverified]**.
