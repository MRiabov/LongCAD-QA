# Algorithmic / theoretical prior art for the clue-chain task-construction mechanism

Scope note: this file maps the construction mechanism described in
`plans/nov-19/03b-task-construction-design.md` onto published mathematics. It does
not evaluate the design. Everything below is prior art, a formal restatement, or a
recorded negative finding.

Working restatement used throughout (derived from the design doc, not from any source):

- `U` = finite candidate-answer set for one target category.
- Clue `i` is a typed predicate; its **selection set** is `A_i = {u ∈ U : P_i(u) = true}`.
  Applying a clue is intersection: `S_i = S_{i-1} ∩ A_i`.
- Every clue is true of the intended target `t`, so `t ∈ A_i` for all `i`.
- Every clue strictly shrinks: `S_i ⊊ S_{i-1}`.
- The final set `S_n = ∩ A_i` is answer-unique: all survivors agree on the answer
  value within tolerance (for identity answers, `S_n = {t}`).

Under that reading the chain is (a) a **conjunction of tests** true of `t` and false of
every distractor, (b) whose test family is an **inclusion-minimal cover** of the
distractor set, (c) whose length is a **set-cover cardinality**, and (d) which is
**non-adaptive** at solve time (the intersection is order-independent; the order is a
presentation/dependency order, not a branching order). Sections 1–7 map each of those
four aspects to literature; section 8 records what I could not find.

---

## 1. Is "find a minimal sequence of predicates that isolates one element of a candidate set" a named problem?

### Takeaway

Yes — six times over, in six literatures that do not cite each other. The single-target
version of the design's `cover(distractors, facts)` **is exactly the set-cover problem**
(universe = distractors, set per fact = distractors that fact falsifies). The all-pairs
version is the **minimum test cover / minimum test collection** problem. The
conjunctive-rule version is the **minimal discriminant description** (Michalski) or
**minimal complex** (Grzymala-Busse). The version-space version is **teaching dimension**.
The sequential version is **optimal test sequencing / optimal decision tree design**.
The graph version is **separating systems / identifying codes / metric dimension**.

### Cited Findings

**Master map (design element → published name → source):**

| Design element | Published name | Primary source | Covers | Does not cover |
|---|---|---|---|---|
| `U` = possible-answer set | version space; hypothesis space; candidate set; item set | Mitchell 1982; De Bontridder et al. 2003 | the object | — |
| A clue (predicate → subset of `U`) | test; attribute test; membership query; feature | test cover literature; FSM "test" | the object | three-valued/undefined case is rare there |
| Applying a clue = intersection | conjunction of literals; "complex" | Michalski AQ; Grzymala-Busse LERS | exact | — |
| Chain isolating one target | minimal discriminant description; minimal complex; characteristic/discriminant rule | Michalski; Grzymala-Busse | exact (single target vs. rest) | ordering, stratification, answer step |
| Chain length minimal | minimum test cover / minimum test collection; minimum decision tree depth | Garey & Johnson; Hyafil & Rivest 1976 | exact | — |
| `cover(distractors, facts)` | **set cover** | Karp 1972; Chvátal 1979; Feige 1998 | exact (this is literally set cover) | — |
| Answer-unique, not entity-unique | identification up to an equivalence class; "equivalence class determination" | Golovin & Krause 2010/2011 | exact | tolerance is usually exact equality |
| Minimum clue set identifying the target | teaching dimension / witness set | Goldman & Kearns 1995 | near-exact | teaching sets use positive *and* negative labels; max over concepts |
| Ordered clue sequence | decision list; separate-and-conquer rule list; sequential test sequence | Rivest 1987; Fürnkranz 1999; Pattipati & Alexandridis 1990 | the ordering | — |
| Per-clue derivation depth S0–S5 | **no match found** (nearest: test cost; hop count) | see §6 | partial | the depth semantics |
| Distractors = penultimate surviving set | near-miss / contrast set / residual ambiguity class | see §8 | partial | not formalised as a construction rule |

**Definitions and results, by literature:**

