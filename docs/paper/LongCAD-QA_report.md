<!--
Provenance: pandoc dump of LongCAD-QA_report.docx (2026-12-09), for review only.
The .docx is the source of truth; this file is a working copy.
What pandoc did not carry over:
  - inline/highlight markup (<span class="mark">) was stripped as presentation-only;
  - the three embedded images (media/image1.png title logo, image2.png = Figure 1,
    image3.png = Figure 2) are placeholders, marked EMBEDDED IMAGE below;
  - the three Word comments are listed at the end of this file.
Re-dump with:
  pandoc -f docx -t gfm --wrap=auto --columns=120 --markdown-headings=atx \
    "docs/paper/LongCAD-QA_report.docx" -o docs/paper/LongCAD-QA_report.md
-->

LongCAD-QA: A Dataset Verifying Long-Horizon Geometry Reasoning over Complex CAD Programs

Project Report

MSc Research Project/ (Research) Practicum/ Internship

Master of Science in Artificial Intelligence

Maksym Riabov

Student ID: 25194372

School of Computing

National College of Ireland

Supervisor: Syed Abidi

Date: 27 November 2026

LongCAD-QA: A Dataset Verifying Long-Horizon Geometry Reasoning over Complex CAD Programs

Maksym Riabov

25194372

**Abstract**

> LLMs have become notably strong in CAD reconstruction, with open, training-ready datasets focusing on reconstruction,
> engineering standard following and editing. However, beyond simple QA or reconstruction, little to no work focuses on
> long-horizon, multi-step tasks requiring logical and mathematical reasoning with a clear, unambiguous reward. We
> present a dataset synthesis method and a dataset that allows evaluating capabilities of LLMs in long-horizon,
> multi-step geometric reasoning, generated and validated through a CAD kernel as well as human experts. We show that
> frontier models are only 65–86% successful without tool assistance, as errors accumulate as the models solve the
> tasks, showing headroom in geometric reasoning. We release the dataset at
> <https://huggingface.co/datasets/MRiabov/LongCAD-QA> and the code at <https://github.com/MRiabov/LongCAD-QA>.

# Introduction 

Benchmarks of CAD agents have observed that models make and accumulate mathematical and geometrical errors (Zhang et
al., 2026), which slows down engineering work and limits the practical value of CAD modelling agents. This motivates an
investigation into the long-horizon geometrical reasoning capabilities of LLMs.

High-performing agents can already do reconstruction and CAD editing well, scoring 50 pp to 90 pp on
recent benchmarks. However, the unit capability of CAD geometrical reasoning over a long horizon – in tasks requiring
30k to 50k tokens to complete, such as comprehending the geometry and measurements of hundreds of vertices, edges and
faces given only CAD text – remains unevaluated.

Empirically, we find that while short-horizon tasks are successful, when models are required to reason about geometry
over a longer horizon and involving diverse geometry, they accumulate errors. To verifiably demonstrate the
shortcomings, we create a scalable dataset synthesis method and a dataset of long-horizon and complex geometrical
questions. Each question can be solved in 5–25 minutes by a human CAD expert.

Primary research question:

- How to create a large but reliable dataset of arbitrarily complex 3D CAD geometry questions at low cost, requiring
  minimal human involvement, and at scale?

Secondary research questions:

- What are the failure modes of LLMs on tasks involving many geometric steps?

- What is the cost of running LLM models over geometric reasoning, and are they concise,
  efficient?

Research Objectives:

- To create a system, validated by a domain expert, that allows sampling genuinely challenging tasks on CAD reasoning
  from CAD models.

- Show limitations of the current models on geometry reasoning.

Research Contributions:

- A large but verified dataset allowing training of models on question-answering pairs of deep and progressively complex
  CAD questions with complex and diverse CAD models,

- Minimum sufficient solutions to the questions allowing easy and dense optimization of LLM trajectories on it,

- Evaluating state-of-the-art models and showing where they are still lacking in geometry reasoning, including
  efficiency.

Study Limitations:

- We evaluate three LLMs only on approximately 750 trajectories each, spanning multiple levels and multiple clue types.
  Our results are statistically limited by budget.

- We do not train a model on the dataset, nor measure transfer of improvement to other benchmarks.

- The dataset covers only one CAD engine. There are now numerous B-rep kernels including open-source ones[^1], but we
  deem it sufficient as CadQuery is the widely adopted open-source CAD modelling application, being used in most major
  papers (Ataei et al., 2026).

The rest of the work is arranged as follows: Section 2 reviews Related work, Section 3 outlineswhat is expected from the
dataset as well as prinicples used during evaluation, Section 4 goes over the specification of the dataset generation
and the evaluation procedure. Section 5 describes the implementation details, Section 6 describes the implementation and
Section 7 concludes and presents open future work.

# Related Work

LLMs in CAD have seen a surge in research and industry results in Q2 and Q3, producing twice as much literature as in Q3
a year ago in the same field. In Q3, 198 papers were produced, with 45% focusing on generation, 20% on agent tool-use,
~20% focusing on application and ~9% on evaluation or foundational datasets.

## CAD generation and reconstruction

Recent work has demonstrated major progress in CAD generation and reconstruction, partially driven by large
synthetically generated datasets - both Zero-To-CAD and CADEvolve were released as million-scale datasets, where
CADEvolve released a dataset of deliberately as complex shapes as possible which, in CADEvolve, was used to train a CAD
reconstruction LLM. A plurality of papers have focused on improving Text- and Image-to-CadQuery, saturating
reconstruction benchmarks (Kabisov et al., 2026; Zhai et al., 2026) – BenchCAD 1.0 now reports OpenAI and Sonnet models
eclipsing 0.96, while editing remains unsaturated; perhaps due to editing being more complex to scale
data-wise.

While reconstruction datasets such as CADEvolve and Zero-To-CAD were created to train reconstruction
capabilities, they do not allow to train models in exact mathematical and comprehension depth leading to success or
failure on CAD workflows – e.g. if a model misplaces a box by 20% relative to the reference, the common chamfer-distance
and boolean-overlap metrics still award 80% of the reward, even though the resulting CAD model may or may not serve the
use-case. This also makes reconstruction rewards noisy – a partial solution is credited proportionally.

As such, in contrast to reconstruction datasets, which provide a noisy reward during training, our
dataset allows training comprehension with a concrete, verifiable reward.

