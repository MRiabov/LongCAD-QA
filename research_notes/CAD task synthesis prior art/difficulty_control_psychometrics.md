# Controlling and measuring task difficulty in synthetic benchmarks and assessments

Scope note for the writer: this maps prior art only. The design under check is
`plans/nov-19/03b-task-construction-design.md`: a synthetic generator that builds a
chain of narrowing "clues" over a candidate-answer set, with
`step_count` (chain length) as the sanctioned difficulty measure, and a proposed
second measure `clue_stratum` S0–S5 (attribute lookup → single measurement → relation
traversal → selection/aggregation → derived comparison → before/after state), plus
answer strata A0–A3.

The single most important distinction running through these notes:
**axes that are assumed monotone vs axes that were measured against accuracy.**
I flag every item as ASSUMED / VALIDATED / CONTRADICTED where the source allows.

---

## Q1. Compositional-generalisation benchmarks: how is depth defined, and is it validated as monotone in accuracy?

### Takeaway
Depth/length is the dominant difficulty axis in synthetic compositional benchmarks, and
in most of them accuracy *is* empirically monotone in depth **within the generator's own
distribution**. But the depth measure is almost always a surface count of the generated
sequence (hops, clauses, nesting depth, action count), never a per-step derivation
cost, and monotonicity is a *reported finding*, not a property the benchmark guarantees.

### Cited Findings
- **SCAN** (Lake & Baroni 2018, ICML, arXiv:1711.00350) splits "length": train on short
  action sequences, test on longer ones. The gSCAN paper states "length generalization is
  entirely unsolved for SCAN" — [gSCAN, NeurIPS 2020](https://proceedings.neurips.cc/paper/2020/file/e5a90182cc81e12ab5e72d66e0b46fe3-Paper.pdf).
  VALIDATED (accuracy collapses with length).