- **Test cover.** Given items `X` and tests `T ⊆ 2^X`, a test cover is a subfamily such
  that "for any [pair] of items there is a test in the selection that contains exactly one
  of the two items". "It is known that the problem is NP-hard and that the greedy
  algorithm has a performance ratio O(log m)." — [De Bontridder, Halldórsson, Halperin,
  Shachnai, Telle, *Approximation algorithms for the test cover problem*, Math.
  Programming 95(3), 2003](https://link.springer.com/article/10.1007/s10107-003-0414-6)
- The problem appears in Garey & Johnson's NP-completeness compendium under the name
  **Minimum Test Collection**, which is why the algorithms literature uses both names —
  [Garey & Johnson, *Computers and Intractability*, 1979](https://perso.limos.fr/~palafour/PAPERS/PDF/Garey-Johnson79.pdf);
  see also the worked discussion of the G&J statement at
  [cs.stackexchange "Example of Minimum Test Collection Problem"](https://cs.stackexchange.com/questions/81187/example-of-minimum-test-collection-problem).
- No PTAS for Minimum Test Collection unless P=NP; approximation algorithms exist for
  the case of small test cardinality — [Halldórsson, Halperin et al., *On the
  approximability of the minimum test collection problem*, ESA 2001](https://link.springer.com/doi/10.1007/3-540-44676-1_13).
- Parameterised version: "Test r-Cover parameterized above [a] bound is unlikely to be
  fixed-parameter tractable; in fact ... it is para-NP-complete" —
  [Crowston et al., *Parameterizations of Test Cover with Bounded Test Sizes*,
  arXiv:1209.6528](https://ar5iv.labs.arxiv.org/html/1209.6528).
- Applied instance of exactly the design's problem shape (place sensors so that every
  single fault is uniquely localised, then solve as minimum test cover, NP-hard) —
  [Sela Perelman, Abbas, Koutsoukos, Amin, *Sensor placement for fault location
  identification in water networks: a minimum test cover approach*,
  arXiv:1507.07134](https://arxiv.org/html/1507.07134v3).

- **Minimal discriminant description / minimal complex (the closest single-target
  match).** Michalski's AQ family learns "discriminant descriptions": "A cover of a
  concept is a disjunction of complexes describing all positive examples and none of the
  negative examples" — i.e. a complex is a conjunction of attribute tests true of the
  target and false of all negatives. — [Michalski, *A Theory and Methodology of Inductive
  Learning* (MLI preprint 90-11)](https://www.mli.gmu.edu/papers/91-95/90-11.pdf);
  [Cervone et al., *Algorithm quasi-optimal (AQ) learning*, WIREs 2010](http://geoinf.psu.edu/publications/2010_WIRES_AQLearning_Cervone.pdf).
- The "smallest set of attribute-value pairs" version is named **minimal discriminant
  description** by Michalski and reappears in rough-set rule induction as the **minimal
  complex**: "Set T is a minimal complex of B if and only if B depends on T and ..." —
  [Grzymala-Busse, *A New Version of the Rule Induction System LERS*, Fundamenta
  Informaticae 31, 1997](https://journals.sagepub.com/doi/pdf/10.3233/FI-1997-3113);
  [Stefanowski, *On rough set based approaches to induction of decision rules*](https://citeseerx.ist.psu.edu/viewdoc/download?doi=10.1.1.294.9520&rep=rep1&type=pdf)
  explicitly notes "the notion of the minimal discriminant description introduced by
  Michalski ... and similar one considered by Grzymala".
- LEM2/LERS compute these heuristically, not optimally — the same greedy-cover shape as
  the design's `cover(distractors, facts)` —
  [Grzymala-Busse, *Rule Induction* (chapter)](https://people.eecs.ku.edu/~jerzygb/Rule-Induction-new.pdf).

- **Set cover (the reduction target).** The single-target case is set cover: universe
  `U \ {t}`, and fact `f` gives the set of distractors it falsifies. Set cover is
  NP-hard, greedy achieves `H_n = ln n + O(1)`, and `(1-ε) ln n` inapproximability holds
  unless NP ⊂ DTIME(n^{O(log log n)}) — [Feige 1998, via the standard set-cover
  summary](https://en.wikipedia.org/wiki/Set_cover_problem); the `O(log m)` greedy ratio
  for the test-cover special case is stated in
  [De Bontridder et al. 2003](https://link.springer.com/article/10.1007/s10107-003-0414-6).

### Inferences

- **Equivalence 1 (chain = conjunction).** Because the target satisfies every clue, the
  chain is the conjunctive concept `A_1 ∧ ... ∧ A_n` restricted to `U`; the final set is
  its extension. This is precisely a "complex" in Michalski's sense, and precisely a
  "minimal discriminant description" when the extension is `{t}`.
- **Equivalence 2 (strict shrinkage = irredundant cover).** Claim: every step strictly
  shrinks **iff** the chosen test family is an inclusion-minimal cover of `U \ {t}`.
  *Proof sketch:* if `S_{i-1} ⊆ A_i` then `∩_{j≠i} A_j ⊆ ∩_{j<i} A_j ⊆ A_i`, so dropping
  `A_i` leaves the final intersection unchanged; conversely if dropping `A_i` leaves the
  intersection unchanged then `S_{i-1} ∩ A_i = S_{i-1}`. So the design's "every clue
  strictly narrows" constraint is the standard notion of an **irredundant / minimal
  cover**, not a separate invention.
- **Equivalence 3 (order is presentational).** Set intersection is commutative, so the
  final set does not depend on clue order. The chain is therefore a *linear, non-branching
  filter pipeline*, not an adaptive decision tree: no clue is skipped and no different
  clue is asked on the false branch. In FSM-testing vocabulary this is the **preset**
  (non-adaptive) regime, not the adaptive one (§4). The only order-sensitive content is
  the *binding* structure (S3/S4 clues referring to "the face selected in step 1"), which
  makes the object closer to a **query plan / pipeline of selections** than to a tree.
- The "possible-answer set" narrowing is literally a **version space** in Mitchell's
  sense (the set of candidates still consistent with everything observed), but driven by
  *tests the teacher chose*, not by labelled examples. That combination — version space +
  chosen tests — is the "binary search in version space" / membership-query setting, not
  standard candidate elimination.
- Because tests are restricted to graph-computable predicates, the unrestricted
  information-theoretic bound `⌈log2 |U|⌉` (§5) is only a lower bound; the actual minimum
  is the restricted-test-cover optimum.

### Gaps

- No source found that treats "clue chain" as a first-class object distinct from (a) the
  unordered test cover and (b) the adaptive decision tree. Every source collapses to one
  of the two.
- I did not verify whether the design's "target chain length as a search parameter"
  (i.e. *find an irredundant cover of length exactly k*) has a named decision problem.
  Closest standard objects are "minimal/irredundant cover of size ≥ k" (upper
  irredundance in hypergraphs) — **not verified in this pass**, see §8.
- The `unknown` third truth value has no counterpart in test cover or teaching dimension;
  the nearest literature is missing-attribute handling in decision trees (Quinlan's
  unknown-value methods) — **not verified in this pass**.

---

## 2. Optimal decision trees / twenty questions: formulations and results

### Takeaway

The design's "shortest chain" objective is the classic **optimal binary identification
procedure** problem: minimise the expected (or worst-case) number of tests needed to
identify an unknown object. It is NP-complete (Hyafil & Rivest 1976), NP-hard to
approximate within `Ω(log N)` even for binary tests (Chakaravarthy et al. 2007/2011),
and the greedy/information-gain heuristic is provably not optimal (Garey 1972). The
literature's standard object is a **branching** tree; the design's chain is the
degenerate linear case.

### Cited Findings

- The problem was formalised as **binary identification procedures**: "Binary
  identification problems model a variety of actual problems" and an optimal procedure
  minimises expected tests — [Garey, *Optimal Binary Identification Procedures*, SIAM J.
  Appl. Math. 23(2):173–186, 1972](https://doi.org/10.1137/0123019).
- Garey also showed the natural heuristic fails: "We show that this technique does not
  necessarily yield the optimal procedure" — [Garey, *Simple Binary Identification
  Problems*, IEEE Trans. Computers, 1972](https://ieeexplore.ieee.org/document/5009013/).
- "Constructing optimal binary decision trees is NP-complete", where an optimal tree
  "minimizes the expected number of tests required to identify the unknown object" —
  [Hyafil & Rivest, Information Processing Letters 5(1):15–17,
  1976](https://www.sciencedirect.com/science/article/pii/0020019076900958);
  [DBLP record](https://dblp.org/rec/journals/ipl/HyafilR76).
- Approximation: [Adler & Heeringa, *Approximating Optimal Binary Decision Trees*,
  Algorithmica, 2012 (DOI 10.1007/s00453-011-9510-9)](https://link.springer.com/article/10.1007/s00453-011-9510-9).
- **Entity identification decision trees (UDT)** — the exact "identify one entity among
  N using attribute tests, minimise average tests" formulation: greedy gives an
  `O(log N)` ratio for binary tables; "it is NP-hard to approximate the problem within a
  factor of Ω(log N), even for binary tables (i.e., K=2)" —
  [Chakaravarthy, Pandit, Roy, Awasthi, Mohania, PODS 2007](https://dl.acm.org/doi/10.1145/1265530.1265538),
  [ACM TODS 2011](https://dl.acm.org/doi/10.1145/1921659.1921661),
  [PDF](https://cse.iitd.ac.in/~pandit/dt.pdf).
- Greedy-by-information-gain is the ID3 rule — [Quinlan, *Induction of Decision Trees*,
  Machine Learning 1:81–106, 1986](https://hunch.net/~coms-4771/quinlan.pdf).
- Modern exact optimal-tree solving (DP + search, bounded depth/leaf count) —
  [Demirović et al., *MurTree*, JMLR 23, 2022](https://jmlr.csail.mit.edu/papers/volume23/20-520/20-520.pdf).
- Twenty-questions **with lies**: the Rényi–Ulam problem and its state of the art are
  surveyed in [Pelc, *Searching games with errors — fifty years of coping with liars*,
  TCS 270:71–109, 2002](https://www.sciencedirect.com/science/article/pii/S0304397501003036);
  the founding result for binary search with errors is Rivest, Meyer, Winklmann & Werman,
  *Coping with errors in binary search procedures*, JCSS 20(3), 1980, as cited there.

### Inferences

- The design's "greedy cover = shortest chain" is the same claim as "information-gain
  greedy gives the optimal tree", which is false in general; the correct statements are
  the `H_n` / `O(log N)` approximation ratios above and the `Ω(log N)` hardness. Recorded
  as a mapping, not as advice.
- The design's chain is the **non-adaptive (preset) special case** of the decision-tree
  problem: it corresponds to a tree in which every internal node has only one non-empty
  child. Chakaravarthy et al.'s UDT is the adaptive version; the `Ω(log N)` hardness for
  the adaptive version transfers to the non-adaptive version, but the non-adaptive
  version is not merely a special case of the tree objective — it is set cover, which has
  a *tighter* `ln n` inapproximability (§1).
- "Twenty questions with noise" is relevant only if clues can be mis-evaluated; the
  design's clues are deterministic, so this branch of the literature is a *non*-match.

### Gaps

- I did not find a treatment of "minimum number of *non-adaptive* tests to identify one
  entity, with a restricted test family and a fixed target length" as its own named
  problem; the non-adaptive identification literature is group-testing-flavoured (§5)
  and the entity-identification literature is adaptive.
- Worst-case vs. average-case objective: the design has no probability distribution over
  answers, so it sits in the worst-case (`min depth`) column, which is the
  Laber–Nogueira / minimum-height-decision-tree line — **not verified in this pass**.

---

## 3. Machine teaching / teaching dimension: is this exactly teaching dimension?

### Takeaway

**Almost, but not exactly.** Teaching dimension is "the minimum number of examples a
teacher must reveal to uniquely identify any concept in the class", maximised over
concepts. The design's per-target minimum clue set is the *inner* term of that
definition (a minimum teaching/witness set for one concept), so the design's quantity is
`min{|T| : T is a teaching set for t}`, while `td(C)` is `max_t` of it. The structural
differences: teaching sets are *labelled examples* (both positive and negative labels are
available), whereas a clue chain only ever keeps the **true** branch.

### Cited Findings

- Definition: `td(C) = max_{c∈C} min_{T∈T(c)} |T|`, "the minimum number of examples a
  teacher must reveal to uniquely identify any concept in the class"; "the optimal
  teaching sequence is allowed to vary with the target concept, as opposed to the
  universal identification sequences of Goldman, Kearns and Schapire" —
  [Goldman & Kearns, *On the Complexity of Teaching*, JCSS 50(1):20–31,
  1995](https://www.cis.upenn.edu/~mkearns/papers/teaching.pdf).
- "the minimum size of a witness set for `c` in `C`" — the term **witness set** is the
  standard synonym for teaching set —
  [Wikipedia, *Teaching dimension*](https://en.wikipedia.org/wiki/Teaching_dimension);
  a clean lecture-note derivation is
  [Hsu's Columbia scribe notes](https://www.cs.columbia.edu/~djhsu/coms6998-f17/student-work/scribe-notes/teaching_dimension.pdf).
- Bridge to query complexity: the **extended teaching dimension** `t0` (Hegedűs 1995)
  satisfies `max{t0, log2 |C|} ≤ #MQ(C) ≤ t0 log2 |C|`, where `#MQ` is worst-case
  membership-query count — [Hanneke, *Teaching Dimension and the Complexity of Active
  Learning*, 2007](https://web.ics.purdue.edu/~hanneke/docs/2007/hanneke-teaching-dimension.pdf).
  The `log2 |C|` term is the twenty-questions lower bound reappearing.
- Field overview and the dimensions along which teaching models vary (batch/sequential,
  adaptive/non-adaptive, teacher/learner knowledge) —
  [Zhu, Singla, Zilles, Rafferty, *An Overview of Machine Teaching*,
  arXiv:1801.05927](https://arxiv.org/abs/1801.05927).
- Complexity of the recursive variant: "Study computational complexity of recursive
  teaching dimension (RTD) when the concept class is given explicitly as input" —
  [Manurangsi, *A note on hardness of computing recursive teaching dimension*, IPL
  2024](https://www.sciencedirect.com/science/article/abs/pii/S0020019023000728).

### Inferences

- Mapping: `U` ↔ concept class `C`; target `t` ↔ target concept; a clue's selection set
  `A_i` ↔ the set of concepts consistent with one labelled example; `S_i` ↔ the version
  space after `i` examples. Under this mapping the design computes a **minimum teaching
  set for one concept**, not the teaching dimension of the class.
- The important disanalogy: a labelled example constrains both ways (it says "in" or
  "out"), while the design's clue only ever says "in" (the false branch discards without
  being used as information). In teaching terms the design uses only **positive
  examples**, so its `S_i` shrinks by elimination of everything the positive example
  contradicts — which is why the underlying optimisation collapses to set cover rather
  than to the (harder) teaching-set optimisation over both labels.
- The design's "witness set" (final survivors that all give the same answer) is a
  **different** use of the phrase from the teaching literature's "witness set"
  (= teaching set). Flagged because it is a citation trap.

### Gaps

- I could not verify a primary citation for "computing the teaching dimension is NP-hard"
  in the general case; the only hardness result I confirmed is for the recursive variant
  (Manurangsi 2024). Treat "td is NP-hard to compute" as unverified.
- No source found that defines a teaching model in which the teacher supplies
  *predicates over the concept class* (rather than labelled instances). The design's clue
  is a predicate on `U`, i.e. a **subset of the concept class**, which is exactly a
  membership query's answer set — so the right frame may be "exact learning with
  membership queries" (Angluin 1988) rather than teaching dimension. **Not verified in
  this pass.**

---

## 4. Distinguishing sequences in automata testing, and sequential diagnosis

### Takeaway

This is the **closest process-level match** to the design: a *state* is identified by a
*sequence* of tests, the sequence is built to be minimal, and the literature
distinguishes preset (fixed) from adaptive sequences — the design is the preset case.
The vocabulary to cite is **distinguishing sequence (DS)**, **unique input/output (UIO)
sequence**, **characterizing set (W-set)**, **checking sequence**, and, in diagnosis,
**optimal test sequencing** / **sequential diagnosis**.

### Cited Findings

- Survey of the whole area, including DS, UIO, W-, Wp-methods and the complexity of
  finding minimal sequences — [Lee & Yannakakis, *Principles and methods of testing
  finite state machines — a survey*, Proc. IEEE 84(8):1090–1123, 1996](https://ieeexplore.ieee.org/document/533956/);
  [PDF](https://www.ee.columbia.edu/~nick/EE6777/P12_2813_L3_Zou.pdf).
- Complexity results for the underlying problems (distinguishing, homing, checking
  sequences) — [Yannakakis, *Testing finite state machines*, STOC 1991](https://dl.acm.org/doi/pdf/10.1145/103418.103468).
- UIO: "a UIO sequence for a state is an input/output behavior that is not exhibited by
  any other state"; used to verify the final state of every transition —
  [Sabnani & Dahbura, *A protocol test generation procedure*, Computer Networks and ISDN
  Systems 15(4), 1988](https://www.sciencedirect.com/science/article/pii/0169755288900645).
- Minimality is hard: "checking the existence of a CS [characterizing set] with [a given
  size]" is NP-hard — [Türker, *Minimizing characterizing sets*, 2021](https://www.sciencedirect.com/science/article/pii/S0167642321000381);
  for adaptive distinguishing sequences, "controllable ADS existence is PSPACE-hard and
  ... deciding whether M has a controllable ADS with length ℓ is NP-hard" —
  [Hierons & Türker, *Incomplete Distinguishing Sequences for Finite State Machines*](https://www.semanticscholar.org/paper/Incomplete-Distinguishing-Sequences-for-Finite-Hierons-T%C3%BCrker/ad9b3372dcbbddca5bdb387aa14a7d6939f7ea28).
- Sequential diagnosis: "The problem of constructing optimal and near-optimal test
  sequences to diagnose permanent faults ... is [formulated] as an ordered, best-first
  search on an AND/OR graph" with an information-theoretic heuristic —
  [Pattipati & Alexandridis, *Application of heuristic search and information theory to
  sequential fault diagnosis*, IEEE Trans. SMC 20(4):872–887, 1990](https://ieeexplore.ieee.org/document/105086/).
- Review of the sequential-testing problem family (series/parallel systems, precedence
  constraints, imperfect tests) — [Ünlüyurt, *Sequential testing of complex systems: a
  review*, Discrete Applied Math. 142(1–3):189–205, 2004](https://research.sabanciuniv.edu/369);
  20-year follow-up: [Ünlüyurt, *Sequential testing problem: A follow-up review*,
  arXiv:2511.15742](https://arxiv.org/pdf/2511.15742v1).
- **Precedence-constrained test sequencing** — the direct analogue of "clue order must
  respect derivation dependency" — [*Test sequencing for sequential system diagnosis with
  precedence constraints and imperfect tests*, 2017](https://www.sciencedirect.com/science/article/pii/S016792361730177X).

### Inferences

- `DS`/`UIO` ≈ "a fixed sequence of tests that uniquely identifies the state". The
  design's chain is a UIO-like object where the "state" is the target entity and the
  "inputs" are graph facts. The difference: in FSM testing the sequence is applied to an
  unknown machine state and the *outputs* are observed; in the design the "state" is
  known to the constructor and the sequence is built to be answerable by a reader.
- Preset vs adaptive is the sharpest distinction to record: a **preset** distinguishing
  sequence is decided in advance and all inputs are applied (design's case); an
  **adaptive** one branches on outputs (the decision-tree case of §2). The design's
  construction-time dependency between clues is *not* adaptivity in this sense.
- Model-based diagnosis contributes the **hitting-set** structure: candidate diagnoses are
  minimal hitting sets of conflict sets (Reiter 1987), and probing chooses tests to split
  the candidate set. That is the same "candidate set + test splits it" loop as the
  design, with "diagnoses" in place of "possible answers". **Reiter 1987 was not verified
  in this pass** (well-known, but no source fetched).

### Gaps

- I found no work that (a) fixes the number of tests in advance as a *design parameter*
  and then searches for a preset sequence of that length, nor (b) allows several
  survivors to be acceptable because they share the queried value. Both look like genuine
  gaps rather than my search failure, but see §8 for the caveat.

---

## 5. Set cover / separating families / identifying codes / metric dimension / group testing

### Takeaway

All of these are "choose a small family of tests that separates elements", differing only
in what a test is allowed to be. The design's clue family is an **unrestricted** test
family (any graph-computable subset), which makes it **separating-system / test-cover**
territory, *not* identifying-code or metric-dimension territory — those restrict tests to
neighbourhoods or distance vectors and require **all pairs** to be separated, which the
design does not.

### Cited Findings

- **Separating systems.** A family `{A_i}` separates `S` if for every `x ≠ y` some `A_i`
  contains exactly one of them; introduced by Rényi (1961) and Katona (1966), with
  Katona's problem asking for the minimum number `f(n)` of subsets —
  [MathWorld, *Katona's Problem*](https://mathworld.wolfram.com/KatonasProblem.html);
  [Katona, *On separating systems of a finite set*, JCT 1:174–194, 1966, as cited
  here](https://users.renyi.hu/~patkos/pac71.pdf);
  attribution "Separating systems were first studied by Rényi [11]" —
  [*Separating Path Systems of Size at most 7.75n*, arXiv:2610.07488](https://arxiv.org/pdf/2610.07488v1).
  The unrestricted optimum is `⌈log2 n⌉` (binary codes), which is the twenty-questions
  bound made constructive.
- **Completely separating systems** (both directions separated) and restricted-size
  variants — [*Minimal Completely Separating Systems of k-Sets*, JCTA 2001](https://www.sciencedirect.com/science/article/pii/S0097316500930711);
  [*Inclusionwise minimal completely separating systems*](https://www.renyi.hu/~patkos/pac71.pdf).
- **Identifying codes.** `C ⊆ V` such that the sets `I(v) = N[v] ∩ C` are non-empty and
  pairwise distinct; introduced for fault diagnosis in multiprocessor networks —
  [Karpovsky, Chakrabarty, Levitin, *On a new class of codes for identifying vertices in
  graphs*, IEEE Trans. Inf. Theory 44(2), 1998](https://ieeexplore.ieee.org/document/661507).
  Minimising the code size is NP-hard —
  [Charon, Hudry, Lobstein, *Minimizing the size of an identifying or locating-dominating
  code in a graph is NP-hard*, TCS 2003](https://www.sciencedirect.com/science/article/pii/S0304397502005364).
- **Metric dimension / resolving sets.** A set `R` is resolving if distance vectors to `R`
  are distinct for all vertices; introduced by Slater (1975) and Harary & Melter (1976) —
  [Wikipedia, *Metric dimension (graph theory)*](https://en.wikipedia.org/wiki/Metric_dimension_(graph_theory));
  NP-hard: [Khuller, Raghavachari, Rosenfeld, *Landmarks in graphs*, Discrete Applied
  Math. 70, 1996](https://www.sciencedirect.com/science/article/pii/0166218X95001062).
- **Group testing / superimposed codes.** Non-adaptive identification of defectives;
  `d`-separable and `d`-disjunct matrices were introduced as superimposed codes —
  [Kautz & Singleton, *Nonrandom binary superimposed codes*, IEEE Trans. Inf. Theory
  10(4):363–377, 1964, as cited in this survey](https://sciencedirect.com/science/article/pii/S0166218X20305102).
  For `d = 1` ("identify exactly one defective, non-adaptively") the requirement is that
  the columns be distinct — the matrix analogue of a separating system.

### Inferences

- **Relation to resolving sets:** structural cousin, not the same problem. Both are
  "small family of tests separating elements"; metric dimension's tests are *distance
  vectors* (multi-valued, and defined by the graph's metric), identifying codes' tests are
  *closed-neighbourhood membership*, and both demand separation of **every pair**. The
  design's tests are arbitrary predicates and only one element must be separated from the
  rest. So the correct citations are separating systems and test cover, and the correct
  disclaimer is that metric dimension / identifying codes are *not* the right frame.
- Because the design only needs to separate one element, its problem is **set cover**
  (§1), which is strictly easier to state than test cover and has the tight `ln n` bound.
  The all-pairs version (if the design ever needed the chain to work for every target at
  once) would be test cover / separating system.
- The design's `U` is a *set of entities inside one graph*, and clue tests are computed
  from graph structure — this is the "separating family on a graph" setting of the
  separating-path-systems line ([arXiv:2610.07488](https://arxiv.org/pdf/2610.07488v1)),
  which is a much closer fit than identifying codes.

### Gaps

- I did not find "separating system where the family is restricted to predicates
  definable in a fixed logical/query language over a structure" (i.e. the design's real
  constraint). Nearest: "separating families with restrictions on set sizes" (Katona,
  Wegener), which restricts cardinality, not definability.
- No source found on the *three-valued* separating system (a test may be undefined on
  some elements).

---

## 6. Ordering constraints: broad-to-narrow, dependency order, information gain

### Takeaway

Ordering by **information gain** is textbook (ID3) and ordering by **test cost** is a
whole subfield (cost-sensitive trees, active feature acquisition). Ordering by
**derivation dependency** exists only as *precedence-constrained test sequencing*, and
"broad-to-narrow" exists as the **general-to-specific** search order in version spaces and
in separate-and-conquer rule learning. I found **no** work that orders clues by a
combination of dependency (topological) and set-size-descending, and no work that uses a
*derivation-depth* ladder as an ordering key.

### Cited Findings

- Information-gain splitting rule — [Quinlan 1986](https://hunch.net/~coms-4771/quinlan.pdf).
- General-to-specific ordering as the search direction over a hypothesis lattice, with the
  version space represented by its `S` and `G` boundaries —
  [Mitchell, *Generalization as Search*, Artificial Intelligence 18(2):203–226,
  1982](https://www.sciencedirect.com/science/article/pii/0004370282900406);
  [PDF](https://www.cs.cmu.edu/~tom/pubs/generalizationassearch1982.pdf);
  earlier: [Mitchell, *Version Spaces: A Candidate Elimination Approach to Rule
  Learning*, IJCAI 1977](https://ijcai.org/proceedings/1977/0068.pdf).
- Ordered rule lists (first matching rule wins) — [Rivest, *Learning Decision Lists*,
  Machine Learning 2(3):229–246, 1987](https://people.csail.mit.edu/rivest/pubs/Riv87b.pdf).
- Separate-and-conquer / sequential covering: "searches for a rule that explains a part of
  its training instances, separates these examples, and recursively conquers the remaining
  examples" — [Fürnkranz, *Separate-and-Conquer Rule Learning*, Artificial Intelligence
  Review 13(1):3–54, 1999](http://yaroslavvb.com/papers/furnkranz-separate.pdf).
- Cost-aware splitting: split criterion becomes `I(y; x_a | x_S) / c_a` (Norton 1989), and
  the family of test-cost-sensitive tree learners — [Lomax & Vadera, *A survey of
  cost-sensitive decision tree induction algorithms*, ACM Computing Surveys,
  2013](https://dl.acm.org/doi/abs/10.1145/2431211.2431215);
  [Ling, Sheng, Yang, *Test strategies for cost-sensitive decision trees*, IEEE TKDE
  18(8), 2006](https://www.csd.uwo.ca/~xling/papers/TKDE06.pdf);
  [*A Survey on Active Feature Acquisition Strategies*, arXiv:2502.11067](https://arxiv.org/html/2502.11067v2).
- Precedence constraints on test order — [2017 test-sequencing paper](https://www.sciencedirect.com/science/article/pii/S016792361730177X);
  review in [Ünlüyurt 2004](https://research.sabanciuniv.edu/369).

### Inferences

- Three distinct ordering principles exist in the literature and are never combined:
  (i) **informativeness** (information gain / entropy / expected split), (ii) **cost**
  (test cost, feature acquisition cost), (iii) **feasibility/precedence** (a test may
  require another test's outcome first). The design's D5 (topological order with a
  set-size-descending tiebreak) is a combination of (iii) and a proxy for (i).
- The design's "broad-to-narrow" is not information gain: it sorts by the *size of the
  narrowed set descending*, which for a chain built backwards from the target is a
  *presentation* heuristic, not a decision-theoretic one. No source found that uses this
  particular key; the closest is "most general rule first" in decision lists and
  "general-to-specific" in version-space search.
- **Derivation depth (S0–S5)** has no ordering-literature counterpart. The nearest formal
  notions are (a) test *cost* (a scalar price, not a depth), and (b) *hop count / reasoning
  depth* in multi-hop QA benchmarks, which is a dataset-stratification axis, not a
  generation mechanism. See §8.

### Gaps

- Inconclusive: whether "order clues so that each step's operand is bound by an earlier
  step" is studied as **topological sorting of a dataflow graph** in the benchmark
  literature (it certainly is in query planning and in spreadsheet/formula evaluation).
  I did not search the query-planning or program-synthesis literature.
- Not found: any work on *ordering as a difficulty knob* for a fixed clue set (i.e. same
  clues, different order ⇒ different difficulty). The design's D5 implies order affects
  difficulty; I found no study of that.

---

## 7. Complexity and hardness for the multi-step / exactly-k version

### Takeaway

Every component is NP-hard, and the composite inherits hardness from set cover. The
multi-step version with a **fixed target length** is *not* a standard named problem; the
standard named problems are "minimum cover" (optimisation) and "is there a cover of size
≤ k" (decision). The design's "exactly k, each step strictly shrinking" is an
**irredundant cover of size exactly k**, whose feasibility question is monotone-ish but
not identical to `k`-set-cover, and I found no paper that names it.

### Cited Findings

- Optimal decision tree: NP-complete ([Hyafil & Rivest 1976](https://www.sciencedirect.com/science/article/pii/0020019076900958)).
- Entity-identification trees: NP-hard to approximate within `Ω(log N)` even for binary
  tables ([Chakaravarthy et al. 2011](https://dl.acm.org/doi/10.1145/1921659.1921661)).
- Minimum test cover: NP-hard, greedy `O(log m)`
  ([De Bontridder et al. 2003](https://link.springer.com/article/10.1007/s10107-003-0414-6));
  no PTAS unless P=NP ([Halldórsson et al. 2001](https://link.springer.com/doi/10.1007/3-540-44676-1_13)).
- Test cover with bounded test size, parameterised: para-NP-complete
  ([arXiv:1209.6528](https://ar5iv.labs.arxiv.org/html/1209.6528)).
- Minimum set cover: NP-hard, `H_n` greedy, `(1-ε)ln n` hardness
  ([set cover summary](https://en.wikipedia.org/wiki/Set_cover_problem)).
- Minimal (relative) reducts and minimal dependencies: "we show that the problems of
  generating minimal (relative) reducts and of generating minimal dependencies are
  NP-hard" — [Skowron & Rauszer, *The Discernibility Matrices and Functions in Information
  Systems*, 1992](https://link.springer.com/article/10.1007/978-94-015-7975-9_21).
- Minimal characterizing set existence is NP-hard
  ([Türker 2021](https://www.sciencedirect.com/science/article/pii/S0167642321000381));
  length-`ℓ` controllable ADS is NP-hard, existence is PSPACE-hard
  ([Hierons & Türker](https://www.semanticscholar.org/paper/Incomplete-Distinguishing-Sequences-for-Finite-Hierons-T%C3%BCrker/ad9b3372dcbbddca5bdb387aa14a7d6939f7ea28)).

### Inferences

- Because strict shrinkage ⇔ irredundant cover (§1), "find a chain of length exactly `k`"
  = "find an inclusion-minimal cover with exactly `k` sets". Decision version: does the
  instance admit an irredundant cover of size exactly `k`? This is a *different* question
  from `k`-set-cover: `k`-set-cover asks for size ≤ k (monotone, upward-closed), while
  irredundance forbids padding. Standard set-cover reductions therefore do **not** settle
  it directly.
- The "less-greedy cover gives a longer chain" device is the constructive counterpart of
  "there exist irredundant covers of many different sizes"; the relevant combinatorial
  quantity is the *range* of sizes of minimal covers (upper vs. lower irredundance). I
  could not verify a canonical citation for that (see §8).
- Hardness transfers trivially for the *optimisation* (minimum chain) direction; the
  *fixed-k feasibility* direction is the one with no clean citation.

### Gaps

- No named problem found for "irredundant cover of size exactly k" or "fixed-length
  minimal distinguishing chain". The hypergraph-irredundance literature (upper/lower
  irredundance number, `i(G)`, `IR(G)`) is the likely home — **not verified in this
  pass**.
- Not found: complexity of the version where the chain must also be *answer-unique with
  tolerance* (i.e. the survivors are an equivalence class under an answer function). This
  is a constrained variant of ECD (Golovin & Krause), whose complexity I did not check.

---

## 8. Negative and inconclusive findings (for defensible novelty claims)

Recorded as: **not found** (searches returned nothing on point), **inconclusive**
(searched, results were adjacent or too thin to conclude), or **absent from the sources
I read** (the concept may exist under a name I did not hit).

1. **No name for the composite object.** I found no paper that treats "an ordered chain of
   predicates, each strictly narrowing a candidate set, ending in an answer step" as a
   first-class object. The literature always collapses it to either (a) an unordered test
   cover, (b) an adaptive decision tree, (c) a conjunctive discriminant rule, or (d) a
   preset distinguishing sequence. **Inconclusive-to-not-found.** The nearest single
   concept is Michalski's *minimal discriminant description* / Grzymala-Busse's *minimal
   complex*, which is the unordered conjunction with exactly the design's semantics.

2. **No "derivation depth" ladder.** I found no S0–S5-style stratification of predicates
   by the number of inference steps needed to evaluate them, and no work that uses such a
   ladder as a *generation lever* (re-expressing the same fact at a higher stratum by
   changing the operand binding). Nearest analogues, both weak: test *cost* in
   cost-sensitive diagnosis (a scalar price, not a depth), and *hop count* in multi-hop QA
   datasets (a stratification axis, not a generation mechanism). **Not found.**

3. **No "same fact, different binding ⇒ different stratum" construction.** The
   `BindingRef` trick in the design (S2 "adjacent to the face created by cutBlind" → S3
   "adjacent to the face selected in step 1" → S4 "…whose area is largest among …") has no
   counterpart I could find. It is the most distinctive element of the design relative to
   the literature surveyed. **Not found.**

4. **No "penultimate set as distractor pool".** The rule "multiple-choice distractors =
   the set surviving just before the final clue" is not a construction rule I found in
   test-cover, teaching-dimension, or decision-tree work. Nearest concepts: *near misses*
   (Winston 1970) and *contrast sets* (Bay & Pazzani) — both are about examples that
   differ minimally from a positive, but neither derives the distractor pool from the
   cover's residual. **Not found** (and partly outside my scope: MCQ distractor
   generation is a separate literature).

5. **No "answer-unique with tolerance" in the cover literature.** Identification up to an
   equivalence class is studied as **equivalence class determination** in adaptive
   submodular maximisation — [Golovin & Krause, *Adaptive Submodularity*, COLT 2010](https://www.learningtheory.org/colt2010/papers/111golovin.pdf),
   [JAIR 42:427–486, 2011](https://www.semanticscholar.org/paper/Adaptive-Submodularity%3A-A-New-Approach-to-Active-Golovin-Krause/87887d5f5c61a610cbe2312c2a6f99439d96da82),
   and with noise in [Golovin, Krause, Ray, NIPS 2010](https://cs.cmu.edu/~dgolovin/papers/nips10.pdf).
   But the equivalence relation there is "hypotheses the tests cannot distinguish", not
   "hypotheses that yield the same numeric answer within tolerance". The design's relation
   is **answer-induced**, which I did not find. **Not found.**

6. **No three-valued separating systems.** The `{true, false, unknown}` clue with the
   rule "a clue is applicable only when the predicate is total on the current set" has no
   counterpart in separating systems, test cover, or teaching dimension. Nearest:
   missing-attribute handling in decision trees, and "tests with applicability conditions"
   in diagnosis. **Not found / inconclusive.**

7. **No "fixed target chain length as a generation parameter".** Searching for a cover of
   a *given* length (rather than the minimum) with the irredundance constraint is not a
   named problem in anything I read. **Inconclusive.**

8. **Teaching-dimension hardness.** Could not confirm a primary citation for general-case
   NP-hardness of computing `td(C)`; only the recursive variant is confirmed
   ([Manurangsi 2024](https://www.sciencedirect.com/science/article/abs/pii/S0020019023000728)).
   **Inconclusive.**

9. **Reiter's diagnosis / hitting sets.** The "candidate set = minimal hitting sets of
   conflicts; probe to split" loop is the diagnostic analogue of the whole pipeline, but I
   did not fetch Reiter 1987 (*A theory of diagnosis from first principles*, AI 32) in
   this pass, so it is listed as a known-but-unverified pointer. **Inconclusive.**

10. **Query-plan / program-pipeline framing.** The chain's S3/S4 binding structure makes it
    a dataflow pipeline rather than a tree. I did not search query planning, program
    synthesis, or attribute-grammar literature for "benchmark tasks as pipelines of
    selections". **Not searched** — flagged as an unexplored adjacent area, not as an
    absence.

### Candidate claims that the literature does *not* pre-empt (for the author to verify before asserting)

- "Clue chain" as an object that is simultaneously (i) a set cover, (ii) a conjunctive
  discriminant description, and (iii) a preset distinguishing sequence — with the
  equivalence "strict shrinkage ⇔ irredundant cover" made explicit.
- A **derivation-depth stratification used as a generation lever** (same fact re-expressed
  at higher depth via binding change), and the resulting `(step_count, max_clue_stratum)`
  reporting grid.
- **Answer-uniqueness with tolerance** as the stopping criterion, where the surviving set
  is a witness set whose members agree on the answer value.
- **Penultimate surviving set as the distractor pool.**

Everything else in the design maps onto a named, cited problem: set cover (single target),
test cover / minimum test collection (all pairs), minimal discriminant description /
minimal complex (conjunctive rule), teaching dimension (minimum witness set), optimal
binary identification / entity identification (tree length), DS/UIO/checking sequence
(preset test sequence), sequential test sequencing with precedence constraints (ordered
tests with dependencies), separating systems / identifying codes / metric dimension
(families that separate), group testing with `d`-separable matrices (non-adaptive
identification).