## Geometry comprehension benchmarks

Closest spiritually to our dataset are procedurally generated 2D and 3D geometry reasoning benchmarks such as SiT-Bench
(Guo et al., 2026) and Real-3DQA (Ma et al., 2026), which explicitly evaluate models’ 3D comprehension abilities from
text inputs, without access to visuals. They are similar in that they evaluate models on procedurally generated
geometry, but they do not evaluate or focus on CAD-specific geometry such as selectors, vertices, and boolean operations
— only on text descriptions of problems.

## CAD comprehension benchmarks

BenchCAD 1.0 (Zhang et al., 2026) has evaluated CAD generation across 4 benchmarks – Vision2Code, Code Edit, Vision QA,
Code QA; so Code QA was already studied, however the dataset focuses on benchmarking simple question answering such as
compliance to a standard (e.g. whether a thread size is compliant), whereas our dataset focuses on verification of
longer horizon and mathematical geometrical reasoning, requiring answering 1–10 chained and complex questions, narrowing
down from a median of 50 candidate entities (mean 120, 90th percentile 301) to a single entity, at scale and varying
depth.

BenchCAD 2.0/2.1 are reconstruction only (assemblies, PCB wiring) and add no comprehension task.[^2]

QueryCAD (Kienle et al., 2024) is an earlier similar work evaluating capabilities of LLMs on answering factual questions
based on CAD models, but without CadQuery and without geometrical depth. A model was asked to answer, for example
“\*What different diameters do the holes have\*?” while we ask “\*How many holes does a face whose centroid lies between
X \[0.379–3\] and Y \[9.31–10\]; the face is also adjacent to a unique face which faces +x and whose \[...\]?”, scaling
deeply on up to 9 such clues that the model must solve through correctly. Our evaluations show that the latter is
significantly more complex to complete. Our work is therefore similar, but we produce more complex, requiring longer
reasoning tasks. Furthermore, QueryCAD only presents a dataset with 110 questions, whereas our dataset construction
procedure can synthesize an arbitrary number of questions; we release a dataset with 10000
questions.

MechReason (Wang, T. et al., 2026) is a benchmark evaluating multi-view and multi-hop reasoning of LLMs on mechanical
engineering publications and papers; however it synthesizes QA pairs from papers and does not evaluate models on CAD
programs, nor is it verifiable via a kernel.

The gap we identify is multi-step, complex reasoning, asking a question such as what is the length of
a particular edge, in a model with 50–300 edges, where the edge is described loosely, in a way demanding interpreting
how the CAD model is built.

## QA datasets and verifiable reasoning

Verifiable reasoning and evaluation by tool calling have become the de facto standard for factual question-answering
training, with the advantage of:

- Allowing stable training – no noisy LLM-as-a-judge is necessary, with verifiable reasoning being ubiquitous in
  physics, 3D and geometry datasets,

- Allowing conciseness training – numerous studies, such as SuCo (Wang, J. et al., 2026), focus on removing redundant
  reasoning and thus cost and latency by following the minimum required reasoning to achieve the objective.

It is also notable that many fields such as code, medical, legal benchmarks started from simple QA
answering, only later progressing to develop general agent capabilities. As such, we believe it is necessary to increase
the “raw” capability of models on handling geometry, in particular from CAD code.

## Research gap and justification

While a plurality of papers look for ways to benchmark capabilities in reconstruction and editing, our dataset, its
construction method and evaluation address:

- Demanding reasoning over geometry over higher number of steps – our dataset probes farther than
  others on logical and mathematical steps that are necessary to solve a given CAD problem correctly; and a method that
  allows to synthesize such questions at scale,

- What are the shortcomings of today’s open-source LLMs that are found during reasoning.

# Research Methodology

As in any knowledge domain, CAD operations are diverse – as shown by CADEvolve (Elistratov et al., 2026), which reports
that in early 2026, because the large datasets used for training lacked diversity, models were only proficient in a few
operations, even when more appropriate ones were available. As such, the dataset needs to take care to supply diverse
evaluation material, and the evaluation can not focus on an aggregate pass rates, rather focusing on particular edge
cases models can or can not execute successfully.

## Research design, variables and hypotheses

We construct the dataset across multiple axes:

- Clues and question types – which geometry in particular do models fail on? E.g. a model can be successful on modelling
  with boxes, but unable to compute fillets appropriately. Can models reliably estimate volume changes? A wide variety
  of questions evaluating different capabilities are available.

- Depth – when task geometrical complexity is composed, what is the reasoning depth a model can solve reliably?

- Harnesses – given different tools available to the agent (no tools, NumPy, CadQuery), how does being able to verify,
  and with which tools, increase success rate and decrease costs?

- Models – we evaluate three large language models to ensure fairness of the evaluation.

Our hypotheses:

- H1: Models are successful at mathematics and general 3d arithmetics (as proven by other
  evaluations), but fail disproportionally at either of: composing the geometry in-reasoning and narrowing down with the
  predicates provided.