- SCAN* length split accuracy curves (train on `0 < l ≤ L`, test on `L < l ≤ 2L`) are
  plotted as exact-match vs length L; augmentation shifts the curve but the downward
  trend with length holds — [Data Factors for Better Compositional Generalization, EMNLP 2023](https://aclanthology.org/2023.emnlp-main.898.pdf). VALIDATED.
- **COGS** (Kim & Linzen 2020, EMNLP): OOD structural-generalisation splits score 16–35%
  mean accuracy vs 96–99% in-distribution; run-to-run seed variance alone is 6–8 points
  — [COGS, EMNLP 2020](https://aclanthology.org/2020.emnlp-main.731.pdf). The axis is
  *split type* (structural vs lexical), not a scalar depth. VALIDATED as a gap, not as a
  monotone ladder.
- **gSCAN** (Ruis et al., NeurIPS 2020) defines eight named splits (adverb_1/2,
  situational_1/2, visual, visual_easier, contextual) plus a separate
  `target_length_split`; baseline models fail all but one split
  — [gSCAN](https://proceedings.neurips.cc/paper/2020/file/e5a90182cc81e12ab5e72d66e0b46fe3-Paper.pdf).
  Splits are categorical conditions, not a graded scale. ASSUMED ordering between splits.
- **ReaSCAN** (Wu et al., NeurIPS 2021 D&B) grades commands by *number of relative
  clauses*: P1 Simple, P2 1-relative-clause, P3 2-relative-clauses, P4 3-relative-clauses
  — [ReaSCAN](https://datasets-benchmarks-proceedings.neurips.cc/paper/2021/file/2838023a778dfaecdc212708f721b788-Paper-round1.pdf).
  M-LSTM exact match: 93.39 → 60.68 → 53.08 (a 43.65% drop Simple→2-relative-clauses);
  GCN-LSTM: 98.06 → 97.25 → 96.80 (1.03% drop). **Monotone for one architecture, flat for
  another.** VALIDATED only architecture-conditionally.
- ReaSCAN also shows the clause axis is *not* the whole story: "when we resample shape
  worlds with only random distractors, the performance of both models increases… 2-relative-clauses
  drops less than 4% compared to the Simple conditions". Distractor *difficulty* (hard vs
  random negatives), not clause count, drove most of the gap. CONTRADICTS a
  single-axis reading.
- **CLUTRR** (Sinha et al., EMNLP 2019) defines difficulty as relation-chain length k
  (hops), k = 2..10: "the performance of all models degrades monotonically as we increase
  the length of the test clauses" — [CLUTRR](https://aclanthology.org/D19-1458.pdf).
  Human AMT annotators: >70% for k ≤ 3, 40–50% for k > 3. VALIDATED, both for models and
  humans.
- **CFQ** (Keysers et al., ICLR 2020, arXiv:1912.09713) replaces length with a
  *distributional* structural measure: **compound divergence** D_C between train and test
  compound distributions, minimised atom divergence D_A. Splits are generated to hit a
  target compound divergence (MCD1/2/3), and accuracy is plotted *against* compound
  divergence — [CFQ](https://arxiv.org/pdf/1912.09713). This is the clearest precedent for
  a difficulty axis that is a property of the *structure of the item set*, computed by the
  generator, rather than a surface count. VALIDATED (accuracy falls as D_C rises).
- **Dyck languages**: depth and length are separable axes, and both are validated.
  Bhattamishra et al. (COLING 2020) train on length [2,50] and test on [52,100]:
  Transformer Dyck-2 95.1 → 21.8; with depth capped at 10, Transformer Dyck-2 goes
  99.9 → 92.1 (length alone is much less damaging than unbounded depth)
  — [COLING 2020](https://aclanthology.org/2020.coling-main.129.pdf). VALIDATED, and
  explicitly a *two-axis* (depth × length) design.
- Ebrahimi et al. (Findings EMNLP 2020) report the same shape for self-attention:
  Dyck-2, SA+ 93.34 at length 76–100 → 58.82 at 102–126
  — [Findings EMNLP 2020](https://aclanthology.org/2020.findings-emnlp.384.pdf). VALIDATED.
- **MATH** (Hendrycks et al., NeurIPS 2021 D&B) labels problems level 1–5 "following
  AoPS" (AMC 8 early problems ≈ 1, AIME ≈ 5). GPT-2 1.5B: ~15% at level 1, ~4% at level 5
  — [MATH](https://arxiv.org/html/2103.03874). VALIDATED for that model, but the label is
  a human competition-provenance judgement, not a structural computation.
- **CAUTION / NEGATIVE FINDING**: "The Impact of Depth on Compositional Generalization in
  Transformer Language Models" (Petty et al., NAACL 2024) is about *model* depth (layer
  count), not task depth — [NAACL 2024](https://aclanthology.org/2024.naacl-main.402.pdf).
  Do not cite it as task-depth evidence; the title is a trap.

### Inferences
- Every "validated monotone" result above holds *inside one generator with everything
  else held fixed*. None of them establishes that the count is monotone across generators
  or across model families — ReaSCAN's architecture split is the direct counter-example.
- The field's default depth measure is the count of surface units in the generated
  artefact (hops, clauses, brackets, actions). A per-step *derivation cost* is not the
  norm; CFQ's compound divergence is the closest thing to a structural (non-surface)
  measure, and it is a property of the split, not of an item.
- Dyck is the only widely used benchmark where depth and length are explicitly crossed as
  two independent axes with separate generalisation curves.

### Gaps
- No source found that reports a *within-item* per-step difficulty annotation for a
  compositional benchmark (i.e. "clue 3 of 5 is harder than clue 1"). Depth is always
  aggregated to the item.
- MuSR (multi-step soft reasoning, step count × distractor count) was searched but no
  primary source was retrieved; treat as unverified.
- RobustFill (Devlin et al., ICML 2017) and List Functions were located only as PDFs
  without usable difficulty-axis excerpts; not characterised here.

---

## Q2. Is "number of steps" insufficient? What richer structural measures exist?

### Takeaway
Yes — there is direct, quantitative evidence that step count is a poor *cross-dataset*
difficulty proxy and that orthogonal axes (distractor density, intrinsic clause
complexity, semantic distance, working-memory load) carry independent variance. The most
useful result for the design: IRT-derived item difficulty correlates weakly or not at all
with human/step-count difficulty metrics, while *within* a controlled generator step count
is strongly monotone.

### Cited Findings
- **The strongest negative result**: "most datasets show very little to no positive
  correlation between IRT difficulty scores and human-based metrics", where the human
  metrics examined include "the number of reasoning steps for math datasets (GSM8K &
  MATH)" — [Revisiting Generalization Across Difficulty Levels: It's Not So Easy, EACL 2026](https://aclanthology.org/2026.eacl-long.330.pdf).
  The same paper: "Difficulty is not a universally agreed-upon metric; it is inherently
  relative, subjective, and language model-dependent." CONTRADICTS step count as a
  general difficulty measure.
- Same paper, on method: existing work relies on "heuristics such as question length and
  number of reasoning steps required to answer the task" — i.e. the field itself
  characterises step count as a heuristic, not a measurement.
- **GSM-Symbolic** (Mirzadeh et al., ICLR 2025): "performance significantly deteriorates
  as the number of clauses in a question increases", and models vary on re-instantiations
  that change only the numbers — [GSM-Symbolic](https://proceedings.iclr.cc/paper_files/paper/2025/file/ec2e7a896f8250986b3907f57621ce94-Paper-Conference.pdf).
  The generator has explicit variants GSM-M1 (remove a clause), GSM-P1/P2 (add one/two
  clauses) — [ICLR blogpost summary](https://iclr-blogposts.github.io/2025/blog/towards-more-rigorous-llm-evals).
  VALIDATED for clause count; but the paper's headline is that *non-structural*
  perturbations also move accuracy a lot.
- **GSM-Noise** (Findings ACL 2026) gives the distractor axis a number: LLaMA3.1-72B CoT
  accuracy 77.27% at 0% irrelevant information → 68.64% at 1.0 noise rate; LLaMA3.2-3B
  22.95% → 15.54% — [GSM-Noise](https://aclanthology.org/2026.findings-acl.1748.pdf).
  VALIDATED: irrelevant-context density is a difficulty axis independent of step count.
- **CogniLoad** (ICLR 2026) is the closest existing design to the proposal. It is a
  synthetic NL logic-puzzle benchmark with **three independently tunable axes**:
  intrinsic difficulty `d` ("number of interacting entities, attributes, and logical
  clauses"), distractor-to-signal ratio `ρ`, and task length `N`
  — [CogniLoad](https://proceedings.iclr.cc/paper_files/paper/2026/file/10b7e27c8eb9571fbbd2ae6a9f8c3855-Paper-Conference.pdf).
  Explicit motivation: "Existing LLM reasoning benchmarks… typically manipulate only one
  dimension without systematic, independent control over the others." Across 22 models:
  task length is the dominant constraint; tolerance to intrinsic complexity varies by
  model; responses to distractor ratio are **U-shaped**. VALIDATED, all three axes.
- **GRADE** (Findings EMNLP 2025) models difficulty on "two orthogonal dimensions:
  (1) reasoning depth, defined by the number of inference steps (hops), and (2) semantic
  distance between the query and its supporting evidence", and reports "error rates
  strongly correlate with our difficulty measures, validating their diagnostic utility"
  — [GRADE](https://aclanthology.org/2025.findings-emnlp.236.pdf). VALIDATED, 2-axis.
  GRADE also criticises prior work for defining hops "merely in terms of the number of
  retrieved evidence chunks, rather than the logical compositionality of the reasoning
  required".
- **Long Reasoning Benchmark** (Findings EMNLP 2026) is the counterweight: "Accuracy
  decreases as the expected number of reasoning steps increases, following a strong
  linear trend with respect to the logarithm of steps. For reasoning models like GPT-5 and
  Claude Opus 4.5, R² > 0.96" — [LRB](https://aclanthology.org/2026.findings-emnlp.120.pdf).
  VALIDATED, but only for the generator's own step-count definition, and only for
  reasoning-tuned models.
- **Performative Thinking?** (arXiv:2509.07339) trains transformers on A* search traces
  "where the number of operations required to solve a maze problem provides a precise and
  verifiable measure of problem complexity", and finds the CoT-length/complexity
  correlation brittle — [arXiv](https://arxiv.org/html/2509.07339v1). Relevant as a
  methodology: a *verifiable* operation count as ground truth complexity.
- **When More is Less** (ICLR 2026): "longer is not always better" — longer CoT degrades
  accuracy past a point — [ICLR 2026](https://proceedings.iclr.cc/paper_files/paper/2026/file/ce916251b4fe04f54f99c8d304d68877-Paper-Conference.pdf).
  **Think Deep, Not Just Long** (ICML 2026): "raw token counts are unreliable proxies for
  reasoning quality" — [PMLR v306](https://proceedings.mlr.press/v306/chen26di.html).
  CONTRADICTS length-as-difficulty at the trace level.
- **Token complexity** (arXiv:2503.01141): "Token complexity alone can predict the
  performance of CoT prompting strategies with 94% accuracy. It serves as a robust
  measure of reasoning task difficulty" — [arXiv](https://arxiv.org/html/2503.01141).
  Partially supports a length-like measure, at the *response* level.
- **"The Illusion of Thinking"** (Shojaee et al. 2025) reports accuracy collapse beyond
  complexity thresholds on planning puzzles; the rebuttal argues the collapse is an
  artefact of output-token limits — [Lawsen comment, arXiv:2506.09250](https://arxiv.org/pdf/2506.09250v2).
  A cautionary case: a "complexity threshold" can be an instrumentation artefact.
- **Shortcut/spurious-cue literature**: LLMs exploit surface shortcuts in benchmark data,
  with accuracy drops >40% under some shortcut manipulations
  — [Do LLMs Overcome Shortcut Learning?, EMNLP 2024](https://aclanthology.org/2024.emnlp-main.679.pdf).
  Relevant because a generator's difficulty axis can be confounded with a shortcut the
  model uses instead of doing the derivation.

### Inferences
- The literature supports a two-part claim, not a one-part one: (i) inside a fixed
  generator, a well-defined structural count is usually monotone in accuracy; (ii) across
  datasets and across human-vs-model judgements, count-based difficulty does not transfer.
  A benchmark that reports only a within-generator count is therefore in the same
  epistemic position as SCAN/CLUTRR — defensible but narrow.
- The recurring richer measures are: number of interacting entities/attributes
  (CogniLoad `d`), distractor density/ratio (CogniLoad `ρ`, GSM-Noise, ReaSCAN hard vs
  random negatives), semantic distance between question and evidence (GRADE), compound
  divergence (CFQ), and depth-as-nesting vs length-as-token-count (Dyck). None of these is
  a per-step derivation cost.

### Gaps
- No source found that directly tests "does adding a second, per-step structural axis
  improve prediction of model accuracy beyond step count?" — the closest is GRADE, which
  shows both of its axes correlate with error rate but does not report incremental
  variance over a step-count-only model.
- No source found that names "step-count is a poor proxy" as a standalone thesis; the
  claim is always a by-product of a paper doing something else.

---

## Q3. Item Response Theory and LLM evaluation: what does it give that a structural grid does not?

### Takeaway
IRT gives a *response-derived, model-relative* difficulty and a discrimination parameter
per item, plus the machinery for adaptive/efficient testing and for detecting bad items.
A structural grid gives an *a priori, model-independent* description that can be used at
generation time. They answer different questions, and the literature shows they can
disagree sharply — which is the empirical justification for keeping both.

### Cited Findings
- **ATLAS** (PMLR v306, 2026): IRT-based adaptive testing with Fisher-information-guided
  item selection; "reduces the number of required items by up to 90% while maintaining
  measurement precision… matches whole-bank ability estimates using only 41 items
  (0.157 MAE) on HellaSwag (5,600 items)" — [ATLAS](https://proceedings.mlr.press/v306/li26fx.html).
- **tinyBenchmarks** (Maia Polo et al., ICML 2024): IRT-based subsetting; "to accurately
  estimate the performance of an LLM on MMLU… it is sufficient to evaluate this LLM on
  [100 examples]" — [PMLR v235](https://proceedings.mlr.press/v235/maia-polo24a.html).
- **Easy2Hard-Bench** (NeurIPS 2024 D&B) assigns continuous difficulty with IRT and
  Glicko-2 from human/leaderboard response data, and validates against human pairwise
  judgements: matching accuracy 0.942 ± 0.046 (E2H-GSM8K), 0.737 ± 0.047 (ARC),
  0.734 ± 0.040 (Winogrande); IRT beat GPT-4-based difficulty estimates on all three
  — [Easy2Hard-Bench](https://proceedings.neurips.cc/paper_files/paper/2024/file/4e6f22305275966513990f53cec908e0-Paper-Datasets_and_Benchmarks_Track.pdf).
- **IRT difficulty is not human difficulty**: Spearman correlations between IRT and
  human-based metrics are "very little to no positive correlation" for most datasets;
  "what makes a task difficult for language models differs from what humans consider a
  hard question" — [EACL 2026](https://aclanthology.org/2026.eacl-long.330.pdf).
- **Cautionary methods result**: "Can We Trust Item Response Theory for AI Evaluation?"
  (arXiv:2607.15190) — AI benchmarks have "fewer than 100 [models] while the number of
  items can reach tens of thousands", the inverse of the psychometric regime; across
  18,000 simulation runs, "classical estimators can become computationally infeasible for
  large benchmarks, whereas scalable estimators can produce unreliable item-level and
  ranking inferences with small or non-normally distributed model sets"
  — [arXiv](https://arxiv.org/html/2607.15190v3).
- **IRT as benchmark audit**: an IRT-based indicator surfaces mislabelled items "at 95%
  precision in the top 200, across 114 models on seven preference and multiple-choice
  benchmarks" — [Auditing LLM Benchmarks with IRT, EMNLP 2026](https://aclanthology.org/2026.emnlp-main.775.pdf).
- **PSN-IRT** finds benchmarks "suffer from widespread saturation and insufficient
  difficulty ceilings" and exhibit contamination — [Lost in Benchmarks?, arXiv:2505.15055](https://arxiv.org/html/2505.15055v2).
- **Cross-lingual stability** of IRT parameters: "item difficulty emerges as the most
  stable parameter followed by guessing and then discrimination"
  — [Findings EMNLP 2026](https://aclanthology.org/2026.findings-emnlp.1889.pdf).
  Relevant if the design wants a stable per-item number.
- **Extensible calibration**: multidimensional IRT plus a small anchor set and fixed
  parameter calibration lets a benchmark suite grow while preserving scale
  — [Growing Pains, arXiv:2604.12843](https://arxiv.org/html/2604.12843v3).
- **Model–item interaction**: LSIRM diagnoses cases where models with similar aggregate
  scores respond differently to the same items
  — [arXiv:2611.02432](https://arxiv.org/html/2611.02432). This is the formal version of
  "an LLM that fails S3 selection is different from one that fails long S0 chains".
- IRT redundancy analysis: Rasch/2PL/LogisticFM fitted to 42–91 models × 500–3,316 items
  on six benchmarks to estimate how many items are actually needed
  — [Stanford CS321M report](https://aimslab.stanford.edu/cs321m-projects/Ramprasath2026.pdf).

### Inferences
- IRT supplies exactly the two quantities a structural grid cannot: (a) an empirical
  difficulty `b` on a common scale, and (b) a discrimination `a` that says whether the
  item separates strong from weak models at all. A cell in a `(step_count, max_stratum)`
  grid could be perfectly populated and still contain only zero-discrimination items.
- Conversely, IRT is unusable at generation time (it needs response data), is unstable in
  the small-model-count regime, and — per the EACL 2026 result — measures something
  different from human/structural difficulty. The two are complementary, not competing.
- The design's `D9` ("Equal first, then calibrate against LLM model results") is, in IRT
  vocabulary, a plan to move from an assumed equal-weight structural scale to an
  empirically calibrated one — which is precisely the LLTM/Q-matrix programme in Q4.

### Gaps
- No source found that fits IRT *within cells of a structural grid* to test whether the
  grid cells are psychometrically homogeneous. That is the natural validation experiment
  and it appears to be unclaimed.

---

## Q4. Cognitive/psychometric task analysis: are there validated feature-based difficulty models?

### Takeaway
Yes — this is the strongest body of precedent for the design's core move. Embretson's
cognitive design system plus the Linear Logistic Test Model (LLTM) is a formal,
decades-old method for predicting item difficulty from a weighted sum of hypothesised
cognitive operations, with a Q-matrix as the item × operation incidence matrix. It also
supplies the vocabulary the design needs: *radicals* (features that should affect
difficulty) vs *incidentals* (surface features that should not).

### Cited Findings
- **LLTM** (Fischer, 1973): "developed… for binary response data to predict item
  difficulty from variables representing sources of processing difficulty"; later
  extended to the linear logistic partial credit model — [Large-scale Assessments in Education, 2023](https://link.springer.com/article/10.1186/s40536-023-00158-8).
- LLTM decomposes the Rasch item parameter into a linear combination of cognitive
  operation weights: difficulty = Σ(operation cost × Q-matrix weight). Validation is by
  (1) likelihood-ratio test of LLTM vs Rasch and (2) correlation between Rasch item
  parameters and LLTM-reconstructed parameters — [Baghaei & Hohensinn, Frontiers in Psychology 2017](https://www.frontiersin.org/journals/psychology/articles/10.3389/fpsyg.2017.00897/full).
- Original empirical claim: "the psychological complexity of problems in elementary
  differential calculus… can be approximately explained through the assumption of seven
  psychologically meaningful operations" — [Fischer 1973, Acta Psychologica](https://www.sciencedirect.com/science/article/pii/0001691873900036).
- **Q-matrix quality matters**: expert-defined Q-matrix R² = 0.528 vs LLM-assisted
  Q-matrix R² = 0.815 (RMSD 0.507, r = 0.906 with Rasch parameters) on an operational
  item bank — [Gorbacheva et al., Practical Assessment, Research & Evaluation 31(1)](https://publications.hse.ru/pubs/share/direct/1205345166.pdf).
- **Radicals and incidentals**: the AIG literature recommends "evaluating the status of
  radicals and incidentals by means of explanatory item response theory modeling… the
  radicals and corresponding cognitive processes should be able to account for a large
  percentage of the variance in [difficulty]" — [AIG critical review, J. Intelligence 2025](https://www.mdpi.com/2079-3200/13/8/102).
- The cognitive design system "aims at understanding the cognitive processes… and
  identify the stimulus features that affect these cognitive processes"; "when new items
  are generated, their difficulty levels can be modeled and predicted on the basis of
  these features" — [Frontiers in Psychology 2019](https://www.frontiersin.org/journals/psychology/articles/10.3389/fpsyg.2019.00884/full).
- Empirical AIG validation is still described as rare: "Automatic Item Generation (AIG)
  offers a promising solution, but empirical validations remain rare. This study
  investigates the psychometric functioning and fairness of 48 cognitive item models…
  we generated 612 item instances varying in cognitive demands" — [Applied Measurement in Education 2025](https://www.tandfonline.com/doi/full/10.1080/08957347.2025.2563889).
- Cognitive-design-based CAT: an LLTM predictive model has higher RMSE than a Rasch
  baseline "but it requires only a few additional items to achieve comparable RMSE…
  the number of additional items needed decreases as the explanatory rate of the model
  increases" — [Frontiers in Psychology 2024](https://www.frontiersin.org/journals/psychology/articles/10.3389/fpsyg.2024.1353419/full).
- **Item characteristics validated**: a spatial-reasoning study specified nine item
  characteristics; "LLTM indicated that eight of the nine identified item characteristics
  significantly contributed to item difficulty" — [J. Intelligence 2023](https://www.mdpi.com/2079-3200/11/8/152).
- Review of automatic text-based difficulty prediction: four-stage pipeline
  (ground-truth labelling → preprocessing → feature extraction → prediction)
  — [IJAIED 2023](https://link.springer.com/article/10.1007/s40593-023-00362-1).

### Inferences
- LLTM is the exact formal template for "clue stratum is a weighted sum of derivation
  operations": replace "cognitive operation" with "derivation step kind", replace the
  Q-matrix with the clue's typed operation list, and the LLTM machinery yields a
  predicted difficulty per clue. The design's S0–S5 is a coarse LLTM with unit weights.
- The radicals/incidentals distinction maps onto the design's "clue type is not a
  difficulty axis": clue type would be an incidental unless it changes the derivation
  operations; stratum would be the radical. That mapping is mine, not the source's.
- The Q-matrix result (expert 0.528 vs LLM-assisted 0.815) is a warning: a
  hand-assigned structural annotation can explain much less variance than an
  automatically derived one, so "computable from the typed clue" (as the design requires)
  is the better half of the proposal by this literature's standards.

### Gaps
- LLTM predicts difficulty from operations *counted per item*, not per step within a
  chain; no source found that applies LLTM to a multi-step chain where each step has its
  own operation profile.
- No source found that reports whether a 6-level ladder of derivation operations is
  sufficient, or how many levels are needed for acceptable fit.

---

## Q5. Ordered cognitive ladders: van Hiele, SOLO, Bloom, knowledge space theory

### Takeaway
Ordered ladders of cognitive level exist and are used for geometry and general
assessment, and some are empirically validated as *hierarchies* (van Hiele, via Guttman
scalogram analysis). But hierarchy ≠ difficulty: Bloom's level is explicitly documented
as not correlating exactly with difficulty, and expert Bloom ratings match observed
difficulty only ~54% of the time. This is the clearest precedent for the design's own
caution that a stratum is not a "difficulty level".

### Cited Findings
- **Van Hiele**: five levels, 0–4 (visual → rigorous), "sequential and hierarchical";
  "both the number and numbering of the levels vary" across studies
  — [Analysis of Van Hiele studies in Turkey, ERIC](https://files.eric.ed.gov/fulltext/EJ1331510.pdf).
- Van Hiele hierarchy empirically confirmed: "a pupil cannot be at level n without having
  passed through level n−1… have been statistically confirmed using Guttman analysis by
  several studies, for example, Mayberry (1981), Usiskin (1982) and De Villiers (1987)"
  — [Revisiting the Van Hiele Theory](http://dynamicmathematicslearning.com/revisiting-van-hiele-EIEM-Portugal2017.pdf).
  VALIDATED as a *learning hierarchy* (scalogram), not as an item-difficulty scale.
- Independent confirmation on 5,581 Taiwanese students grades 1–6: "(a) evidence
  supporting the hierarchy of the van Hiele levels" — [EJMSTE](http://www.ejmste.com/download/a-study-of-van-hiele-of-geometric-thinking-among-1st-through-6th-graders-4418.pdf).
- Level 5 is under-specified and still being operationalised via Delphi studies
  — [IJSME 2023](https://link.springer.com/article/10.1007/s10763-023-10380-z),
  [ESM 2025](https://link.springer.com/article/10.1007/s10649-025-10456-3). A caution
  about top-of-ladder categories.
- **SOLO** (Biggs & Collis 1982): five levels — pre-structural, uni-structural,
  multi-structural, relational, extended abstract — "identified by analyzing the
  components and structure of the response… based on the amount of working memory used,
  relevant operations, consistency, and closure"
  — [SOLO systematic review, EJMSTE](https://www.ejmste.com/article/structure-of-the-observed-learning-outcomes-solo-model-a-mixed-method-systematic-review-of-research-12087)
  and [ERIC PDF](https://files.eric.ed.gov/fulltext/EJ1345892.pdf). SOLO is the closest
  ladder to the design's S0–S5 in *content*: it grades by number of relevant operations
  and working-memory demand, and its "relational" level is essentially "the operand is a
  prior result".
- **Bloom**: "The taxonomy aims to rank the complexity of a task, measuring depth of
  mastery, and as such does not correlate exactly with difficulty"
  — [Dunham, J. Statistics Education 2015](https://jse.amstat.org/v23n3/dunham.pdf).
  EXPLICIT: ladder ≠ difficulty.
- Bloom empirically tested as a difficulty estimator: [Padó, BEA@ACL 2017](https://aclanthology.org/W17-5001.pdf)
  "empirically verify that Bloom's Taxonomy, a standard tool for difficulty estimation…".
- Bloom vs observed difficulty in a medical progress test: "There was a 54% match between
  the panel of experts' expectations and the real difficulty of items… Items with
  high-level taxonomy had higher discrimination indices than low-level items"
  — [PMC9673841](https://pmc.ncbi.nlm.nih.gov/articles/PMC9673841). VALIDATED for
  discrimination, only ~chance-level for difficulty ordering.
- Question format beat Bloom as a predictor of discrimination in a 754-item biology bank
  — [JMBE 2025](https://journals.asm.org/doi/10.1128/jmbe.00205-25).
- **Knowledge space theory** (Doignon & Falmagne 1985): knowledge structures as a
  set-theoretic representation of knowledge elements and their prerequisite/surmise
  relations — [JMP special issue editorial, 2023](https://www.mathpsy.uni-tuebingen.de/heller/Heller_JMP_2023b.pdf).
  Relevant as the formal home of "prerequisite order", which is what the design's
  "dependency order" constraint (D5) is.

### Inferences
- There is a clean three-way split in this literature that the design should be read
  against: (i) *hierarchies of learning* (van Hiele, SOLO, KST) are validated as
  prerequisite structures — you cannot be at level n without n−1; (ii) *taxonomies of
  cognitive process* (Bloom) are explicitly not difficulty scales; (iii) *difficulty
  models* (LLTM) are fitted to response data. The design's S0–S5 mixes (i) and (ii):
  it is a prerequisite-ish ladder (S4 presupposes S3's selection) that is being proposed
  as a difficulty measure.
- SOLO's definition by "amount of working memory used, relevant operations" is the
  nearest thing in education measurement to "number of derivation steps to evaluate a
  clue".
- Van Hiele's Guttman validation is the methodological precedent for testing whether an
  S0–S5 ladder is actually a scale: if items do not form a Guttman scale, the ladder is
  not ordered in the way claimed.

### Gaps
- No source found that applies van Hiele or SOLO to *machine* benchmarks; the transfer is
  by analogy only.
- No source found validating a 6-level derivation ladder (S0–S5) against either human or
  model response data.
- Stevens' levels of measurement (nominal/ordinal/interval/ratio) were considered as a
  possible source for the A0–A3 answer strata but no source was retrieved; the resemblance
  is likely superficial (A0–A3 mix answer *type* with derivation depth). Unverified.

---

## Q6. Stratified benchmark design: 2-D grids, cell sizes, and statistical guidance

### Takeaway
Two-axis difficulty grids exist and are the emerging norm in the 2025–2026 literature
(GRADE, CogniLoad, Dyck depth × length), but I found no benchmark that publishes an
explicit rule for minimum items per cell. The statistical machinery for that rule is
standard survey sampling (standard error of a proportion, Wilson intervals); applying it
to benchmark cells appears to be done ad hoc.

### Cited Findings
- **GRADE** is an explicit 2-D difficulty *matrix*: reasoning depth (hops) × semantic
  distance, with a "fine-grained difficulty matrix" in the title
  — [Findings EMNLP 2025](https://aclanthology.org/2025.findings-emnlp.236.pdf).
- **CogniLoad** crosses three axes (intrinsic difficulty × distractor ratio × length) and
  reports "each plot selects one dimension for the X-axis and averages the accuracy of
  all evaluated puzzles for the other two dimensions relative to it" — i.e. it reports
  *marginals*, not per-cell estimates
  — [CogniLoad, ICLR 2026](https://proceedings.iclr.cc/paper_files/paper/2026/file/10b7e27c8eb9571fbbd2ae6a9f8c3855-Paper-Conference.pdf).
  No per-cell sample-size justification is given in the retrieved text.
- Dyck experiments are designed as a depth × length cross with separate bins (e.g.
  length bins [2,50]/[52,100]/[102,150] × depth-capped vs unbounded)
  — [COLING 2020](https://aclanthology.org/2020.coling-main.129.pdf).
- **MATH** reports accuracy by subject × difficulty level (7 subjects × 5 levels)
  — [MATH](https://arxiv.org/html/2103.03874). **MathBench** uses a five-level difficulty
  mechanism crossed with a hierarchical knowledge system
  — [Findings ACL 2024](https://aclanthology.org/2024.findings-acl.411.pdf).
  Neither justifies cell sizes.
- **HighMATH** (7 levels) states its difficulty criteria explicitly, and one of them is
  "we assume that the longer the solution steps for a problem, the relatively harder it
  is" — [Findings EMNLP 2025](https://aclanthology.org/2025.findings-emnlp.542.pdf).
  A clean example of an ASSUMED step-count axis, stated as an assumption.
- Statistical basis for cell size: SE of a proportion from a stratified design is
  SE = (1/N)·sqrt(Σ N_h²(1 − n_h/N_h)s_h²/n_h)
  — [Stat Trek, stratified sampling analysis](https://stattrek.com/survey-research/stratified-sampling-analysis?tutorial=samp);
  Wilson score interval formulas for a single proportion
  — [NCSS PASS documentation](https://www.ncss.com/wp-content/themes/ncss/pdf/Procedures/PASS/Confidence_Intervals_for_One_Proportion.pdf);
  sample-size-for-a-target-CI-width in complex designs
  — [GESIS guidelines, Felderer 2022](https://www.gesis.org/fileadmin/admin/Dateikatalog/pdf/guidelines/sample_size_calculation_complex_sample_designs_felderer_2022.pdf).
- Benchmark-health framing: "When AI Benchmarks Plateau" defines saturation as "the loss
  of reliable discriminative power among top-performing models… top-performing models
  cannot be statistically distinguished", and finds "nearly half of our benchmarks exhibit
  saturation, with rates increasing with age", across 60 benchmarks and 14 properties
  — [PMLR v306](https://proceedings.mlr.press/v306/akhtar26a.html),
  [arXiv:2602.16763](https://arxiv.org/html/2602.16763v3).
- IRT-based item-count analysis (how many items are actually needed for stable rankings)
  — [Stanford CS321M](https://aimslab.stanford.edu/cs321m-projects/Ramprasath2026.pdf).

### Inferences
- Arithmetic implication of the standard formula (mine, not a source): at p = 0.5,
  SE = sqrt(0.25/n) → n = 100 gives ±5.0 pp (1σ), n = 400 gives ±2.5 pp. A 95% Wilson
  interval at n = 30 spans roughly ±18 pp, which is wider than most model gaps being
  reported. So "enough items per cell" is a function of the effect size the benchmark
  wants to resolve, not a fixed constant.
- A 2-D grid multiplies cells: `step_count ∈ {2..6}` × `max_stratum ∈ {S0..S5}` = 30
  cells; at n = 30/cell that is 900 items, and each cell still has ±18 pp noise. This
  arithmetic is why GRADE and CogniLoad report marginals rather than cells.
- The literature's implicit practice is: cross the axes for *generation and coverage*,
  report *marginals* for accuracy, and reserve per-cell numbers for cells with enough
  items. I found no paper that states this as a rule.

### Gaps
- No benchmark paper found that states a minimum-items-per-cell rule or computes power
  for a 2-D difficulty grid. This is a genuine gap, not a search failure as far as I can
  tell — the closest is the survey-sampling literature, which is about populations, not
  benchmark cells.
- No guidance found on how to handle structurally impossible cells (e.g. a 2-step task
  cannot contain an S5 clue if S5 presupposes a prior state) — the design's
  `clue-stratum-by-step.json` idea has no located precedent.

---

## Q7. Contamination, saturation, and gaming of difficulty axes

### Takeaway
Procedural generation is the standard contamination defence, and the field has converged
on a taxonomy of dynamic-benchmark methods. But there is a strong negative result: no
existing mitigation strategy simultaneously preserves benchmark fidelity and resists
contamination. Saturation is the other failure mode, and it is measurable.

### Cited Findings
- **BEYONDBENCH** (ICLR 2026): "algorithmic problem generation… creates mathematically
  grounded problems on the fly, ensuring each test remains fresh and uncontaminated";
  44 algorithmic tasks, 117 variations, "grouped into three difficulty levels"
  — [ICLR 2026](https://proceedings.iclr.cc/paper_files/paper/2026/file/22b4e30a7a660b17f1fb58ab49671e77-Paper-Conference.pdf).
  Note: difficulty levels here are hand-grouped task suites, not a computed axis.
- Survey taxonomy of dynamic benchmarking: four types — temporal cutoff, rule-based
  generation, LLM-based generation, hybrid
  — [Benchmarking LLMs Under Data Contamination, EMNLP 2025](https://aclanthology.org/2025.emnlp-main.511.pdf).
- **LiveBench** (ICLR 2025): contamination-limited by using recent sources and frequent
  updates — [ICLR 2025](https://proceedings.iclr.cc/paper_files/paper/2025/file/e4a46394ba5378b3f9a186a5b4c650d1-Paper-Conference.pdf).
- **AntiLeakBench** (ACL 2025): builds benchmarks from post-cutoff real-world knowledge;
  finds pre-cutoff samples inflate performance
  — [ACL 2025](https://aclanthology.org/2025.acl-long.901.pdf).
- **NEGATIVE RESULT**: "no existing strategy effectively balances fidelity and
  contamination resistance. No semantic-preserving strategy yields a significant
  improvement in resistance over the vanilla case… while semantic-altering strategies
  sacrifice fidelity" — 10 LLMs, 5 benchmarks, 20 mitigation strategies
  — [The Emperor's New Clothes in Benchmarking?, PMLR v267](https://proceedings.mlr.press/v267/sun25t.html).
- **Benchmark Self-Evolving** (COLING 2025): multi-agent framework that mutates benchmark
  instances to keep them discriminative — [COLING 2025](https://aclanthology.org/2025.coling-main.223.pdf).
- Saturation measurement, as above — [PMLR v306](https://proceedings.mlr.press/v306/akhtar26a.html).
- **GSM-Symbolic is itself a contamination case study**: templated regeneration of GSM8K
  produced the same problems with new numbers, and 21 of 25 models scored at the top of
  their own instantiation distribution on the original set — [Montana Research Foundation summary](https://montanaresearch.org/blog/gsm-symbolic-reasoning-paper-cited-for-the-wrong-reason).
  Then the re-analysis found the original effect was statistically shakier than claimed
  (only 8 of 20 models significant under GLMM with per-question random effects)
  — [arXiv:2605.28700](https://arxiv.org/html/2605.28700v3).
  A caution about both contamination claims and difficulty claims from templated
  generators.
- Shortcut exploitation as a gaming mechanism: models exploit surface cues rather than
  performing the intended derivation, with >40% accuracy swings
  — [EMNLP 2024](https://aclanthology.org/2024.emnlp-main.679.pdf).

### Inferences
- A synthetic generator with a *typed* structure has a contamination advantage over a
  templated one: the answer is derivable from the program/graph, so a memorised item does
  not help unless the model memorises the derivation. This is the same argument
  BEYONDBENCH makes for algorithmic generation.
- The failure mode specific to a difficulty axis is *leakage of the axis into surface
  form*: if every S4 clue is phrased with a distinctive comparative template, a model can
  classify the stratum from the prompt and shortcut the derivation. The shortcut-learning
  literature says this happens routinely.
- Saturation interacts with the grid: if high-stratum cells are only reachable on large
  programs, then "stratum" and "program size" are confounded, and the cell is not
  measuring what it claims.

### Gaps
- No source found that measures whether models can *infer the intended stratum* from
  prompt phrasing in a synthetic generator (i.e. stratum leakage as a measurable
  quantity).
- No source found on adversarial gaming of a declared difficulty axis specifically; the
  contamination literature targets item memorisation, not axis gaming.

---

## Q8. Does "derivation depth of a clue" (S0–S5) have a direct precedent?

### Takeaway
**No direct precedent.** No located work assigns a per-step derivation-depth stratum to
each step of a multi-step reasoning chain and uses it as a benchmark difficulty axis.
There are five distinct near-analogues, each covering part of the idea.

### Cited Findings / near-analogues

| Analogue | What it measures | How it differs from S0–S5 | Source |
|---|---|---|---|
| **LLTM / Q-matrix** (Fischer 1973; Baghaei & Hohensinn 2017) | Weighted sum of hypothesised cognitive operations per *item* | Per-item, not per-step; weights fitted from response data, not declared | [Frontiers 2017](https://www.frontiersin.org/journals/psychology/articles/10.3389/fpsyg.2017.00897/full), [ScienceDirect](https://www.sciencedirect.com/science/article/pii/0001691873900036) |
| **Cognitive Complexity** (Campbell, SonarSource 2017/2018) | Structural increments for each control-flow break, plus extra per nesting level | Code metric, not reasoning; the *increment + nesting penalty* shape is the closest formal analogue to "one step per derivation + higher stratum for derived operands" | [SonarSource whitepaper](https://www.sonarsource.com/docs/CognitiveComplexity.pdf), [clang-tidy docs](https://clang.llvm.org/extra/clang-tidy/checks/readability/function-cognitive-complexity.html) |
| **Cyclomatic complexity** (McCabe 1976) | Number of independent paths in a control-flow graph | Counts branches, not derivation depth; explicitly criticised as not tracking understandability | [NIST SP 500-235](https://nvlpubs.nist.gov/nistpubs/Legacy/SP/nistspecialpublication500-235.pdf), [SonarSource](https://www.sonarsource.com/blog/cognitive-complexity-because-testability-understandability) |
| **CogniLoad intrinsic difficulty `d`** | Number of interacting entities, attributes, and logical clauses | Task-level scalar, not per-clue; counts *entities*, not *derivation operations* | [ICLR 2026](https://proceedings.iclr.cc/paper_files/paper/2026/file/10b7e27c8eb9571fbbd2ae6a9f8c3855-Paper-Conference.pdf) |
| **GRADE reasoning depth** | Minimum number of hops to connect question to answer | Chain-level count of hops; does not distinguish a hop from an aggregation or a counterfactual | [Findings EMNLP 2025](https://aclanthology.org/2025.findings-emnlp.236.pdf) |
| **SOLO levels** | Number of relevant operations + working-memory demand, per *response* | Human-assigned to a learner's answer, not computed from a typed expression | [EJMSTE review](https://www.ejmste.com/article/structure-of-the-observed-learning-outcomes-solo-model-a-mixed-method-systematic-review-of-research-12087) |
| **van Hiele levels** | Developmental stage of geometric reasoning | Learner stage, not item property; validated as a Guttman hierarchy | [Revisiting Van Hiele](http://dynamicmathematicslearning.com/revisiting-van-hiele-EIEM-Portugal2017.pdf) |

- Cognitive Complexity is explicitly motivated by the failure of a count-based metric:
  "Cyclomatic Complexity… measures the number of execution paths without accounting for
  how hard they are to follow", and two methods with equal cyclomatic complexity can be
  "strikingly different in terms of understandability"
  — [SonarSource](https://www.sonarsource.com/docs/CognitiveComplexity.pdf).
  This is the single best precedent for "a count of steps is not enough; the *kind* of
  each step matters".
- CogC has some empirical grounding: it "correlates with the time it takes a developer to
  understand the source code and with subjective ratings"
  — [MDPI Computers 2024](https://www.mdpi.com/2073-431X/13/3/75). VALIDATED (for humans).
- Software-metrics caution: despite hundreds of proposed metrics, "it has been difficult
  to find agreed-upon [validated] metrics" — [CACM 2022](https://dl.acm.org/doi/fullHtml/10.1145/3546576).

### Inferences
- The S0–S5 ladder is a *synthesis*: its operation vocabulary (attribute read, measurement,
  relation traversal, aggregation, arithmetic derivation, state crossing) is drawn from
  program-analysis notions of expression/AST depth and from LLTM's operation decomposition;
  its *use* as a per-step axis crossed with chain length is, as far as this search found,
  new.
- The nearest published structure to "S3 = the operand is a prior result" is not in NLP at
  all — it is the LLTM idea that an operation can take another operation's output as
  input, and SOLO's "relational" level. Neither formalises it as a step index.
- The A0–A3 answer strata (identity / single measurement / derived measurement / effect)
  resemble a *measurement-scale* ladder more than a derivation ladder. No precedent was
  located; treat as unsupported by prior art rather than contradicted.

### Gaps
- No source found for a "derivation depth" metric over a *typed predicate language*; the
  program-analysis analogues (AST depth, dataflow depth, expression depth) were searched
  but only generic complexity-metric sources were retrieved, none defining a
  per-expression derivation depth.
- No source found that validates a 6-level operation ladder empirically; the closest
  validated granularities are 7 operations (Fischer 1973), 8 of 9 item characteristics
  (J. Intelligence 2023), and 5 SOLO/van Hiele levels.

---

## Cross-cutting: the assumed-vs-validated ledger

| Axis | Status | Evidence |
|---|---|---|
| Relation-chain length / hops | **VALIDATED** monotone | CLUTRR (models and humans); LRB (R² > 0.96 vs log steps) |
| Number of relative clauses | **VALIDATED, architecture-dependent** | ReaSCAN: M-LSTM −43.65%, GCN-LSTM −1.03% |
| Distractor density / hard vs random negatives | **VALIDATED** | CogniLoad (U-shaped); GSM-Noise (77.27%→68.64%); ReaSCAN (<4% drop with random distractors) |
| Sequence length (Dyck, SCAN) | **VALIDATED** monotone | Bhattamishra COLING 2020; Ebrahimi Findings 2020; SCAN length split |
| Nesting depth (Dyck) | **VALIDATED**, separable from length | Bhattamishra COLING 2020 (depth-capped vs unbounded) |
| Compound divergence | **VALIDATED** | CFQ (accuracy plotted against D_C) |
| Intrinsic difficulty `d` (entity/attribute/clause count) | **VALIDATED** | CogniLoad |
| Semantic distance (query↔evidence) | **VALIDATED** | GRADE |
| Human/competition difficulty level (MATH 1–5) | **VALIDATED for one model**, label is provenance-based | MATH (GPT-2 15%→4%) |
| Bloom level | **CONTRADICTED as a difficulty scale** | Dunham 2015 ("does not correlate exactly"); 54% expert match (PMC9673841) |
| Step count as a *cross-dataset* difficulty proxy | **CONTRADICTED** | EACL 2026 (IRT vs human metrics: "very little to no positive correlation") |
| van Hiele level | **VALIDATED as a prerequisite hierarchy**, not as an item-difficulty scale | Guttman analysis, Mayberry 1981 / Usiskin 1982 / De Villiers 1987 |
| SOLO level | **Assumed ordered**, review-supported but not a difficulty scale | EJMSTE systematic review |
| S0–S5 clue stratum | **NO PRECEDENT FOUND**; near-analogues only | see Q8 table |
| A0–A3 answer stratum | **NO PRECEDENT FOUND** | — |

---

## Negative and inconclusive findings (collected)

- No benchmark paper found that publishes a minimum-items-per-cell rule for a
  multi-axis difficulty grid; the statistical machinery exists only in survey sampling.
- No paper found that fits IRT within cells of a structural difficulty grid to test cell
  homogeneity — the obvious validation experiment appears unclaimed.
- No paper found that isolates "per-step derivation depth" as a difficulty construct.
- No paper found on adversarial gaming of a *declared* difficulty axis (as opposed to
  item memorisation / contamination).
- "The Impact of Depth on Compositional Generalization" (Petty et al., NAACL 2024) is
  about transformer layer depth, not task depth — easy to mis-cite.
- MuSR, RobustFill, and List Functions were searched but no usable primary-source excerpts
  on their difficulty axes were retrieved; do not assert claims about them.
- The GSM-Symbolic "reasoning gap" headline (large drop from one irrelevant clause) is
  widely repeated in secondary sources; the retrieved primary abstract supports only
  "performance significantly deteriorates as the number of clauses… increases". The
  specific magnitude should be quoted from the paper, not from summaries.
- A re-analysis (arXiv:2605.28700) argues the original GSM-Symbolic effect is
  statistically weaker than reported (8 of 20 models significant under GLMM), and that
  the integer distribution of the regenerated set is shifted vs GSM8K. Flag as contested.
