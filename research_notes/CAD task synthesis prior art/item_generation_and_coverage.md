# Prior art: automatic item generation from domain models + coverage/quota-driven dataset scheduling

Working notes for the design in `plans/nov-19/03b-task-construction-design.md`.
Scope: (a) per-instance generative model + validity filter, (b) dataset-level quota/coverage
specification with deficit accounting. Notes are organised by the seven questions I was given,
then a cross-cutting architecture map.

Method note: sources are primary where possible (journal articles, NIST reports, ACL Anthology,
publisher pages). Several claims below are supported only by review-article summaries of the
primary work; I flag those. Where I could not verify something I say so in Gaps rather than
inferring.

---

## Q1. AIG in educational measurement: item models, radicals/incidentals, cognitive design system, difficulty targeting

### Takeaway
The standard AIG decomposition is *item model* (fixed invariant structure) + *radicals*
(features that move item parameters) + *incidentals* (surface features that should not). It is
not "generate many candidates, filter by validity, select to a blueprint". Generation is
enumeration over a pre-declared feature space; difficulty is *predicted* (via a cognitive design
system and LLTM-style regression), not *searched for*; and selection-to-blueprint is a separate
discipline (test assembly) that operates on a finished item bank.

### Cited Findings
- Radicals are item design features hypothesised to affect item parameters; incidentals are
  non-salient surface features that do not. Term attributed to Irvine (2002) —
  [Jahn, Jendryczko & Nussbeck 2026, *Applied Psychological Measurement*](https://journals.sagepub.com/doi/abs/10.1177/01466216261453386)
  (also [PMC version](https://pmc.ncbi.nlm.nih.gov/articles/PMC13190368)).
- An item model "consists of fixed and variable elements"; all items from one model are
  *instances* or *siblings*; items varying only incidentals are *isomorphs*/*clones* (hypothesised
  identical parameters), items varying radicals are *variants* (parameters differ) —
  [Sommer & Arendasy 2025, *Journal of Intelligence* 13:102](https://www.mdpi.com/2079-3200/13/8/102).
- In the item-model approach "radicals are not varied independently of each other. In fact, each
  item model is characterized by a specific combination of radicals and radical levels, which are
  hard coded in the item model" — [Sommer & Arendasy 2025](https://www.mdpi.com/2079-3200/13/8/102).
- AIG is not one method. Approaches differ along four axes: weak vs strong theory; schema-based vs
  element-based; human-made vs semi-/fully automated; and single- vs **dual-component** generation,
  where the second component is "a quality control component ... which checks the factual
  correctness of the scoring key and also aims to reduce the likelihood of differential item
  functioning (DIF) and construct-irrelevant variance" —
  [Sommer & Arendasy 2025](https://www.mdpi.com/2079-3200/13/8/102).
- Canonical three-step process: (1) subject-matter experts build a *cognitive model* of the
  knowledge/skills required; (2) content is cast into an *item model* (stem + options for MC;
  stem only for constructed response); (3) computer algorithms assemble items from all combinations
  of the specified content. The IGOR system is the canonical assembler —
  [Gierl & Lai, NCME ITEMS Module, PDF](https://ncme.org/wp-content/uploads/2025/10/Module-34-Automated-Item-Generation-Gierl-Lai.pdf);
  [Gierl & Lai via PMC5978592](https://pmc.ncbi.nlm.nih.gov/articles/PMC5978592).
- "Item model" is one of many names for the same object: schemas, **blueprints**, templates, forms,
  frames, shells, parent items — [Gierl & Haladyna (Eds.) 2012, *Automatic Item Generation: Theory
  and Practice*, Routledge](https://www.taylorfrancis.com/books/edit/10.4324/9780203803912/automatic-item-generation-mark-gierl-thomas-haladyna)
  (terminology list appears in the book's ch. 3, quoted via a mirror: "item models have been
  described using different terms, including schemas ..., blueprints (Embretson, 2002), templates
  ..., forms ..., frames ..., and shells ..." —
  [mirror](https://ebin.pub/advanced-methods-in-automatic-item-generation-theoretical-foundations-and-practical-applications-9780367902933-9780367458324-9781003025634.html)).
  Note the terminology collision: in psychometrics "blueprint" usually means the *test* blueprint
  (Q3), but Embretson also used it for an item model.
- Three routes to building item models: (a) weak theory (expert intuition, parent-item variants),
  (b) cognitive/strong theory (systematic variation supported by a theory of the construct),
  (c) **"automatic min-max"**, which introduces the construct to be measured into the item
  development process so the generator can target minimum/maximum difficulty (attributed to
  Arendasy & Sommer 2012). The review states cognitive/strong theory is the most applied in
  education — [Frontiers in Education 2023, *Automatic item generation: foundations and
  machine learning-based approaches*](https://www.frontiersin.org/journals/education/articles/10.3389/feduc.2023.858273/full).
- Concrete difficulty-targeting result: in an automatically generated number-series item generator,
  "all stimulus features implemented in the automatic item generator proved to be significant
  predictors of item difficulty, explaining 77% of the total variance", and the generator produced
  items "cover[ing] a wide range of difficulty levels, meeting the particular need for items of high
  difficulty" — [Sun, Liu & Luo 2019, *Frontiers in Psychology* 10:884](https://www.frontiersin.org/journals/psychology/articles/10.3389/fpsyg.2019.00884/full).
- The "cognitive design system" framing (Embretson 2004; Embretson & Yang 2006) aims to identify
  stimulus features that affect cognitive processing, so that "when new items are generated, their
  difficulty levels can be modeled and predicted on the basis of these features" —
  [Sun, Liu & Luo 2019](https://www.frontiersin.org/journals/psychology/articles/10.3389/fpsyg.2019.00884/full).
- Item banks are expected to record "the combination of radicals and incidentals used to construct
  each test item to facilitate the use of item- and content-exposure control algorithms" —
  [Sommer & Arendasy 2025](https://www.mdpi.com/2079-3200/13/8/102). This is the closest thing in
  AIG to a feature-cell contract that a later selection stage consumes.
- Medical-education AIG review confirms the same three-step pipeline and the notion of *elements*
  (variables that can be manipulated) and *constraints* (variables to manipulate in specific
  scenarios) inside the cognitive model —
  [Feasibility assurance: a review of AIG in medical assessment, PMC8886703](https://pmc.ncbi.nlm.nih.gov/articles/PMC8886703/).

### Inferences
- AIG's separation of invariant structure from variable surface is *declarative and closed*: the
  author names the varying slots up front. The design's variable is an open-ended fact space
  derived from a graph, with the chain itself as the searched object. That is a different
  generative object, not a refinement of an item model.
- AIG's difficulty targeting is *predictive* (fit a model from features to difficulty, then read
  off the predicted difficulty of a generated instance). The design's step count is *structural*
  (path length in a search), with no calibration step. The two are not the same mechanism even
  though both are called "targeting a level".
- The dual-component AIG variant is the direct precedent for "generator + validity filter", but its
  filter checks the scoring key's factual correctness and screens for DIF — an item-level
  psychometric gate, not a predicate over a candidate answer set.

### Gaps
- I found no AIG source that frames generation as *search* over candidate answers (set cover,
  narrowing chains, or otherwise). Every description I found is enumeration over a declared
  radical/incidental cross-product, optionally followed by calibration and QC.
- No source quantifies the rejection rate of the dual-component QC gate, so there is no benchmark
  for "how often generated items fail validity".

---

## Q2. Items as a chain of dependent sub-questions (testlets, item cloning, multi-hop)

### Takeaway
Two disjoint literatures cover this, and neither matches the design's object. Psychometrics has
*testlets* / item bundles (items sharing a stimulus, inducing local dependence) and *item cloning*
(same model, different incidentals). NLP has *multi-hop question composition*, where later hops
consume earlier answers and where "connected reasoning" is explicitly enforced as a filter. The
design's distinctive element — a clue that binds to *the entity selected in step k* and whose
derivation depth is thereby raised — has no direct precedent I could find.

### Cited Findings
- Testlet: "a set of items based on a common stimulus"; including testlets violates the local
  independence assumption, motivating testlet and bi-factor IRT models —
  [Item parameter recovery via traditional 2PL, Testlet and Bi-factor models, ERIC EJ1339572](https://files.eric.ed.gov/fulltext/EJ1339572.pdf).
- Origin of the term: Wainer & Kiely 1987, "Item Clusters and Computerized Adaptive Testing: A Case
  for Testlets", *Journal of Educational Measurement* 24(3), 185–201 —
  [Wiley](https://onlinelibrary.wiley.com/doi/10.1111/j.1745-3984.1987.tb00274.x/abstract);
  [ETS record](https://www.ets.org/research/policy_research_reports/publications/article/1987/bhjk.html).
- Item cloning: items generated from one item model ("item family", "siblings") share conceptual and
  psychometric properties; used for adaptive testing —
  [Glas & van der Linden, *Computerized Adaptive Testing with Item Cloning*, University of Twente](https://research.utwente.nl/en/publications/computerized-adaptive-testing-with-item-cloning/);
  [Glas, van der Linden & Geerlings, item-cloning model parameters](https://research.utwente.nl/en/publications/estimation-of-the-parameters-in-an-item-cloning-model-for-adaptive/).
- Multi-hop composition with an explicit validity filter: MuSiQue builds multihop questions by
  composing single-hop questions, and *rejects* compositions that do not require connected
  reasoning. The paper's Figure 1 shows a HotpotQA question "that would have been filtered out by
  our approach for not requiring connected reasoning; it can be answered using just Q2 without
  knowing the answer to Q1" —
  [Trivedi et al. 2022, *MuSiQue: Multihop Questions via Single-hop Question Composition*, TACL](https://aclanthology.org/2022.tacl-1.31.pdf).
- HotpotQA: 113k question–answer pairs requiring reasoning over multiple supporting documents, with
  sentence-level supporting facts supplied as supervision —
  [Yang et al. 2018, EMNLP](https://aclanthology.org/D18-1259.pdf).
- Chained sub-question generation for teaching: "Automatic Generation of Socratic Subquestions for
  Teaching Math Word Problems" generates a sequence q1, q2, ... where later subquestions build on
  earlier intermediate results —
  [ACL 2022 EMNLP](https://aclanthology.org/2022.emnlp-main.277.pdf).
- Question-decomposition pipelines where sub-questions depend on earlier sub-question outputs
  (rather than all being derived from the original question) —
  [Chain-of-Question, Findings ACL 2024](https://aclanthology.org/2024.findings-acl.283.pdf).
- Controlled multi-hop generation aimed at guaranteeing that the generated question actually needs
  multiple hops (CQG) —
  [ACL 2022](https://aclanthology.org/2022.acl-long.475.pdf).

### Inferences
- MuSiQue's "connected reasoning" filter is structurally the same requirement as "every clue must
  strictly shrink the set / no clue may be redundant", but it is applied as a post-hoc validation of
  composed items, not as an invariant maintained during a search.
- Testlets give the *rendering* precedent for dependent items (shared context, non-independent
  items), and item cloning gives the *generation* precedent for families of near-identical items.
  Neither has a later sub-question whose referent is *the answer to an earlier sub-question*.
- The design's S3/S4 strata (operand = "the face selected in step 1") is a *binding-level* dependency
  that raises derivation depth. I found no AIG or QA-generation work that treats the binding target
  of a referring expression as a controllable complexity parameter.

### Gaps
- No source found on "scaffolded item chains" in the assessment literature where sub-question k+1
  refers to the answer of sub-question k. Searches for "scaffolded multi-step items", "dependent
  items", "testlets" returned only the shared-stimulus sense.
- No source found on formally measuring whether a chained item is *answerable only through the
  chain* (the design's "each clue strictly shrinks" condition) other than MuSiQue's human/LLM-judged
  connected-reasoning filter.

---

## Q3. Coverage-driven generation: covering arrays, t-way coverage, stratified/quota sampling, blueprints

### Takeaway
A quota grid over feature combinations is a well-established construction, but it lives in three
separate traditions that each stop short of the design's use. Combinatorial testing has the
sharpest formal machinery (t-way coverage, variable strength, *restricted* arrays for infeasible
combinations, coverage measurement). Survey methodology supplies quota/stratified allocation.
Assessment supplies the test blueprint / table of specifications. None of them couples cell quotas
to per-instance generative search.

### Cited Findings
- Covering array definition: an N×k matrix over v symbols with strength t such that every N×t
  sub-matrix contains each possible t-tuple at least once; total distinct t-tuples =
  C(k,t)·v^t — [NIST, *Factorials Experiments, Covering Arrays, and Combinatorial Testing* (2021), PDF](https://csrc.nist.gov/CSRC/media/Projects/automated-combinatorial-testing-for-software/documents/MCSFactorialCACT20210521.pdf).
- Scale argument: 1,000 boolean variables have 1,329,336,000 3-way combinations; NIST's ACTS
  produces a 71-test covering array covering all of them —
  [NIST CSRC combinatorial testing FAQ](https://csrc.nist.gov/projects/automated-combinatorial-testing-for-software/faqs).
- Coverage is measurable on *any* test set, not only designed arrays: "simple t-way combination
  coverage" and "(t+k)-way combination coverage" are defined for arbitrary suites, which is what
  makes partial coverage reportable —
  [NIST IR 7878, *Combinatorial Coverage Measurement* (2012), PDF](https://nvlpubs.nist.gov/nistpubs/ir/2012/NIST.IR.7878.pdf).
- Variable-strength covering arrays exist: different column groups can carry different strengths t1,
  t2, ... in one array —
  [NIST 2021 PDF](https://csrc.nist.gov/CSRC/media/Projects/automated-combinatorial-testing-for-software/documents/MCSFactorialCACT20210521.pdf).
- *Restricted* covering arrays handle infeasible factor-level combinations: "covering arrays are
  often used in situations where certain combinations of factor level settings are not feasible.
  The Covering Array platform is able to find very efficient covering arrays even when restrictions
  are placed on factor level combinations" (cites Cohen et al. 2007; Morgan 2009) —
  [JMP documentation](https://www.jmp.com/support/help/14/overview-of-covering-arrays.shtml).
- Test blueprint / table of specifications: "a two-way chart which describes the topics to be
  covered by a test and the number of items ..." —
  [University of Kansas, Special Connections](https://specialconnections.ku.edu/assessment/quality_test_construction/teacher_tools/table_of_specifications);
  and "a table that helps teachers align objectives, instruction, and assessment" —
  [Fives & DiDonato-Barnes, *Classroom Test Construction: The Power of a Table of Specifications*, ERIC EJ1005136](https://files.eric.ed.gov/fulltext/EJ1005136.pdf).
  Its stated purpose is to avoid "a set of items that do not provide a fair representation of the
  course, with too many items that are either redundant or trivial" —
  [ANSI blog](https://blog.ansi.org/anab/creating-table-specifications-test-blueprint/).
- Content blueprint as a formal assembly constraint set: "the test must have ten items in each
  domain, five items in each item format, the anticipated reading time for all items combined should
  be within 20–22 minutes, and so on" —
  [Item exposure and utilization control methods for optimal test assembly, *Behaviormetrika* 2023](https://link.springer.com/article/10.1007/s41237-023-00214-1).
- Quota sampling: non-probability method dividing the population into subgroups and filling "a fixed
  quota of participants from each subgroup using non-random, often convenience-based, selection" —
  [CASRAI guide](https://casrai.org/guides/quota-sampling);
  [SAGE Encyclopedia of Educational Research, Measurement, and Evaluation](https://methods.sagepub.com/ency/edvol/sage-encyclopedia-of-educational-research-measurement-evaluation/chpt/quota-sampling).
- Stratified sampling: population divided into strata, sample size per stratum computed from the
  stratum's share, then random sampling within strata —
  [UK House of Commons Library, *Survey sampling*](https://commonslibrary.parliament.uk/research-briefings/sn04447/).

### Inferences
- The design's `(step_count × clue_stratum_profile × clue_type × target_category)` grid is
  best described as a *variable-strength, restricted covering array over an ordered tuple space*.
  Variable strength maps to "different dimensions get different required strengths" (e.g. one S3
  clue required inside a 4-step bucket); restriction maps to "this (step count, stratum) cell is
  structurally unsupported".
- Ordered profiles (`[S2, S2, S4]`) are outside the covering-array formalism, which covers unordered
  t-way tuples of factor levels. Sequence-valued dimensions appear in the design but not in the
  combinatorics literature I found.
- "Balance" requirements map cleanly onto proportional allocation in stratified sampling, and
  "minimum then target then volume" is a lexicographic fill order, which quota sampling describes
  operationally but does not formalise.

### Gaps
- No source treats an *ordered* stratum profile as a coverage dimension.
- No source combines covering-array construction with per-instance generative search; covering
  arrays are built as a design matrix and then *instantiated*, whereas here instances are generated
  first and accepted/rejected afterwards.

---

## Q4. Constraint programming / scheduling formulations for dataset construction

### Takeaway
Declarative constraint-based generation is mature, but the constrained object is a *record*, a
*test input*, or a *selection from a pool*. The closest formal analogue to the quota scheduler is
automated test assembly as 0-1 linear programming (and its shadow-test variant), which selects items
from a fixed pool under blueprint constraints. The closest analogue to "hit a target distribution
over generated values" is the property-based-testing generator-tuning line, which tunes generator
weights rather than per-cell counts. I found no formulation whose decision variables are items to be
*synthesised*.

### Cited Findings
- "We study the problem of generating synthetic databases having declaratively specified
  characteristics ... prior approaches are either non-declarative or have fundamental limitations" —
  [*Data generation using declarative constraints*, SIGMOD 2011](https://dl.acm.org/doi/10.1145/1989323.1989395).
- Constraint solving for system test data: constraints "tend to be complex and are typically captured
  in expressive formalisms based on first-order logic" —
  [*Practical Constraint Solving for Generating System Test Data* (arXiv 1902.00397)](https://arxiv.org/html/1902.00397v4).
- Constraint-aware synthetic data synthesis that repairs generated data to satisfy structural
  constraints — [*Kamino*, VLDB 14:1886](http://www.vldb.org/pvldb/vol14/p1886-ge.pdf).
- Automated test assembly as an optimisation: "Optimal test design approaches (Birnbaum 1968;
  Theunissen 1985; van der Linden and Reese 1998) are more modern app[roaches]" than heuristic
  content balancing —
  [*Behaviormetrika* 2023](https://link.springer.com/article/10.1007/s41237-023-00214-1).
- Shadow tests: "constrained adaptive testing with shadow tests was introduced in van der Linden and
  Reese (1998), who used the technique of 0-1 linear programming (LP) to assemble the shadow tests.
  The same idea was explored independently in Cordova (1998), whose test assembly work was based on
  the network-flow programming approach introduced in Armstrong and Jones (1992). In principle, any
  algorithm fo[r] ..." —
  [*Computerized Adaptive Testing: Theory and Practice*](https://link.springer.com/book/10.1007/0-306-47531-6)
  (full-text mirror: [here](https://dl.booksee.org/genesis/523000/9a67c2e14fc8a677caf52f622d627ced/_as/%255BWim_J._van_der_Linden,_Cees_A.W._Glas%255D_Computeriz%28BookSee.org%29.pdf)).
- Shadow test concept restated: at each step, build "a complete test form that satisfies all
  assembly constraints and contains the next item to be administered", enforcing "complex
  combinatorial constraints (maximum-information subject to content, enemy items, item overlap
  limits, etc.) through integer programming" —
  [cdCAT vignette](https://cran.r-project.org/web/packages//cdCAT/vignettes/advanced-item-selection.html).
- Reference monograph: van der Linden, *Linear Models for Optimal Test Design*, Springer 2005 —
  [Springer](https://link.springer.com/book/10.1007/978-0-387-85461-8) (record:
  [CASBS](https://casbs.stanford.edu/people/wim-j-van-der-linden)).
- PBT generator tuning: "To achieve a good distribution over test inputs, users must tune their
  generators, i.e., decide on the weights of these individual random choices. Unfortunately, it is
  very difficult to understand how to choose individual generator weights in order to achieve a
  desired distribution" — the paper reframes generators as probabilistic programs and does inference
  over weights — [*Tuning Random Generators: Property-Based Testing as Probabilistic Programming*,
  PACMPL/ACM 2025](https://dl.acm.org/doi/pdf/10.1145/3763082).
- Empirical PBT problem: "if too few of the generated values satisfy the property's precondition, then
  testing will fail to exercise the code in interesting ways; in the worst case, it may even report
  false positives" — [*Property-Based Testing in Practice*, ICSE 2024](https://www.cis.upenn.edu/~bcpierce/papers/icse24-pbt-in-practice).
- Etna, a PBT evaluation platform, reports that "a significant part of generator tuning is" exploring
  sized generation — [arXiv 2603.27002](https://arxiv.org/html/2603.27002v3).

### Inferences
- ATA/LP is a *selection* model: fixed pool, binary include/exclude variables, objective (usually
  information), constraints (blueprint counts, exposure caps, enemy pairs). The quota scheduler is a
  *procurement* model: no pool exists until candidates are produced, so the constraint set is over
  cells and the "objective" is fill order. Formally this is closer to a multi-unit procurement or
  assortment problem than to ATA.
- Shadow testing is the one precedent where a global constraint set is re-solved repeatedly while a
  local decision is made — architecturally the nearest published analogue to "local synthesizer
  consults a global plan at each acceptance".
- PBT's known failure mode (preconditions too tight → low yield) is the same phenomenon the design
  calls a deficit, but PBT has no cell accounting and no infeasibility verdict.

### Gaps
- No source found that models dataset construction as a scheduling problem over *to-be-generated*
  items. Searches for "dataset as a plan", "specification-driven data generation", "data generator
  synthesis" returned only row-level/record-level work.
- No source found that formalises per-cell fill as a constraint with an explicit infeasibility
  outcome (as opposed to an optimiser that just returns a suboptimal solution).

---

## Q5. Rejection sampling / generate-and-test with quotas: efficiency, constructive generation, deficit accounting

### Takeaway
Low acceptance rates and their standard remedies (importance sampling, constrained/constructive
generation) are thoroughly documented in statistics and in PBT. "Deficit accounting" is not an
assessment term, but the equivalent practice is routine in hardware functional verification:
every unhit coverage bin must be classified as *hit*, *unreachable*, or *excluded with
justification*, often with a formal proof of unreachability.

### Cited Findings
- Rejection method: draw from a proposal, accept if the sample falls under the target density,
  otherwise redraw; acceptance rate governs efficiency —
  [*Physically Based Rendering*, 4th ed., §13.3](https://pbr-book.org/4ed/Sampling_Algorithms/The_Rejection_Method);
  [STAT 418 lecture notes](https://treese41528.github.io/ComputationalDataScience/Website/part1_foundations/chapter2/ch2_5-rejection-sampling.html).
- Standard remedy framing: accept–reject is presented as one of the "independent random sampling
  methods" with importance sampling as its sibling —
  [Martino, Luengo & Míguez, *Independent Random Sampling Methods*, Springer 2018, ch. 3](https://link.springer.com/chapter/10.1007/978-3-319-72634-2_3).
- Coverage holes in functional verification: "Functional coverage holes can persist after many
  random tests when the stimulus cannot reach a required activation. First check whether the
  stimulus can produce its activation, then use a directed test" —
  [chipdesignmag, *Resolve coverage holes with tests, proofs and exclusions*](http://chipdesignmag.com/guides/coverage-holes).
- "For each one, the team must decide whether to write a new test or to exclude the point as
  impossible. Guessing wastes weeks either way. Formal answers the question exactly" —
  [chipverify, *Formal for Coverage Closure*](https://chipverify.com/formal-verification/formal-for-coverage-closure).
- Coverage bins are classified hit / unhit / unreachable; unreachable is "a structural property of
  the design — it is independent of how much stimulus the testbench generates" —
  [DenseChip, *Holes and Unreachable Bins*](https://densechip.com/topics/verification-first-principles/coverage/holes-and-unreachable-bins);
  [chipverify, *Unreachable Code Analysis*](https://chipverify.com/verification/unreachable-code-analysis).
- Infeasible factor combinations must be declared up front in restricted covering arrays —
  [JMP documentation](https://www.jmp.com/support/help/14/overview-of-covering-arrays.shtml).

### Inferences
- The "deficit ledger" is functionally a coverage-hole report with a three-way verdict (filled,
  unreachable-by-construction, excluded-by-policy). Verification practice is the mature precedent
  for treating "cannot be hit" as a first-class, auditable outcome rather than a failure.
- The design's remedy for low yield (search harder within the cell, then record a deficit) mirrors
  verification's "directed test, then exclusion". Verification adds the option the design lacks in
  the doc as read: *prove* unreachability.
- Nothing in the assessment literature I found reports unfillable blueprint cells as an output
  artifact; ATA would simply fail or return an infeasible LP.

### Gaps
- "Test blueprint infeasibility" as a search phrase returned nothing relevant; I could not find
  assessment literature on diagnosing *why* a blueprint cell cannot be filled.
- No source uses "deficit" language for dataset construction.

---

## Q6. Benchmark construction standards: datasheets, BIG-bench, HELM, Dynabench, data-centric pipelines

### Takeaway
Benchmark documentation standards prescribe *reporting* (motivation, composition, collection,
distribution, maintenance) and *authoring conventions* (task file format, minimum example counts,
keyword taxonomy). None prescribes an ex-ante declarative coverage contract that the generator must
satisfy. If anything, the influential dynamic-benchmark line argues *against* a fixed
specification, in favour of adversarial human-and-model-in-the-loop collection.

### Cited Findings
- Datasheets for Datasets: a structured questionnaire covering motivation, composition, collection
  process, preprocessing/cleaning/labelling, uses, distribution, and maintenance; the point is to
  document the *realised* dataset, not to constrain its construction —
  [Gebru et al., arXiv:1803.09010v8 (2021)](https://arxiv.org/abs/1803.09010);
  [HTML](https://arxiv.org/html/1803.09010v8).
- BIG-bench distinguishes "simplified tasks which are defined by a JSON file" from "programmatic
  tasks"; each task lives in its own directory with a README; the guidance is "Tasks should include
  a minimum of 32 input-output pairs of examples, and we strongly encourage including many more" —
  [BIG-bench repo](https://github.com/google/BIG-bench);
  [task authoring doc](https://github.com/google/BIG-bench/blob/main/docs/doc.md);
  [tasks README](https://github.com/google/BIG-bench/blob/main/bigbench/benchmark_tasks/README.md).
- BIG-bench organises tasks by a keyword taxonomy with per-keyword counts (e.g. "contextual
  question-answering | 22", "reading comprehension | 36") — a post-hoc coverage *description* of the
  benchmark, not a quota the tasks must meet —
  [keywords_to_tasks.md](https://github.com/google/BIG-bench/blob/main/bigbench/benchmark_tasks/keywords_to_tasks.md).
- Dynabench: "human-and-model-in-the-loop dataset creation: annotators seek to create examples that
  a target model will misclassify, but that another person will not"; the explicit argument is that
  static benchmarks are inadequate —
  [Kiela et al., NAACL 2021](https://aclanthology.org/2021.naacl-main.324);
  [dynabench.org](https://dynabench.org/about).
- Adjacent: the Procedural Content Generation Benchmark offers "12 game-related problems with
  multiple variants on each problem", each with its own content representation — i.e. a benchmark
  *for generators*, where the unit of comparison is the generator, not a fixed item set —
  [ACM 2025](https://dl.acm.org/doi/10.1145/3723498.3723794).
- Evaluation of PCG systems separates feature-based evaluation from agent-simulated play and human
  playtesting — [*On the Evaluation of Procedural Level Generation Systems*, ACM 2024](https://dl.acm.org/doi/fullHtml/10.1145/3649921.3650016).

### Inferences
- The design's quota plan is a *construction-time contract*, which is a different genre from a
  datasheet (a *reporting* artifact). The nearest existing artifact type is the test blueprint (Q3),
  not the datasheet.
- BIG-bench's keyword table is the closest thing to a coverage contract in benchmark practice, and it
  is descriptive: tasks are written first, then counted by keyword.
- The generator-as-benchmark framing (PCG Benchmark) is the relevant citation if the CAD generator
  itself is the object being specified, rather than the dataset.

### Gaps
- HELM (Liang et al. 2022) scenarios × metrics structure is plausibly relevant but I did not verify a
  source, so I am not asserting anything about it.
- No benchmark paper found that specifies minimum/target counts per feature cell with a
  deficit-reporting obligation. Absence of evidence, not evidence of absence — the search terms used
  were "datasheets for datasets", "benchmark specification", "BIG-bench task specification".

---

## Q7. Validity predicates over generated items: answer uniqueness, ambiguity, well-posedness

### Takeaway
This is the thinnest area of the seven. There is work on (a) detecting ill-posed/inconsistent
generated math questions, (b) filtering multi-hop items that do not actually require all hops,
(c) diagnosing distractor quality, and (d) AIG's scoring-key QC. I found no work that formalises
"exactly one correct answer over a candidate answer set" as a checkable predicate, and none that
uses a *witness set* under a tolerance.

### Cited Findings
- Generated-question correctness as a first-class problem: "most existing large scale mathematical
  question and answer datasets are composed primarily of synthetically generated QA pairs. A
  critical issue in such datasets is that if the question itself is flawed, such as being ill-posed
  or logically inconsistent, then the answer cannot be correct — underscoring the fundamental
  importance of question correctness." Proposes step-by-step verification —
  [*Let's Verify Math Questions Step by Step*, arXiv 2505.13903](https://arxiv.org/html/2505.13903v2).
- Mathematical consistency as a generation constraint (equation + context → problem, rejecting
  mathematically invalid outputs) —
  [*Math Word Problem Generation with Mathematical Consistency and Problem Context Constraints*,
  EMNLP 2021](https://aclanthology.org/2021.emnlp-main.484.pdf).
- Necessity-of-each-hop filter ("connected reasoning") — a generated item is rejected if any hop is
  dispensable — [MuSiQue, TACL 2022](https://aclanthology.org/2022.tacl-1.31.pdf).
- Distractor quality decomposed into "semantic plausibility, semantic uniqueness, and lexical
  distinctiveness", with an interpretable diagnostic tool for option-level inspection —
  [MCQ-Diag, AACL/AIMEdCon 2026](https://aclanthology.org/2026.aimecon-main.28.pdf).
- Distractor generation literature is large but focused on plausibility, not on guaranteeing a single
  correct option: a survey covering 60 studies (2009–2024) —
  [PeerJ Computer Science 2441](https://peerj.com/articles/cs-2441);
  [EMNLP 2024 survey](https://aclanthology.org/2024.emnlp-main.799.pdf).
- AIG's dual-component QC "checks the factual correctness of the scoring key" —
  [Sommer & Arendasy 2025](https://www.mdpi.com/2079-3200/13/8/102).

### Inferences
- The nearest precedents are all *per-item* checks: is the key factually right (AIG), is the equation
  consistent with the text (MWP), does the item need all hops (MuSiQue), is each distractor
  semantically distinct (MCQ-Diag). The design's check is *set-level*: no answer outside the final set
  produces the accepted answer, and within the final set all members agree within tolerance.
- The "witness set" idea (two symmetric faces both yielding the same area ⇒ still answer-unique)
  appears to have no counterpart in the literature; ambiguity work treats multiple correct answers as
  a defect, whereas the design admits them as a legitimate equivalence class.

### Gaps
- No source found on formal "well-posedness" predicates for procedurally generated questions over a
  structured domain model (as opposed to free-text LLM-generated questions).
- No source found on tolerance-based answer equivalence as a uniqueness criterion.

---

## Architecture match map

Legend for the three layers: **G** = generative model that produces candidate items; **V** =
validity filter / predicate gate on candidates; **S** = global selection to a dataset-level
specification (blueprint/quota).

| Precedent | G | V | S | What it actually does | What it lacks vs the design |
|---|---|---|---|---|---|
| Item-model AIG (Gierl & Lai 2012/2016; Gierl & Haladyna 2012) | ✅ enumerate radical×incidental space | ⚠️ dual-component QC only (scoring-key correctness, DIF screening) | ❌ | Item model = fixed template + declared variable slots; assembly fills slots | No search; no answer-set semantics; no dataset-level counts |
| Cognitive design system / LLTM targeting (Embretson 2004; Sun, Liu & Luo 2019) | ✅ | ❌ | ❌ | Predict item difficulty from stimulus features; validate by regression (R²=0.77) | Target is predicted, not searched; no per-cell quotas |
| Automatic min-max (Arendasy & Sommer 2012, via Frontiers 2023 review) | ✅ | ❌ | ❌ | Build the construct into the generator so min/max difficulty can be requested | Difficulty is a scalar target, not a structural cell |
| Item cloning / item families (Glas & van der Linden 2003) | ✅ | ❌ | ❌ | Same model, different incidentals; siblings assumed parameter-equivalent | No validity predicates; no blueprint |
| Testlets / item bundles (Wainer & Kiely 1987) | ❌ | ❌ | ❌ | Shared stimulus → local dependence; modelled in IRT | Not generative; no chained answers |
| Automated test assembly / shadow tests (van der Linden 2005; van der Linden & Reese 1998) | ❌ | ❌ | ✅ 0-1 LP / network flow over a fixed pool | Select items to satisfy blueprint counts, exposure caps, enemy constraints | No generation; no deficits (infeasible ⇒ no solution) |
| Test blueprint / table of specifications (assessment practice) | ❌ | ❌ | ✅ cells with item counts | Two-way topic × objective chart with counts | Purely human; no generation, no feasibility analysis |
| Covering arrays / combinatorial testing (NIST; Colbourn; Cohen et al.) | ⚠️ constructs a design matrix, then instantiates | ❌ | ✅ t-way coverage, variable strength, restrictions | Guarantee every t-way tuple of factor levels appears | Unordered tuples only; no per-instance search; no ordered profiles |
| Quota / stratified sampling (survey methodology) | ❌ | ❌ | ✅ fixed counts per subgroup | Fill quotas per subgroup; proportional allocation | No generative model; no validity |
| Declarative constraint data generation (SIGMOD 2011; arXiv 1902.00397; Kamino) | ✅ | ✅ constraints on records | ⚠️ distributional constraints on columns | Generate records satisfying declarative constraints | Record-level, not item-level; no blueprint cells |
| PBT generator tuning (PACMPL 2025; ICSE 2024; Etna) | ✅ | ⚠️ preconditions act as filters | ⚠️ target distribution over values | Tune generator weights to hit a desired input distribution | No cell counts, no deficit ledger, no infeasibility verdict |
| Coverage-guided fuzzing seed scheduling (e.g. AFL/libFuzzer line; graph-centrality seed scheduling, S&P 2022) | ✅ mutate | ⚠️ crash/sanitizer filters | ✅ coverage-gap-driven scheduling | Scheduler picks which seed to mutate next based on coverage gain | Scheduler orders *existing* seeds; no blueprint, no quotas |
| Multi-hop composition (MuSiQue 2022; HotpotQA 2018; Socratic subquestions 2022) | ✅ compose hops | ✅ connected-reasoning filter | ❌ | Build chains where later hops consume earlier answers | No quota layer; no derivation-depth control |
| Benchmark documentation (Datasheets 2021; BIG-bench 2022; Dynabench 2021) | ❌ | ❌ | ❌ (descriptive only) | Report composition and collection after the fact | No ex-ante contract |
| Hardware verification coverage closure | ❌ | ✅ | ✅ bin coverage with hit/unreachable/excluded verdicts | Classify every unhit bin; prove unreachability | Not generative; not item-shaped |

### The combination

The design's three-part combination is:

1. **per-instance local search** over a graph-derived candidate answer set, where the search object
   is a *narrowing chain* and the acceptance condition is a set-level uniqueness predicate;
2. **a global quota scheduler** over a multi-dimensional cell grid (step count × stratum profile ×
   clue type × target category) with minimums, targets and balance;
3. **deficit accounting** as a first-class output when a cell cannot be filled.

I found **no single precedent covering all three**, and no precedent covering (1)+(3). Each
component has a strong independent lineage:

- (1) alone: nearest is AIG's item-model instantiation, but that is enumeration of a declared slot
  space, not search over an answer set. No AIG work uses set-cover, narrowing chains, or a
  "possible-answer set" as the search state.
- (2) alone: nearest is ATA/LP and shadow tests (formal, optimising, over a pool) and covering
  arrays (formal, combinatorial, unordered). The *ordered profile* dimension is absent from both.
- (3) alone: nearest is hardware-verification coverage closure (hit/unreachable/excluded with proof)
  and, weakly, restricted covering arrays (declare infeasible combinations up front). Assessment
  literature does not report unfillable blueprint cells.
- (2)+(3) together over *generated* items: no precedent found.
- (1)+(2) together: the shadow-test architecture (re-solve a global constraint model at each local
  decision) is the closest published *architectural* analogue, but its local decision is "which
  existing item to administer", not "which item to synthesise".

### Negative / inconclusive findings (explicit)

- **No direct precedent for "per-instance local search + global quota scheduler + feasibility
  deficits" as a combined pattern.** This is absence of evidence from ~13 targeted searches across
  educational measurement, combinatorial testing, PBT, constraint-based data generation, and
  benchmark methodology. It is not proof of absence; the terms "quota scheduler", "deficit ledger",
  and "task synthesiser" are not terms of art in any of these literatures, so keyword search may
  simply have missed the equivalent concept under different naming.
- **No source found** that treats an *ordered* stratum/clue profile as a coverage dimension.
- **No source found** on "test blueprint infeasibility" as a diagnosis problem in assessment.
- **No source found** that uses "deficit" or "shortfall" accounting for dataset construction.
- **No source found** on formal well-posedness predicates for procedurally generated items over a
  domain model, nor on tolerance-based answer equivalence for uniqueness.
- **No source found** on scaffolded item chains where sub-question k+1 binds to the *answer* of
  sub-question k in assessment (as opposed to shared-stimulus testlets).
- **Inconclusive:** whether any AIG programme drives generation from a target cell in a blueprint
  rather than from a target difficulty scalar. The "automatic min-max" approach is the only
  target-driven variant I found, and it targets a scalar.
- **Inconclusive / unverified:** HELM's scenario structure; I did not fetch a primary source.
- **Terminology hazard:** "blueprint" means (a) the test-level specification in assessment, (b) an
  item model (Embretson 2002, per Gierl's terminology list), and (c) a coverage specification in
  verification. Any citation should disambiguate.

---

## Citation list (verified author/year/title/venue/URL)

Educational measurement / AIG
- Gierl, M. J., & Haladyna, T. M. (Eds.). (2012). *Automatic Item Generation: Theory and Practice*.
  Routledge. https://doi.org/10.4324/9780203803912 —
  https://www.taylorfrancis.com/books/edit/10.4324/9780203803912/automatic-item-generation-mark-gierl-thomas-haladyna
- Gierl, M. J., & Lai, H. (n.d., NCME ITEMS module). *Using Automated Processes to Generate Test
  Items*. https://ncme.org/wp-content/uploads/2025/10/Module-34-Automated-Item-Generation-Gierl-Lai.pdf
- Gierl, M. J., & Lai, H. (2016). *Using Automatic Item Generation to Create Solutions and
  Rationales for Computerized Formative Testing*. PMC5978592 —
  https://pmc.ncbi.nlm.nih.gov/articles/PMC5978592/
- Sommer, M., & Arendasy, M. (2025). Automatic- and Transformer-Based Automatic Item Generation: A
  Critical Review. *Journal of Intelligence*, 13(8), 102.
  https://doi.org/10.3390/jintelligence13080102 — https://www.mdpi.com/2079-3200/13/8/102
- Jahn, P., Jendryczko, D., & Nussbeck, F. W. (2026). Automatic Item Generation Measurement Models
  Respecting the Stochastic Sampling Space for Cross-Classified and Two-Level Sampling of Subjects
  and Incidentals. *Applied Psychological Measurement*.
  https://journals.sagepub.com/doi/abs/10.1177/01466216261453386
- Sun, L., Liu, Y., & Luo, F. (2019). Automatic Generation of Number Series Reasoning Items of High
  Difficulty. *Frontiers in Psychology*, 10, 884. https://doi.org/10.3389/fpsyg.2019.00884
- *Automatic item generation: foundations and machine learning-based approaches for assessments*
  (2023). *Frontiers in Education*, 8, 858273. https://doi.org/10.3389/feduc.2023.858273
- *Feasibility assurance: a review of automatic item generation in medical assessment* (2022).
  PMC8886703 — https://pmc.ncbi.nlm.nih.gov/articles/PMC8886703/
- Wainer, H., & Kiely, G. L. (1987). Item Clusters and Computerized Adaptive Testing: A Case for
  Testlets. *Journal of Educational Measurement*, 24(3), 185–201.
  https://onlinelibrary.wiley.com/doi/10.1111/j.1745-3984.1987.tb00274.x/abstract
- Glas, C. A. W., & van der Linden, W. J. *Computerized Adaptive Testing with Item Cloning*.
  https://research.utwente.nl/en/publications/computerized-adaptive-testing-with-item-cloning/
- van der Linden, W. J. (2005). *Linear Models for Optimal Test Design*. Springer (Statistics for
  Social and Behavioral Sciences). ISBN 978-0-387-20272-3. Record:
  https://casbs.stanford.edu/people/wim-j-van-der-linden
- van der Linden, W. J., & Glas, C. A. W. (Eds.). (2010). *Elements of Adaptive Testing*. Springer.
  https://link.springer.com/book/10.1007/978-0-387-85461-8
- van der Linden, W. J., & Glas, C. A. W. (Eds.). (2000). *Computerized Adaptive Testing: Theory and
  Practice*. Kluwer/Springer. https://link.springer.com/book/10.1007/0-306-47531-6
  (This is the volume that records the shadow-test history: van der Linden & Reese 1998 using 0-1
  LP, and Cordova 1998 following Armstrong & Jones 1992's network-flow approach.)
- *Item exposure and utilization control methods for optimal test assembly* (2023).
  *Behaviormetrika*. https://link.springer.com/article/10.1007/s41237-023-00214-1
- Fives, H., & DiDonato-Barnes, N. *Classroom Test Construction: The Power of a Table of
  Specifications*. ERIC EJ1005136 — https://files.eric.ed.gov/fulltext/EJ1005136.pdf

Combinatorial testing / coverage
- Kuhn, D. R., Kacker, R. N., & Lei, Y. (2021). *Factorials Experiments, Covering Arrays, and
  Combinatorial Testing*. NIST.
  https://csrc.nist.gov/CSRC/media/Projects/automated-combinatorial-testing-for-software/documents/MCSFactorialCACT20210521.pdf
- Kuhn, D. R., Kacker, R. N., & Lei, Y. (2012). *Combinatorial Coverage Measurement* (NIST IR 7878).
  https://nvlpubs.nist.gov/nistpubs/ir/2012/NIST.IR.7878.pdf
- NIST CSRC, *Combinatorial Methods for Trust and Assurance* (FAQ; ACTS).
  https://csrc.nist.gov/projects/automated-combinatorial-testing-for-software/faqs
- NIST, *Covering Array Tables*. https://math.nist.gov/coveringarrays/coveringarray.html
- JMP, *Overview of Covering Arrays* (restricted covering arrays; cites Cohen et al. 2007,
  Morgan 2009). https://www.jmp.com/support/help/14/overview-of-covering-arrays.shtml

Sampling methodology
- CASRAI, *Quota Sampling: Definition, Method & Examples*. https://casrai.org/guides/quota-sampling
- SAGE Encyclopedia of Educational Research, Measurement, and Evaluation, *Quota Sampling*.
  https://methods.sagepub.com/ency/edvol/sage-encyclopedia-of-educational-research-measurement-evaluation/chpt/quota-sampling
- UK House of Commons Library, *Survey sampling* (stratified sampling).
  https://commonslibrary.parliament.uk/research-briefings/sn04447/

Constraint-based / declarative generation, PBT
- *Data generation using declarative constraints*. SIGMOD 2011.
  https://dl.acm.org/doi/10.1145/1989323.1989395
- *Practical Constraint Solving for Generating System Test Data*. arXiv:1902.00397.
  https://arxiv.org/html/1902.00397v4
- *Kamino: Constraint-Aware Differentially Private Data Synthesis*. VLDB 14:1886.
  http://www.vldb.org/pvldb/vol14/p1886-ge.pdf
- *Tuning Random Generators: Property-Based Testing as Probabilistic Programming*. PACMPL 2025.
  https://dl.acm.org/doi/pdf/10.1145/3763082
- *Property-Based Testing in Practice*. ICSE 2024.
  https://www.cis.upenn.edu/~bcpierce/papers/icse24-pbt-in-practice
- *Etna: An evaluation platform for property-based testing*. arXiv:2603.27002.
  https://arxiv.org/html/2603.27002v3
- Martino, L., Luengo, D., & Míguez, J. (2018). *Independent Random Sampling Methods*, ch. 3
  "Accept–Reject Methods". Springer. https://link.springer.com/chapter/10.1007/978-3-319-72634-2_3
- Pharr, Jakob & Humphreys, *Physically Based Rendering*, 4th ed., §13.3 "The Rejection Method".
  https://pbr-book.org/4ed/Sampling_Algorithms/The_Rejection_Method

Multi-hop / dependent questions
- Yang, Z., Qi, P., Zhang, S., Bengio, Y., Cohen, W. W., Salakhutdinov, R., & Manning, C. D. (2018).
  *HotpotQA: A Dataset for Diverse, Explainable Multi-hop Question Answering*. EMNLP.
  https://aclanthology.org/D18-1259.pdf
- Trivedi, H., Balasubramanian, N., Khot, T., & Sabharwal, A. (2022). *MuSiQue: Multihop Questions
  via Single-hop Question Composition*. TACL. https://aclanthology.org/2022.tacl-1.31.pdf
- *Automatic Generation of Socratic Subquestions for Teaching Math Word Problems*. EMNLP 2022.
  https://aclanthology.org/2022.emnlp-main.277.pdf
- *Chain-of-Question: A Progressive Question Decomposition Approach for Complex Knowledge Base
  Question Answering*. Findings of ACL 2024. https://aclanthology.org/2024.findings-acl.283.pdf
- *CQG: A Simple and Effective Controlled Generation Framework for Multi-hop Question Generation*.
  ACL 2022. https://aclanthology.org/2022.acl-long.475.pdf

Validity / ambiguity / well-posedness
- *Let's Verify Math Questions Step by Step*. arXiv:2505.13903.
  https://arxiv.org/html/2505.13903v2
- *Math Word Problem Generation with Mathematical Consistency and Problem Context Constraints*.
  EMNLP 2021. https://aclanthology.org/2021.emnlp-main.484.pdf
- *MCQ-Diag: Supporting Distractor Quality Review Through Interpretable Semantic and Lexical
  Diagnostics*. 2026. https://aclanthology.org/2026.aimecon-main.28.pdf
- *Distractor Generation in Multiple-Choice Tasks: A Survey of Methods, Datasets, and Evaluation*.
  EMNLP 2024. https://aclanthology.org/2024.emnlp-main.799.pdf
- *Automatic distractor generation in multiple-choice questions: a systematic literature review*.
  PeerJ Computer Science 2441. https://peerj.com/articles/cs-2441

Benchmark methodology
- Gebru, T., Morgenstern, J., Vecchione, B., Wortman Vaughan, J., Wallach, H., Daumé III, H., &
  Crawford, K. (2021). *Datasheets for Datasets*. arXiv:1803.09010.
  https://arxiv.org/abs/1803.09010
- *BIG-bench* (Srivastava et al.). https://github.com/google/BIG-bench ;
  authoring guidance https://github.com/google/BIG-bench/blob/main/docs/doc.md ;
  keyword taxonomy https://github.com/google/BIG-bench/blob/main/bigbench/benchmark_tasks/keywords_to_tasks.md
- Kiela, D., et al. (2021). *Dynabench: Rethinking Benchmarking in NLP*. NAACL.
  https://aclanthology.org/2021.naacl-main.324
- *The Procedural Content Generation Benchmark*. ACM 2025.
  https://dl.acm.org/doi/10.1145/3723498.3723794
- *On the Evaluation of Procedural Level Generation Systems*. ACM 2024.
  https://dl.acm.org/doi/fullHtml/10.1145/3649921.3650016

Verification / coverage closure
- chipdesignmag, *Resolve coverage holes with tests, proofs and exclusions*.
  http://chipdesignmag.com/guides/coverage-holes
- chipverify, *Formal for Coverage Closure*.
  https://chipverify.com/formal-verification/formal-for-coverage-closure
- DenseChip, *Holes and Unreachable Bins*.
  https://densechip.com/topics/verification-first-principles/coverage/holes-and-unreachable-bins
- chipverify, *Unreachable Code Analysis*.
  https://chipverify.com/verification/unreachable-code-analysis

Fuzzing seed scheduling (for the "global scheduler over a candidate corpus" analogy)
- *Effective Seed Scheduling for Fuzzing with Graph Centrality Analysis*. IEEE S&P 2022.
  https://arxiv.org/html/2203.12064v2
- *Fuzzing at Scale: The Untold Story of the Scheduler*. arXiv:2406.18058.
  https://arxiv.org/html/2406.18058v2