- H2: The success rate rises monotonically as model gets more privileged tool calling: access to no
  tools being lowest, access to python \`math\` and \`NumPy\` higher, access to CadQuery being highest .

- H2b: Models actively use \`NumPy\` or \`math\`, given a chance.

- H2c: Models actively use \`cadquery\`, given a chance.

- H3: CadQuery is the most efficient harness, in both cost per prediction and completion
  tokens.

As other datasets already cover simple question-answering pairs (such as looking up the radius of a hole), we
deliberately abstain from questions that do not require deep geometrical reasoning, and at least 95% of our dataset
contains geometry-focused questions, to increase the contribution of the dataset to geometric depth.

## Format of tasks

The dataset focuses on closed question-answering, with everything necessary for an expert to answer a question
correctly, with an example in Figure 1. We find that a human expert is able to resolve the task in about 5–25 minutes,
depending on the complexity of the question. Notably, in Figure 1, the visual of the program is shown, while the LLM
only has access to the code.

<!-- EMBEDDED IMAGE: media/image2.png (anchored figure, rendered above the Figure 1 caption) -->

**Figure 1. A task generated from a simple box-with-a-hole program. The question and two clues to resolve it are on the
left, the final solid on the right (program code is omitted). The target circular edge (orange) is referred to by both
clues: it is an edge of the top face (blue, clue 1) and an edge of the cylindrical face (green, clue 2). The answer of
12.57 mm is computed by executing a program.**

We arrange the prompt as follows (an example is given in Figure 1; further samples are given in
Appendix A):

1.  The first paragraph is a “conventions block” – a paragraph stating all non-obvious rules and
    assumptions, simplifications that the dataset makes for this task. For example, as tasks mention “front, right, up”,
    we state in the task that “+x is right, +y is back and +z is up.”

2.  The Python, CadQuery program text,

3.  A question,

4.  Clues necessary to answer,

5.  (optionally, when multiple choice is present) Multiple choice answer.

## Evaluation protocol

We find that models are already strong at these tasks and as such, attempt to give the most complex tasks we can give to
the models. Hence, we assemble a dataset to represent as many complex tasks as we can while fitting the budget: for each
answer meaning, we sample the 10 most complex tasks available (complexity measured by the required number of reasoning
steps). This gives a good balance while being sufficiently representative.

Afterwards, we run 3 trials of “no tools” harness, 2 trials of “CadQuery” harness and 2 trials of
“NumPy” harness; repeated over 3 models.

We report:

- Cost in tokens and number of tool calls spent per evaluation,

- Correctness.

We report the metrics on the combination of:

- Tasks (clues),

- Depth (number of narrowing steps required to derive an answer),

- Models,

- Harnesses.

## Harnesses

We use three harnesses to evaluate different CAD reasoning skills and the internal reasoning of models:

- No tools – the model must only answer the question given a question and reason about it in plaintext (the importance
  of this is that stronger models can estimate correct solutions *without* doing a tool call which is cheaper),

- NumPy-only harness – the model has access to NumPy and Python, being able to estimate CAD using Python (the importance
  of this harness is twofold: being able to estimate complex CAD without a CAD kernel, such as in cases of on-paper
  feasibility analysis, as well as not being limited to CadQuery alone, i.e. being able to estimate in other 3D suites
  without API access).

- CadQuery-enabled harness – CadQuery is the most widely used CAD library, and is popular in the largest recent CAD
  datasets – Zero-To-CAD, CADEvolve and others (the importance of this is the general case when CadQuery is available).

## Reproducibility

The dataset is (almost) strictly reproducible – the dataset generator is a pipeline that relies fully on hashed inputs
and outputs, using UUIDv5 for stable, reproducible hashing. The only deliberate omission from full reproducibility is
the time limit on CadQuery execution – when a CadQuery execution exceeds the limit (30 s), we drop the program, so 7–15%
of the programs differ between runs. Once CadQuery output has been executed and cached, the pipeline is
reproducible.

## Terminology used in the paper

To disambiguate certain terms specific to our dataset format, we define the following terms:

- Tasks:

  - Target: the entity being searched for in the task.

  - Clue: a predicate narrowing down entities.

  - Clue operation: the underlying logical operation (predicate).

  - Reference: a reference to another entity, for example, “higher than the face facing +x” means
    that the “face facing +x” is being referenced.

  - Multi-step reference – reference, with multiple clues narrowing down a referenced entity.

  - (reasoning) Step count: quantity of logical reasoning steps necessary to take for a model as
    defined by our system.

- Answers:

  - Answer format: format, datatype of the answer – integer, floating point number, position

  - Answer meaning: meaning of the answer – length, area, rank, count. For example, an answer format
    of a floating point can be both for edge length and area.

  - Target category: the geometric type of entity being searched for, e.g. face, vertex

- Internal representations:

  - CAD graph: the internal representation holding entities and relations for a CAD program.

  - Task definition: an internal representation for defining a task. Defines the clue operations and
    their results, as well as final answer before being rendered into text.

  - (CAD graph) entity: a CAD entity such as a vertex, face, edge.

  - (CAD graph) relation: a relation between two CAD graph entities, usually measuring something. For
    example, distance between two entities’ centroids.

  - (CAD graph) measurement: a measurement/parameter on either entity or relation, for example a
    volume of a solid or an area of a face.

To resolve any terminology ambiguity, we refer the reader to the \`glossary.md\` document in the
paper repository.

# Design Specification

This section describes the design of the dataset and evaluation procedure per-trial.

## Task model

A task is a single question-answering pair, defined by the input geometry and the clues supplied to the model. Given a
3D model as a whole which may have 20,000 entities and relations, the model, given a set of clues needs to narrow down
to an entity or operation, for example finding the correct face among hundreds of entities. For example, in a simple
box-with-a-hole program (Figure 1), we derive all entities and relations between them, and select clues as follows:

- Picked target (the expected final result) entity: circular edge where the hole meets the top face,

- Picked property of the edge: length.

- Clue 1: the target edge is an edge of the face touching the top of the axis-aligned bounding box.

- Clue 2: the target edge is an edge of the cylindrical face.

The model thus needs to find all 15 edges of the final solid state, keep the five that are on the top face, and filter
them into one that would be cylindrical. By design and verifiably, each clue in the dataset is necessary, so the LLM can
never reach the answer while omitting any of the clues.

## Diversity amongst tasks

In total, we support the following types:

- Target categories: operation, feature, solid state, face, edge, vertex, CadQuery profile, CadQuery workplane, region,
  scalar value.[^3]

- Clue operations: angle, centroid, area, length, volume, categorical (categorical value of an entity e.g., face being
  cylindrical or flat), has edge, adjacent to, provenance.

- Answer formats: multiple choice, number, integer, boolean, 3D coordinate, bounding box, structured object.

- Answer meanings: position, rank, identity (task: identify a particular face), volume, length, area,
  angle, count, bounding box size.

We will describe the balancing rules in the next section.

## Validity rules and quality gates

In order to validate the quality of our dataset, we enforce dataset-wide validation; this is outside individual task
validity, which is described in Section 4.4, Task validity rules.

Quality and diversity:

1.  Tasks must be diverse amongst:

    1.  Clues that lead to the final answer – no clue operation may be represented by more than 25%
        or less than 2% of the dataset. Our dataset's median clue operation share is 12%, which across the 9 clue
        operations is fairly balanced.

    2.  Answer types, categories and meanings – the way to answer a task showing that nevertheless
        the model understood the geometry is also similarly diversified (2–25% range across every diversity axis)

    3.  CAD models they were generated from – no CAD model may be represented more than 1% to
        maintain CAD model diversity.

2.  At least 95% of our dataset has geometrical questions, as noted in Section 3.1.

3.  Human review: while tasks are sampled deterministically, we review a sample of questions that is as diverse as
    possible. The procedure is defined in Section 4.12.

## Task validity and quality rules

We ensure the following validity rules when constructing a task:

- **Correct answer** — produced by executing the CadQuery program or by an exact derivation (can be
  validated by a kernel validation)

- **Exactly one answer** — the target (resulting entity) resolves to one entity, or to similar
  entities that result in one answer. The latter can be explained as: in a random parallelepiped (box), two faces would
  have the same area, or 4 edges the same length; all 4 can be considered as the final result.

- **Every clue is true** — every clue narrows to the correct set of entities.

- **Every clue is necessary** — removing any clue must leave at least two distinct answers or change
  the answer.

- **Having minimum distance between answers** — every comparison clears a minimum margin of at least
  1% relative, so answers are sufficiently dissimilar and cannot be ambiguous because of a kernel difference or a
  rounding error.

- **Reasoning about CAD geometry is required** — at least one reasoning step needs to comprehend
  geometry/topology, not just the program text (R-4; ≥95% of the dataset).

- **No answer leakage** — the prompt never contains an answer.

- **No trivial shortcut** — answering must span enough operations or a topology change; too simple
  answers are rejected (e.g. calculate a volume of a box which nothing intersects – calculated simply as W\*H\*D – too
  easy).

- **Statistically significant multiple choice** — the multiple choice has at least 5 candidates to be
  more statistically significant.

- **Answer evidence present** — every answer records the graph entity/measurement and the exact rule
  that produced it.

## Task construction pipeline

Constructing valid question-answering tasks with correct and unambiguous answers proved the most challenging part of the
project, because of the breadth of tasks required for a comprehensive evaluation as well as the cost of human validation
of tasks. We describe the design specification of the pipeline in the following sections.

The implementation is a directed acyclic graph (DAG) with the following structure:

1.  Ingest and preprocess the input CadQuery models dataset;

2.  Extract the AST and CadQuery into graphs (intermediate representations) that can be used by task building and
    verification;

3.  Generate the tasks (in intermediate representation) from the graph;

4.  Render the prompts from the representation and compose the final dataset;

5.  Validate the dataset for correctness.

## CAD models to start from

Question-answering pairs need to start from CAD models, and while any dataset can be picked, we find a dataset with
these properties would be most useful:

- The dataset should be contamination-free,

<!-- -->

- The dataset should carry diverse CAD operations – in many datasets operations such as lofts,
  fillets are underrepresented.

- The dataset shapes should be complex – common CAD datasets such as Fusion360 or DeepCAD, being
  sourced from open-source models has a relatively short set of operations.

In our research we find that the CADEvolve dataset, being deliberately large (2M CAD models),
synthesized by LLMs and having high operation diversity, fits these constraints best.

## Extraction of CAD models into graphs

In order to synthesize tasks and answers to them, we first need to have extensive measurements of
plurality of CAD objects and relations between them. We extract a wide variety of entities (objects, such as vertex),
relations between them and measurements of either entities or relations. The extraction is done in three stages:

- Abstract Syntax Tree (AST) extraction,

- CadQuery execution and extraction.

- Building the graph (binding the AST and cadquery together)

The AST is useful as it allows to get e.g. CAD program operation order and operation parameters.
CadQuery execution and extraction do most of the measurement – geometric data such as vertex positions, face centroids
and orientation are extracted here. Finally, we build the graph and persist it in a way suitable for downstream
processing.

Entities:

- Program and construction (AST entities): CadQuery program, operation, feature.

- Sketch and frame: CadQuery profile, CadQuery workplane.

- Shape and material: solid state, region (added or removed material).

- Boundary elements: face, edge, vertex.

- Probing: point probe (for a task validating the model can answer if a point is in solid).

Relations:

- Topology: has_edge, adjacent_to.

- Provenance: creates, uses, part_of

- Material change: adds_material, removes_material.

- Probing: has_point_probe.

Measurements:

- Per entity: volume (solid state, region), area (face), length (edge), centroid (solid state, face,
  edge, vertex, region), axis-aligned bounding box (solid state), face count (solid state), edge count (face).

- Per pair: angle.

- Membership: probe point, distance to the nearest face surface, and the derived is_inside
  predicate.

## Task construction stage

Previous research shows that short code QA is close to saturated (BenchCAD Code QA best total 0.838;
Zhang et al., 2026), and as such our method should be particularly suitable for constructing longer tasks. Furthermore,
the dataset must evaluate a diverse number of operations and we may not collapse to a narrow distribution of tasks, yet
fit into computation and storage budgets. This proves to be not a simple task as:

- We should be careful with computational feasibility as tasks may require finding a “needle in a
  haystack” problem – in most CAD models, 10-step tasks are simply not sampleable and finding it without implementing
  significant optimization is not cheap enough.

- Tasks need to be correct across many edge cases and combinations of tasks (the validation procedure
  is in Section 4.12)

To address the rareness of high-step and some other tasks, we make our system demand-driven rather
than supply-driven – we perform a targeted search over tasks rather than sampling and filtering what we need, because
the overhead of rejecting unnecessary tasks proves cheaper and more interpretable than sampling and proving every
task.

The task construction stage does not yet produce the final text – it only produces a structured
representation of a task.

The algorithm is described in stages:

1.  We filter out tasks that are infeasible to solve in the first place (assuring our demand can be
    fulfilled (Section 4.9)

2.  Allocate tasks into programs that can most likely produce them (plan) (Section 4.9)

3.  Produce the tasks (Section 4.11)

4.  If insufficient tasks were produced to meet the plan in step 2, re-plan to use other programs and
    repeat them (redo steps 2 and 3)

5.  Complete and render the text given to LLM models.

## Filtering out impossible tasks

In order to prevent losing computational budget on infeasible tasks, we construct a matrix recording,
per step, where a target answer is computable: for example, a comparison task is constructable only on at least 3
logical steps, and we do not attempt to sample fewer than 3 steps for that answer type. On the other hand, some
configurations can never reach high steps by definition.

## Balancing the dataset

The dataset is balanced according to quantities set by the configuration – shares of target types per
step. For example, we expect a position answer at step 5 in 20% of tasks, and the algorithm greedily picks targets (task
answers) that satisfy the goal. This reordering happens frequently, so balancing is not static but dynamic during
dataset creation.

## Producing the tasks

The task is a set of predicates a model needs to apply in order to narrow down to a particular entity. We formulate the
problem similarly: pick the final result (it can be an entity or a property of an entity, e.g. the area of a face, or a
relation) and, using DFS, search for an order of clues that would produce a correct chain of predicates (clues) at the
length of clues required to reach the final goal. In the worked example of Figure 1, the algorithm picks the final edge
and, using DFS to narrow the set of answers, looks for a chain of predicates that expresses it. Because every clue is
necessary (Section 4.4) and every clue is a predicate that filters the set of candidate entities, each DFS step reduces
that set and chains don’t carry redundant steps, which keeps the search affordable.

## Procedure of validation of no ambiguity in tasks

This section describes the manual procedure for ensuring task correctness. To ensure that tasks are unambiguously
answerable, we conduct it in two phases:

- Manual review – we conduct manual review by attempting to solve a stratified subset of tasks, and asserting human
  answer match gold answers. The stratified sample is defined as a matrix of combinations of clue types and answer
  types.

- Evaluation and failure analysis of evaluation rollouts – we do a similar procedure and evaluate LLMs on a larger set
  of such tasks, and afterwards analyse where LLMs fail. This helps fix another set of edge cases and dataset ambiguity.
  The advantage of this is primarily scale and speed – it takes a human expert 5–25 minutes to solve a task, whereas it
  takes 1–2 minutes for an LLM in the no-tools harness, sampled at a concurrency of 100.

We do multiple rounds of this procedure until we verify that major task combinations and edge cases are solved
correctly, or find that models genuinely fail the reasoning.

## Evaluation procedure (per trial)

Given a task as rendered by the prompt renderer, we supply the LLM with the task as structured in the
prompt, paired with a generic system prompt that gives no additional conventions or answers. The model should respond in
a single structured tool call per task such as \`submit_position(x: float, y: float, z: float)\`. Because of numeric
error as well as minor mathematical errors made by the LLMs themselves, we expect an answer to be correct to 4
significant digits, so for an answer of \`11111.1\` we accept any answer within 11110 ± 5.

In the CadQuery and NumPy harnesses, models additionally have a \`bash()\` tool with access to a
(sandboxed) filesystem, and in both harnesses they have up to 10 attempts to solve a task. This is so that they are free
to execute scripts if they need to.

For the experiment-wide evaluation setting we refer to Section 3.3.

# Implementation

The code is split into two independent parts, with separate documentation and codebases: dataset generation and
evaluation.

## Split between Python and Go

For efficiency of dataset generation and development speed, we split dataset generation into two languages, Go and
Python, with Go running most of the data transforms (useful when running DFS over tens of thousands of relations in a
graph, involving substantial geometry computation and persistence) and a number of Python workers performing CadQuery
and other Python-only work. Such a split has significantly contributed to development speed on the dataset, because
dataset generation and its test suites run faster.

By default, we run all processing in Go, with exception of three Python processes:

- Program normalization – one step of preprocessing is the normalization of programs for AST
  processing.

- AST extraction – this uses Python’s native AST capabilities;

- CadQuery worker – CadQuery is a Python library and requires Python.

Between Go and Python bulk data is exchanged in Parquet files for large tabular datasets such as CAD graphs and minor,
less than 1mb unstructured data is exchanged is exchanged as \`stdin\`/\`stdout\` JSON.

## Dataset and evaluation run viewer

For the manual review described in Section 4.12 we constructed a dataset viewer that provides visual assistance during
review of datasets, with:

- A 3D viewer,

- Coloured review of each clue (a reviewer can pan around and see what each clue narrowed down to, as well as the final
  solution shown in 3D);

- Distribution of the dataset;

- Accept/defect buttons per task – rejections are stored, so debugging and test cases can be introduced later;

- Viewer of evaluation rollouts – we can see reasoning and tool calls of the dataset.

This significantly aids in rapidly finding and eliminating issues in the dataset, which the volume of review demands.
The dataset viewer is implemented as a small static Vite application.

## Evaluation runner

The evaluation runner is a standard evaluation runner, implemented in a mix of Go and Python. Python
takes a row from the dataset and queries an LLM for a result, and Go asserts that the result is correct. The split
between Go and Python is done because Go codebase already implements certain useful correctness-critical functions, in
particular around evaluation of answer correctness. The evaluation runner records reasoning trace, available for later
review.

## Dataset generation performance considerations

We found empirically that the cost of generating a task scales exponentially as the number of steps
grows.

|           |                                        |                                            |
|:----------|:---------------------------------------|:-------------------------------------------|
| **Run**   | **Number of DFS descensions per task** | **Share of programs that yielded no task** |
| Steps 1–5 | 5,324                                  | 58.6%                                      |
| Step 8    | 75,666                                 | 95.4%                                      |
| Step 9    | 104,144                                | 96.2%                                      |
| Step 10   | 137,934                                | 95.7%                                      |

Table 1: Processing consumption growth on longer tasks



As such, sampling higher-step tasks becomes roughly 26 times more expensive than sampling lower-step ones. We see two
ways to mitigate this: a larger program sample, so that task scheduling has a larger sample to pick from (the final
dataset was generated from 1,500 programs), and a scheduler that assigns programs better, particularly for long-step
tasks.

# Evaluation

We evaluate 3 LLMs on 2,100 trials, 700 per model, as described in Section 3.3. Success and cost
differ by harness, and not necessarily in the obvious direction: averaged over the three models, CadQuery lifts the
success rate from 77.9% to 91.2% while cutting the cost from \$0.53 to \$0.42 per 100 predictions, whereas NumPy costs
most (\$1.10) and returns the no-tools rate (78.0%) – \$1.42 on MiMo-V2.6-Flash against \$0.59 on Hy4-Flash, for no gain
in accuracy. Tables 2 and 3 give the per-model figures.

We analyse the reasoning patterns of LLMs manually. To save time and budget, we describe detailed
metrics only for DeepSeek-v4.1-Flash-1017, the strongest of the three models evaluated as shown in the Table 2.

Success metrics per model are shown in Table 2, cost per harness in Table 3 and quantity of tool
calls are shown in Table 4:

|  |  |  |  |
|:---|----|----|----|
| **Harness** | **DeepSeek-v4.1-Flash-1017** | **Hy4-flash (tencent)** | **MiMo-V2.6-Flash (Xiaomi)** |
| No tools harness | 259/300 (86.3%) | 246/300 (82.0%) | 196/300 (65.3%) |
| NumPy harness | 171/200 (85.5%) | 160/200 (80.0%) | 137/200 (68.5%) |
| CadQuery harness | 185/200 (92.5%) | 180/200 (91.0%) | 182/200 (91.0%) |

Table 2: Aggregate success metrics per model, over the 100 tasks



|                  |                              |                         |                              |          |
|:-----------------|:-----------------------------|:------------------------|:-----------------------------|:---------|
| **Harness**      | **DeepSeek-v4.1-Flash-1017** | **Hy4-flash (Tencent)** | **MiMo-V2.6-Flash (Xiaomi)** | **Mean** |
| No tools harness | \$0.46                       | \$0.49                  | \$0.65                       | \$0.53   |
| NumPy harness    | \$1.28                       | \$0.59                  | \$1.42                       | \$1.10   |
| CadQuery harness | \$0.25                       | \$0.21                  | \$0.81                       | \$0.42   |
| All harnesses    | \$0.63                       | \$0.44                  | \$0.92                       | \$0.66   |

Table 3: Cost in US dollars per 100 graded predictions, by harness and model



|  |  |  |  |  |  |  |
|:---|:---|:---|:---|:---|:---|:---|
| **Model** | **NumPy p25** | **NumPy p50** | **NumPy p75** | **CadQuery p25** | **CadQuery p50** | **CadQuery p75** |
| DeepSeek-v4.1-Flash-1017 | 0 | 0 | 3 | 2 | 3 | 7 |
| Hy4-flash | 0 | 0 | 2 | 2 | 4 | 8 |
| MiMo-V2.6-Flash | 0 | 2 | 4 | 4 | 6 | 9 |

Table 4: Tool calls per trial by harness and model, as quartiles over the 200 completed trials

p25, p50 and p75 are the quartiles of the number of tool calls in a trial; all three fall on integer call counts. A
NumPy p25 of 0 for DeepSeek and Hy4 means at least a quarter of their NumPy trials answered without executing a call;
the CadQuery distributions are shifted right, with MiMo-V2.6-Flash's p75 at 9 calls. The per-trial budget is 10
tool-call turns: DeepSeek and Hy4 issue one call per turn, so their trials at 10 calls sit at the budget, while a turn
may carry more than one call, which is how MiMo-V2.6-Flash reaches 16.

In addition, we evaluated NVIDIA Nemotron 3.5, but it proved unsuccessful on most tasks: it was the
most verbose and as such, expensive model and it repeatedly failed to submit an answer.

Note that the experiment-wide evaluation procedure and the per-trial evaluation procedure were
described in Section 3.3 and Section 4.13, respectively.

## Statistical analysis of the dataset

We make significant efforts towards making the dataset balanced, as described in Section 4.10,
Balancing the dataset. Our dataset has proved to be diverse, as described in the charts – a plurality of operations are
present, including rarer operations and clues. Certain targets are more frequent because of their natural occurrence –
for example, vertex, edge and face entities are always present in CAD models – and certain clue operations are more
frequent because they are combined: for example, “centroid” measures the centroid of faces, edges and solids, thus
covering multiple tasks.

Figure 2(b) shows the distribution of target categories per reasoning step count.

“Solid state” tasks appear only on step 1 – they are tasks to estimate the bounding box or volume of
a solid, which by definition does not transfer to higher step counts.



<!-- EMBEDDED IMAGE: media/image3.png (anchored figure, rendered above the Figure 2 caption) -->

Figure 2: Dataset statistics. (a) share of clue operations, (b) share of target categories per step, (c) answer meaning
by reasoning step, (d) task count by reasoning step.

Empirically, we find that sampling some task types, such as vertex tasks, becomes too difficult at higher step counts,
because the DFS search budget is exhausted before any task is found. Sampling more tasks at step 10 and above is
feasible; however, we do not sample more step 9 and step 10 tasks for budget reasons.

## Analysis of consistently successful tasks

## Analysis of reasoning patterns in no tools harness

Successful rollouts construct a coherent mental model of the 3D model and deduce the mathematics. A
lot of reasoning is spent on mathematics – the no-tools harness spent 2.3× more completion tokens than CadQuery, while
NumPy spent 2.2× more than no-tools, 5.1× CadQuery. Models are observed recalling how CadQuery works and attempting to
build a coherent 3D model in their reasoning.

## Analysis of successful rollouts in the CadQuery harness

The models successfully solve ~90% of tasks, and the pattern is: fetch all entities of the target type, for example the
centroids of all faces or the lengths of all edges together with their centroids, deduce which one is most relevant,
then fetch the properties of that entity. While this leads to the correct answer in most cases, we believe it is an
inefficiency – why do models not do it deterministically, in a SQL-query way? We know that all of our tasks are solvable
within exactly one well-constructed CadQuery/kernel operation. For example, it is possible to answer the question in
Figure 1 with a CadQuery script such as “find all edges on the top face intersecting a circular face”, in a way similar
to a SQL query; yet the models deduce it manually.

## Analysis of successful rollouts in the NumPy harness

It is remarkable that the NumPy harness is the most expensive harness, while being by a small margin the least
successful. The investigated model is found unable and/or unwilling to use NumPy to model 3D CAD – in fact, previous
unrecorded attempts to force it to model in NumPy saw steeper declines in performance, to ~60 pp. Of its correct trials,
75.1% use one or no NumPy call and 67.1% use none at all, while 75.8% of incorrect trials do use the tool. Zero-tool
trials are correct 93.5% of the time against 69.5% for tool-using trials, showing correlation between using NumPy to
model 3D CAD and failure.

## Analysis of failure modes

We find models are strong in mathematics and computing – including in the no-tools mode, where the model has no access
to a kernel – and failures are concentrated in exactly what our benchmark was attempting to elicit: entity
identification and geometry construction, with some failures in following instructions. We manually verified each
instruction to be correct, which is reinforced by the fact that most trajectories do get the instruction right. In
particular, we attribute failures across harnesses in Table 5:

|                  |                    |                   |                       |
|:-----------------|:-------------------|-------------------|:----------------------|
|                  | **% wrong entity** | **% failed math** | **% wrong CAD logic** |
| No tools harness | 65.9% (27)         | 12.2% (5)         | 22.0% (9)             |
| NumPy harness    | 58.6% (17)         | 20.7% (6)         | 20.7% (6)             |
| CadQuery harness | 66.7% (10)         | 26.7% (4)         | 6.7% (1)              |

Table 5: Failure modes by harness over the hardest 100-task subset, analysis of DeepSeek-v4.1-Flash-1017 failures. %
wrong entity denotes misidentification of an entity; % failed math denotes a mathematical error; % wrong CAD logic
denotes a failure to faithfully reproduce CadQuery.

# Conclusion and Future Work

We present a dataset generation system for evaluating models on long-horizon 3D CAD geometry reasoning, and evaluate
models on it. We show that although the strongest models solve most tasks, with 80% pass rates, they still fail some
tasks that involve 10 reasoning steps.

## Discussion

While we establish that there is headroom, and we observe models failing a share of tasks, only minor
improvements are needed for the evaluated models to reach \>95 pp pass rates (DeepSeek-v4.1-Flash) – an increase of only
9 pp over its no-tools rate – whereas other benchmarks such as Parametric CAD Bench v3 report a mean reward of 61.03 and
39.69 on create-and-edit (Chen, Xia and Mao, 2026).

Nevertheless, our dataset is large, reliable, diverse and readily extendable by modifying the
underlying software; it is our hope that it will serve as a basis for further work on long-horizon geometric
reasoning.

## Future work

We identify 4 areas of future work:

1.  Evaluating gains made by this dataset: we do not train a model or evaluate transfer of learning
    to answer these questions better to other CAD datasets. We believe transfer would occur, because a model that learns
    to make fewer errors in geometric reasoning is plausibly better on other CAD data, but this was not
    demonstrated.

2.  Visual reasoning: while visual reasoning evaluation exists, our, or similar to our approach can
    be readily extended to supply visual clue input, approximately as “the target face is higher than the face in the
    image 3”, which allows to train models on comprehension on image data.

3.  Semantic comprehension: our dataset largely uses geometric entity naming, whereas real usage may
    ask “what distance does the shaft travel?”. Datasets like QueryCAD (Kienle et al., 2024) have explored it, however
    QueryCAD is only 110 questions and simple QA as discussed earlier – not scaled to thousands of questions or complex
    parts.

4.  More complex and realistic CAD datasets: while datasets like CADEvolve and Zero-to-CAD have made
    the geometry more complex beyond previous datasets, we do not find synthetic datasets for e.g. assemblies, or
    realistic geometry, or geometry involving other entities, such as fluids, motors, electronics; which inevitably
    appear during engineering usage.  
    

# References

Ataei, M., Askari, F., Malekshan, K.R. and Jayaraman, P.K. (2026) Zero-to-CAD: Agentic Synthesis of Interpretable CAD
Programs at Million-Scale Without Real Data, arXiv preprint arXiv:2604.24479.

Chen, M., Xia, Y. and Mao, H. (2026) Parametric CAD Bench v3: Evaluating Agentic Parametric CAD Authoring from Text and
Engineering Drawings, arXiv preprint arXiv:2611.02659.

Elistratov, M., Barannikov, M., Ivanov, G., Khrulkov, V., Konushin, A., Kuznetsov, A. and Zhemchuzhnikov, D. (2026)
CADEvolve: Creating Realistic CAD via Program Evolution, arXiv preprint arXiv:2602.16317.

Guo, Z., Yang, Z., Li, Y., Zhang, X., Gao, W., Wang, J., Li, C., Liu, X. and Jian, P. (2026) Can LLMs See Without
Pixels? Benchmarking Spatial Intelligence from Textual Descriptions, arXiv preprint arXiv:2601.03590.

Kabisov, S., Savrasov, G., Elistratov, M., Rodriguez, A., Ignatiev, D., Gavrilov, N., Uzdenov, R., Boyko, A.I.,
Pasechnik, I., Konushin, A. and Kuznetsov, A. (2026) CADENA: Stepwise CAD Reverse Engineering, arXiv preprint
arXiv:2608.00799.

Kienle, C., Alt, B., Katic, D., Jäkel, R. and Peters, J. (2024) QueryCAD: Grounded Question Answering for CAD Models,
arXiv preprint arXiv:2409.08704.

Ma, X., Sun, T., Chen, S., Bhalgat, Y., Gu, J., Chang, A.X., Armeni, I., Laina, I., Peng, S. and Prisacariu, V.A. (2026)
Do 3D Large Language Models Really Understand 3D Spatial Relationships?, *International Conference on Learning
Representations (ICLR)*.

Wang, B., Zhao, X., Yu, S., Li, X., Yong, S., Yang, C., Chen, T., Du, R., He, H., Zhao, C. and Wu, T. (2026) 3DCodeEdit:
Benchmarking Instruction-Guided 3D Program Editing, arXiv preprint arXiv:2610.38231.

Wang, J., Liang, B., Hu, C., Zhang, L., Liu, X., Zhang, M., Li, J. and Li, X. (2026) SuCo: Sufficiency-guided Continuous
Adaptive Reasoning, *International Conference on Machine Learning (ICML)*.

Wang, T., An, K., Du, C., Yang, Z., Zhu, Y., Yang, X., Zhu, H., Wang, Z., Qian, F., Yang, Y. and Ren, Q. (2026)
MechReason: Benchmarking Multi-Image Multi-Hop Reasoning in Mechanical Engineering, arXiv preprint arXiv:2609.16012.

Zhai, C., Cheng, X., Cheng, H., Guan, Z., Fan, M., Tang, Y., Feng, P. and Zeng, L. (2026) ConCAD: Constraint-Aware
Image-to-CAD Generation with Dual-Granularity Rewards, arXiv preprint arXiv:2609.34494.

Zhang, H., Liu, K., Chen, M., Li, L., Yang, S., Peng, C. and Chen, H. (2026) BenchCAD: A Comprehensive,
Industry-Standard Benchmark for Programmatic CAD, arXiv preprint arXiv:2605.10865.

# Appendix A: Task samples

Four tasks are reproduced verbatim from the training split, as an LLM model receives them:
conventions block, program, question, clues, and, for the multiple-choice task, the answer choices.
Gold answers are printed to four significant figures, not as part of the prompt.

**A.1  Rank of a face, 2 reasoning steps, integer answer.**

Directions use the program frame: +x is right, +y is back, +z is up. Faces, edges, and vertices are those of the final solid state.

```python
import cadquery as cq

wp1 = cq.Workplane("XY")
wp2 = wp1.cylinder(158, 100)
wp3 = wp2.faces(">Z")
wp4 = wp3.edges()
wp5 = wp4.chamfer(60)
wp6 = wp5.faces("<Z")
wp7 = wp6.edges()
wp8 = wp7.chamfer(60)
result = wp8
```

Of the faces that remain before the last clue, what is the rank of the target face when they are
ordered by area from largest to smallest?

1. The target face is cylindrical.

*Gold answer: 3.*

**A.2  Identity of a face, 5 reasoning steps, multiple choice.**

Directions use the program frame: +x is right, +y is back, +z is up. Faces, edges, and vertices are those of the final solid state.

```python
import cadquery as cq

wp1 = cq.Workplane("XY")
wp2 = wp1.box(200, 42, 100)
wp3 = wp2.edges("|X")
wp4 = wp3.fillet(5)
wp5 = wp4.edges("|Y")
wp6 = wp5.fillet(2)
wp7 = wp6.faces(">Y")
wp8 = wp7.workplane()
wp9 = wp8.center(0, 0)
wp10 = wp9.circle(6)
wp11 = wp10.cutThruAll()
result = wp11
```

Which face satisfies these conditions?

1. The area centroid Z coordinate of the target face is less than 48.73.
2. The area centroid Z coordinate of the target face is greater than -48.73.
3. The area centroid Y coordinate of the target face is less than 18.98.
4. The area centroid Y coordinate of the target face is greater than -18.98.
5. The target face is cylindrical.

A. the face whose area centroid is (99.19, -18.78, 47.78)
B. the face whose area centroid is (-99.19, 18.78, 47.78)
C. the face whose area centroid is (-100, 0, 0)
D. the face whose area centroid is (99.19, 18.78, 47.78)
E. the face whose area centroid is (99.19, -18.78, -47.78)
F. the face whose area centroid is (100, 0, 0)
G. the face whose area centroid is (0, 0, 0)

*Gold answer: G.*

**A.3  Surface area of a face, 10 reasoning steps, numeric answer.**

Directions use the program frame: +x is right, +y is back, +z is up. Faces, edges, and vertices are those of the final solid state.

```python
import cadquery as cq

wp1 = cq.Workplane("XY")
wp2 = wp1.box(200, 99, 64)
wp3 = cq.Workplane(
    cq.Plane(
        origin=cq.Vector(100, 50, 0),
        xDir=cq.Vector(0, -2, 0),
        normal=cq.Vector(2, 0, 0),
    )
)
wp4 = wp3.moveTo(0, -19)
wp5 = wp4.threePointArc([28, 0], [0, 19])
wp6 = wp5.close()
wp7 = wp6.extrude(-200, combine=0)
wp8 = wp7.edges("|X")
wp9 = wp8.fillet(2)
wp10 = wp2.cut(wp9)
result = wp10
```

What surface area does the target face have?

1. The target face is adjacent to a face whose area centroid Y coordinate is greater than 40.57.
2. The target face is adjacent to a face whose area is greater than 9098.
3. The target face is adjacent to the face facing +x.
4. The area centroid Z coordinate of the target face is greater than -22.35.
5. The target face is adjacent to a face whose area centroid Z coordinate is less than -9.623.

*Gold answer: 216.9.*

**A.4  Area centroid of a face, 3 reasoning steps, coordinate answer.**

Directions use the program frame: +x is right, +y is back, +z is up. Faces, edges, and vertices are those of the final solid state.

```python
import cadquery as cq

wp1 = cq.Workplane("XY")
wp2 = wp1.box(55, 200, 125)
wp3 = wp2.edges("|Z")
wp4 = wp3.fillet(13)
result = wp4
```

What is the area centroid of the target face?

1. The area centroid Y coordinate of the target face is less than 47.64.
2. The area centroid X coordinate of the target face lies between -25.14 and -11.39.

*Gold answer: (-22.78, -95.28, 0).*

[^1]:
    > brep-bench, a benchmark that measures capabilities of open-source B-rep kernels: https://brepbench.org (accessed
    > 27 November 2026).

[^2]:
    > BenchCAD 2.0 release notes, covering the reconstruction, assembly and PCB-wiring tasks:
    > https://benchcad.com/blog/benchcad-2 (accessed 27 November 2026).

[^3]: Target categories: This is standard terminology for CAD so we leave it not explained in the paper; documentation
    on each can be found in the dataset documentation or in CadQuery documentation.
<!--
Word comments carried by the .docx (pandoc drops them; listed here verbatim).
Author of all three: maksym.

[0] Reviewer comment on the Introduction:
    Please revise the wording and presentation of the Introduction to make it
    more consistent with academic writing conventions. In particular, avoid
    repeatedly using first-person expressions such as "Our primary research
    question", "Our objectives" and "Our contributions". These are not
    grammatically incorrect, but neutral academic headings would be more
    appropriate and consistent. Please use: Primary Research Question /
    Secondary Research Questions / Research Objectives / Research
    Contributions / Study Limitations / Structure of the Report.
    Also, please review the wording of the primary research question, as
    "dataset construction model" is not a natural expression in this context.
    Use "dataset generation approach" instead. The objective "Show limitations
    of the current models" is too vague and should be rewritten to explain what
    will actually be evaluated. Finally, correct the numbering and formatting in
    the final paragraph describing the report structure (see example below).
    Please ensure that all these changes are made in the revised version rather
    than simply resubmitting the previous text.
    Example: "The rest of this article is arranged as follows. Section 2
    reviews related work, Section 3 describes the research methodology, Section
    4 the design specification and Section 5 the implementation. Section 6
    presents the evaluation, and Section 7 concludes the report and outlines
    future work."

[1] On the glossary pointer in Section 3.6:
    Is this a bad idea? I never seen anything like this in the paper - but yes,
    there is a central "glossary" file.

[2] On the conventions-block list in Section 3.2:
    partial duplication with 3.2.
-->
