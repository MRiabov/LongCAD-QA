<!--
Provenance: pandoc dump of LongCAD-QA_report.docx (2026-12-09), for review only.
The .docx is the source of truth; this file is a working copy.
What pandoc did not carry over:
  - inline/highlight markup (<span class="mark">) was stripped as presentation-only;
  - the three embedded images (media/image1.png title logo, image2.png = Figure 1,
    image3.png = Figure 2) are placeholders, marked EMBEDDED IMAGE below;
  - the three Word comments are listed at the end of this file.
Re-dump with:
  pandoc -f docx -t gfm --wrap=auto --columns=80 --markdown-headings=atx \
    "docs/paper/LongCAD-QA_report.docx" -o docs/paper/LongCAD-QA_report.md
-->

LongCAD-QA: A Dataset Verifying Long-Horizon Geometry Reasoning over Complex
CAD Programs

Project Report

MSc Research Project/ (Research) Practicum/ Internship

Master of Science in Artificial Intelligence

Maksym Riabov

Student ID: 25194372

School of Computing

National College of Ireland

Supervisor: Syed Abidi

Date: 27 November 2026

LongCAD-QA: A Dataset Verifying Long-Horizon Geometry Reasoning over Complex
CAD Programs

Maksym Riabov

25194372

**Abstract**

> LLMs have become notably strong in CAD reconstruction, with open,
> training-ready datasets focusing on reconstruction, engineering standard
> following and editing. However, beyond simple QA or reconstruction, little to
> no work focuses on long-horizon, multi-step tasks requiring logical and
> mathematical reasoning. We present a dataset synthesis method and a dataset
> that allows evaluating capabilities of LLMs in long-horizon, multi-step
> geometric reasoning, generated and validated through a CAD kernel as well as
> human experts. We show that frontier models are only 50–80% successful without
> tool assistance, as errors accumulate along the way, showing headroom in
> geometric reasoning. We open-source the dataset at
> [https://huggingface.co/MRiabov/LongCAD-QA](https://huggingface.co/MRiabov/[...])
> and code at github.com/MRiabov/LongCAD-QA

# Introduction

Benchmarks of CAD agents have observed that models make and accumulate
mathematical and geometrical errors \[BenchCAD citation\], which slows down
engineering work and limits the practical value of CAD modelling agents. This
motivates an investigation into the long-horizon geometrical reasoning
capabilities of LLMs.

High-performing agents can already do reconstruction and CAD editing well,
scoring 50 pp to 90 pp on recent benchmarks. However, the unit capability of CAD
geometrical reasoning over a long horizon – in tasks requiring 30k to 50k tokens
to complete, such as comprehending the geometry and measurements of hundreds of
vertices, edges and faces given only CAD text – remains unevaluated.

Empirically, we find that while short-horizon tasks are successful, when models
are required to reason about geometry over a longer horizon and involving
diverse geometry, they accumulate errors. To verifiably demonstrate the
shortcomings, we create a scalable dataset synthesis method and a dataset of
long-horizon and complex geometrical questions. Each question can be solved in
5–25 minutes by a human CAD expert.

Primary research question:

- How to create a large but reliable dataset of arbitrarily complex 3D CAD geometry questions at low cost, requiring minimal human involvement, and at scale?

Secondary research questions:

- What are the failure modes of LLMs on tasks involving many geometric steps?

- What is the cost of running LLM models over geometric
  reasoning, and are they concise, efficient?

Research Objectives:

- To create a system, validated by a domain expert, that allows sampling
  genuinely challenging tasks on CAD reasoning from CAD models.

- Show limitations of the current models on geometry reasoning.

Research Contributions:

- A large but verified dataset allowing training of models on question-answering
  pairs of deep and progressively complex CAD questions with complex and diverse
  CAD models,

- Minimum sufficient solutions to the questions allowing easy and dense
  optimization of LLM trajectories on it,

- Evaluating state-of-the-art models and showing where they are still lacking in
  geometry reasoning, including efficiency.

Study Limitations:

- We evaluate three LLMs only on approximately 750 trajectories each, spanning
  multiple levels and multiple clue types. Our results are statistically limited
  by budget.

- We do not train a model on the dataset, nor measure transfer of improvement to
  other benchmarks.

- The dataset covers only one CAD engine. There are now numerous B-rep kernels
  including open-source ones[^1], but we deem it sufficient as CadQuery is the
  widely adopted open-source CAD modelling application, being used in most major
  papers (Ataei et al., 2026).

The rest of the work is arranged as follows: Section 2 reviews Related work,
Section 3 outlineswhat is expected from the dataset as well as prinicples used
during evaluation, Section 4 goes over the specification of the dataset
generation and the evaluation procedure. Section 5 describes the implementation
details, Section 6 describes the implementation and Section 7 concludes and
presents open future work.

# Related Work

LLMs in CAD have seen a surge in research and industry results in Q2 and Q3,
producing twice as much literature as in Q3 a year ago in the same field. In Q3,
198 papers were produced, with 45% focusing on generation, 20% on agent
tool-use, ~20% focusing on application and ~9% on evaluation or foundational
datasets.

## CAD generation and reconstruction

Recent work has demonstrated major progress in CAD generation and
reconstruction, partially driven by large synthetically generated datasets -
both Zero-To-CAD and CADEvolve were released as million-scale datasets, where
CADEvolve released a dataset of deliberately as complex shapes as possible
which, in CADEvolve, was used to train a CAD reconstruction LLM. A plurality of
papers have focused on improving Text- and Image-to-CadQuery, saturating
reconstruction benchmarks (Kabisov et al., 2026; Zhai et al., 2026) – BenchCAD
1.0 now reports OpenAI and Sonnet models eclipsing 0.96, while editing remains
unsaturated; perhaps due to editing being more complex to scale
data-wise.

While reconstruction datasets such as CADEvolve and Zero-To-CAD were created to
train reconstruction capabilities, they do not allow to train models in exact
mathematical and comprehension depth leading to success or failure on CAD
workflows – e.g. if a model misplaces a box by 20% relative to the reference,
the common chamfer-distance and boolean-overlap metrics still award 80% of the
reward, even though the resulting CAD model may or may not serve the use-case.
This also makes reconstruction rewards noisy – a partial solution is credited
proportionally.

As such, in contrast to reconstruction datasets, which provide a noisy reward
during training, our dataset allows training comprehension with a concrete,
verifiable reward.

## Geometry comprehension benchmarks

Closest spiritually to our dataset are procedurally generated 2D and 3D geometry
reasoning benchmarks such as SiT-Bench (Guo et al., 2026) and Real-3DQA (Ma et
al., 2026), which explicitly evaluate models’ 3D comprehension abilities from
text inputs, without access to visuals. They are similar in that they evaluate
models on procedurally generated geometry, but they do not evaluate or focus on
CAD-specific geometry such as selectors, vertices, and boolean operations — only
on text descriptions of problems.

## CAD comprehension benchmarks

BenchCAD 1.0 (Zhang et al., 2026) has evaluated CAD generation across 4
benchmarks – Vision2Code, Code Edit, Vision QA, Code QA; so Code QA was already
studied, however the dataset focuses on benchmarking simple question answering
such as compliance to a standard (e.g. whether a thread size is compliant),
whereas our dataset focuses on verification of longer horizon and mathematical
geometrical reasoning, requiring answering 1–10 chained and complex questions,
narrowing down from a median of \[...\] entities to a single entity, at scale
and varying depth.

BenchCAD 2.0/2.1 are reconstruction only (assemblies, PCB wiring) and add no
comprehension task.[^2]

QueryCAD (Kienle et al., 2024) is an earlier similar work evaluating
capabilities of LLMs on answering factual questions based on CAD models, but
without CadQuery and without geometrical depth. A model was asked to answer, for
example “*What different diameters do the holes have*?” while we ask “*How many
holes does a face whose centroid lies between X [0.379–3] and Y [9.31–10]; the
face is also adjacent to a unique face which faces +x and whose [...]?”, scaling
deeply on up to 9 such clues that the model must solve through correctly. Our
evaluations show that the latter is significantly more complex to complete. Our
work is therefore similar, but we produce more complex, requiring longer reasoning tasks. Furthermore,
QueryCAD only presents a dataset with 110 questions, whereas our dataset
construction procedure can synthesize an arbitrary number of questions; we
release a dataset with 10000 questions.

MechReason (Wang, T. et al., 2026) is a benchmark evaluating multi-view and
multi-hop reasoning of LLMs on mechanical engineering publications and papers;
however it synthesizes QA pairs from papers and does not evaluate models on CAD
programs, nor is it verifiable via a kernel.

The gap we identify is multi-step, complex reasoning, asking
a question such as what is the length of a particular edge, in a model with
50–300 edges, where the edge is described loosely, in a way demanding
interpreting how the CAD model is built.

## QA datasets and verifiable reasoning

Verifiable reasoning and evaluation by tool calling have become the de facto
standard for factual question-answering training, with the advantage of:

- Allowing stable training – no noisy LLM-as-a-judge is necessary, with
  verifiable reasoning being ubiquitous in physics, 3D and geometry datasets,

- Allowing conciseness training – numerous studies, such as SuCo (Wang, J. et
  al., 2026), focus on removing redundant reasoning and thus cost and latency by
  following the minimum required reasoning to achieve the objective.

It is also notable that many fields such as code, medical,
legal benchmarks started from simple QA answering, only later progressing to
develop general agent capabilities. As such, we believe it is necessary to
increase the “raw” capability of models on handling geometry, in particular from
CAD code.

## Research gap and justification

While a plurality of papers look for ways to benchmark capabilities in
reconstruction and editing, our dataset, its construction method and evaluation
address:

- Demanding reasoning over geometry over higher number of
  steps – our dataset probes farther than others on logical and mathematical
  steps that are necessary to solve a given CAD problem correctly; and a method
  that allows to synthesize such questions at scale,

- What are the shortcomings of today’s open-source LLMs that
  are found during reasoning.

# Research Methodology

As in any knowledge domain, CAD operations are diverse – as shown by CADEvolve
(Elistratov et al., 2026), which reports that in early 2026, because the large
datasets used for training lacked diversity, models were only proficient in a
few operations, even when more appropriate ones were available. As such, the
dataset needs to take care to supply diverse evaluation material, and the
evaluation can not focus on an aggregate pass rates, rather focusing on
particular edge cases models can or can not execute successfully.

## Research design, variables and hypotheses

We construct the dataset across multiple axes:

- Clues and question types – which geometry in particular do models fail on?
  E.g. a model can be successful on modelling with boxes, but unable to compute
  fillets appropriately. Can models reliably estimate volume changes? A wide
  variety of questions evaluating different capabilities are available.

- Depth – when task geometrical complexity is composed, what is the reasoning
  depth a model can solve reliably?

- Harnesses – given different tools available to the agent (no tools, NumPy,
  CadQuery), how does being able to verify, and with which tools, increase
  success rate and decrease costs?

- Models – we evaluate three large language models to ensure fairness of the
  evaluation.

Our hypothesis is H1: there are limits beyond which models show reasoning gaps,
and these limits differ per harness.

As other datasets already cover simple question-answering pairs (such as looking
up the radius of a hole), we deliberately abstain from questions that do not
require deep geometrical reasoning, and at least 95% of our dataset contains
geometry-focused questions, to increase the contribution of the dataset to geometric depth.

## Format of tasks

The dataset focuses on closed question-answering, with everything necessary for
an expert to answer a question correctly, with an example in Figure 1. We find
that a human expert is able to resolve the task in about 5–25 minutes, depending
on the complexity of the question. Notably, in Figure 1, the visual of the
program is shown, while the LLM only has access to the code.

<!-- EMBEDDED IMAGE: media/image2.png (anchored figure, rendered above the Figure 1 caption) -->

**Figure 1. A task generated from a simple box-with-a-hole program. The question
and two clues to resolve it are on the left, the final solid on the right
(program code is omitted). The target circular edge (orange) is referred to by
both clues: it is an edge of the top face (blue, clue 1) and an edge of the
cylindrical face (green, clue 2). The answer of 12.57 mm is computed by
executing a program.**

We arrange the prompt as follows (an example is given in Figure 1):

1. The first paragraph is a “conventions block” – a paragraph stating all
    non-obvious rules and assumptions, simplifications that the dataset makes
    for this task. For example, as tasks mention “front, right, up”, we state in
    the task that “+x is right, +y is back and +z is up.”

2.  The Python, CadQuery program text,

3.  A question,

4.  Clues necessary to answer,

5.  (optionally, when multiple choice is present) Multiple
    choice answer.

## Evaluation protocol

We find that models are already strong at these tasks and as such, attempt to
give the most complex tasks we can give to the models. Hence, we assemble a
dataset to represent as many complex task as we can while fitting the budget:
for each answer meaning, we sample 10 most complex tasks
available in the answer meaning (complexity measured by quantity of tasks). This
gives a good balance while being sufficiently representative.

Afterwards, we run 3 trials of “no tools” harness, 2 trials
of “CadQuery” harness and 2 trials of “NumPy” harness; repeated over 3
models.

We report:

- Cost in tokens and number of tool calls spent per evaluation,

- Correctness.

We report the metrics on the combination of:

- Tasks (clues),

- Depth (number of narrowing steps required to derive an answer),

- Models,

- Harnesses.

## Harnesses

We use three harnesses to evaluate different CAD reasoning skills and the
internal reasoning of models:

- No tools – the model must only answer the question given a question and reason
  about it in plaintext (the importance of this is that stronger models can
  estimate correct solutions *without* doing a tool call which is cheaper),

- NumPy-only harness – the model has access to NumPy and Python, being able to
  estimate CAD using Python (the importance of this harness is twofold: being
  able to estimate complex CAD without a CAD kernel, such as in cases of
  on-paper feasibility analysis, as well as not being limited to CadQuery alone,
  i.e. Being able to estimate in other 3d suites without API access)

- CadQuery-enabled harness - CadQuery is the most widely used CAD library, being
  popular in the largest recent CAD datasets - Zero-To-CAD, CADEvolve and others
  (the importance of this is general case when CadQuery is available).

## Reproducibility

The dataset is (almost) strictly reproducible – the dataset generator is a
pipeline reliant fully on hashed inputs and outputs, using UUIDv5 for stable,
reproducible hashing. The only deliberate omission from full reproducibility is
timeouts on \`cadquery\` execution – when a cadquery execution is exceeding a
time limit (30s), we drop the program; it results in 7~15% of programs being
different, varying the run. After cadquery was executed and cached, the pipeline
is reproducible.

## Terminology used in the paper

 To disambiguate certain terms specific to our dataset
format, we define the following terms (grouped by a representative
group):

- Tasks:

  - Target: the entity being searched for in the task.

  - Clue: a predicate narrowing down entities.

  - Clue operation: the underlying logical operation
    (predicate).

  - Reference: a reference to another entity, for example,
    ”higher than face facing +x” = the “face facing +x” is being
    referenced.

  - Multi-step reference – reference, with multiple clues
    narrowing down a referenced entity.

  - (reasoning) Step count: quantity of logical reasoning
    steps necessary to take for a model as defined by our system.

- Answers:

  - Answer format: format, datatype of the answer – integer,
    floating point number, position

  - Answer meaning: meaning of the answer – length, area,
    rank, count. For example, a answer format of a floating point can be both
    for edge length and area.

  - Target category: the geometric type of entity being
    searched for, e.g. Face, vertex

- Internal representations:

  - CAD graph: the internal representation holding entities
    and relations for a CAD program.

  - Task definition: an internal representation for defining
    a task. Defines the clue operations and their results, as well as final
    answer before being rendered into text.

  - (CAD graph) entity: a CAD entity such as a vertex, face,
    edge.

  - (CAD graph) relation: a relation between two CAD graph
    entities, usually measuring something. For example, distance between two
    entities’ centroids.

  - (CAD graph) measurement: a measurement/parameter on
    either entity or relation, for example a volume of a solid or an area of a
    face.

To resolve any terminology ambiguity, we refer the reader to
read \`glossary.md\` document in the paper code.

# Design Specification

In this section, we will describe how the dataset and evaluation procedures were
built, focusing on the dataset.

## Task model

A task is a single question-answering pair, defined by input geometry and the
clues supplied to the model. Given a 3D model as a whole which may have 20,000
entities and relations, the model, given a set of clues needs to narrow down to
an entity or operation, for example finding the correct face among hundreds of
entities. For example, in a simple box-with-a-hole program (Figure 1), we derive
all entities and relations between them, and select clues as follows:

- Picked target (the expected final result) entity: circular edge where the hole
  meets the top face,

- Picked property of the edge: length.

- Clue 1: the target edge is an edge of the face touching the top of the
  axis-aligned bounding box.

- Clue 2: the target edge is an edge of the cylindrical face.

The model thus needs to find all 15 edges of the final solid state, keep the
five that are on the top face, and filter them into one that would be
cylindrical. By design and verifiably, each clue in the dataset is necessary, so
the LLM can never reach the answer while omitting any of the
clues.

## Diversity amongst tasks 

In total, we support the following types:

- Target categories: operation, feature, solid state, face, edge, vertex,
  CadQuery profile, CadQuery workplane, region, scalar value.[^3]

- Clue operations: angle, centroid, area, length, volume, categorical
  (categorical value of an entity e.g., face being cylindrical or flat), has
  edge, adjacent to, provenance.

- Answer formats: multiple choice, number, integer, boolean, 3D coordinate,
  bounding box, structured object.

- Answer meanings: position, rank, identity (task: identify a
  particular face), volume, length, area angle, count, bounding box size.

We will describe the balancing rules in the next
section.

## Validity rules and quality gates

In order to validate the quality of our dataset, we enforce dataset-wide
validation; this is outside of individual task validity which is described in
“4.2.1 What makes a task valid“.

Quality and diversity:

1.  Tasks must be diverse amongst:

    1.  Clues that lead to the final answer – no clue may be
        represented more than 25% and less than 2% of the dataset. Our dataset
        has a median is 12% of clue type representation, which across 9 tasks is
        fairly balanced.

    2.  Answer types, categories and meanings – the way to
        answer a task showing that nevertheless the model understood the
        geometry is also similarly diversified (2-25% range across every
        diversity axis)

    3.  CAD models they were generated from – no CAD model
        may be represented more than 1% to maintain CAD model diversity.

2.  At least 95% of our dataset has geometrical
    questions as noted in Section 3.1

3.  Human review: while tasks are sampled deterministically, we review a sample
    of questions that is as diverse as possible. The
    procedure is defined in Section 4.9

## Validity rules and quality gates

We ensure the following validity rules when
constructing a task:

- **Correct answer** — produced by executing the CadQuery
  program or by an exact derivation (can be validated by a kernel
  validation)

- **Exactly one answer** — the target (resulting entity)
  resolves to one entity or similar enties resulting to one answer. The latter
  can be explained as: in a random parallelepiped (box), two faces would have
  the same area, or 4 edges the same length; all 4 can be considered as the
  final result.

- **Every clue is true** — every clue narrows to the correct
  set of entities.

- **Every clue is necessary** — removing any clue must leave
  at least two distinct answers or change the answer.

- **Having minimum distance between answers** — every
  comparison clears a minimum margin of at least 1% relative, so answers are
  sufficiently dissimilar and can’t be ambiguous due to kernel difference or a
  rounding error.

- **Reasoning about CAD geometry is required** — at least one
  reasoning step needs to comprehend geometry/topology, not just the program
  text (R-4; ≥95% of the dataset).

- **No answer leakage** — the prompt never contains an
  answer.

- **No trivial shortcut** — answering must span enough
  operations or a topology change; too simple answers are rejected (e.g.
  calculate a volume of a box which nothing intersects – calculated simply as
  W\*H\*D – too easy).

- **Statistically significant multiple choice** — the
  multiple choice has at least 5 candidates to be more statistically
  singificant.

- **Answer evidence present** — every answer records the
  graph entity/measurement and the exact rule that produced it.

## Task construction pipeline 

Constructing valid question-answering tasks with correct and unambiguous answers
proves the most challenging part of the project, due to breadth of tasks
required for comprehensive evaluation as well as complexity of human validation
of tasks. We describe the design specification of the pipeline in the following
sections. 

The implementation is a Directed Acyclical (DAG) graph follows this structure:

1.  Ingest and preprocess the input CadQuery models dataset,

2.  Extract the AST and CadQuery into graphs (intermediate representations) that
    can be used by task building and verification,

3.  Generate the tasks (in intermediate representation) from the graph.

4.  Render the prompts from the representation and compose the final dataset

5.  Validate the dataset for correctness.

## CAD models to start from

Question-answering pairs need to start from CAD models, and while any dataset
can be picked, we find having a dataset having with these properties would be
most useful:

- The dataset should be contamination-free, 

- The dataset should carry diverse CAD operations – in many
  datasets operations such as lofts, filets are underrepresented.

- The dataset shapes should be complex – common CAD datasets
  such as Fusion360 or DeepCAD, being sourced from open-source models has a
  relatively short set of operations.

In our research we find that CADEvolve dataset, being
deliberately large (2M CAD models), synthesized by LLMs and having high
operation diversity fits these constraints best.

## Extraction of CAD models into graphs

In order to synthesize tasks and answers to them, we first
need to have extensive measurements of plurality of CAD objects and relations
between them. We extract a wide variety of entities (objects, such as vertex),
relations between them and measurements of either entities or relations. The
extraction is done in three stages:

- Abstract Syntax Tree (AST) extraction,

- CadQuery execution and extraction.

- Building the graph (binding the AST and cadquery
  together)

The AST is useful as it allows to get e.g. CAD program
operation order and operation parameters. CadQuery execution and extraction does
most of the measurement – geometric data such as vertex position, face
centroids, orientation are extracted here. At last, we build the graph and
persist it in a way suitable for downstream processing.

Entities:

- Program and construction (AST entities): CadQuery program, operation, feature.

- Sketch and frame: CadQuery profile, CadQuery workplane.

- Shape and material: solid state, region (added or removed material).

- Boundary elements: face, edge, vertex.

- Probing: point probe (for a task validating the model can answer if a point is
  in solid).

Relations:

- Topology: has_edge, adjacent_to.

- Provenance: creates, uses, part_of

- Material change: adds_material, removes_material.

- Probing: has_point_probe.

Measurements:

- Per entity: volume (solid state, region), area (face),
  length (edge), centroid (solid state, face, edge, vertex, region),
  axis-aligned bounding box (solid state), face count (solid state), edge count
  (face).

- Per pair: angle.

- Membership: probe point, distance to the nearest face
  surface, and the derived is_inside predicate.

## Task construction stage

It is shown by previous research that short code QA is
saturated \[benchCAD 1.0\] and as such, our method should be particularly
suitable for constructing longer tasks. Furthermore, the dataset must evaluate a
diverse number of operations and we may not collapse to a narrow distribution of
tasks, yet fit into computation and storage budgets. This proves to be not a
simple task as:

- We should be careful with computational feasibility as
  tasks may require finding a “needle in a haystack” problem – in most CAD
  models, 10-step tasks are simply not sampleable and finding it without
  implementing significant optimization is not cheap enough.

- Task need to be correct, across many edge cases and
  combinations of tasks (the validation procedure is in \#4.7)

To address the rareness of high-step and some other tasks, we
make our system demand-driven rather than supply-driven – we perform targeted
search over tasks rather than sampling and filtering what we need, as the
overhead of rejecting unnecessary tasks proves cheaper and more interpretable
than sampling and proving every task.

The task construction stage does not yet produce the final
text – it only produces structured representation of a task, for example, a task
construction stage

The algorithm is described in stages:

1.  We filter out tasks that are infeasible to solve in the
    first place (assuring our demand can be fulfiled (#4.6.1)

2.  Allocate tasks into programs that can most likely produce
    them (plan) (#4.6.1)

3.  Produce the tasks (#4.6.3)

4.  If insufficient tasks were produced to meet the plan in
    \#2, re-plan to use other programs and repeat them (redo \#2 and \#3)

5.  Complete and render the text given to LLM models.

## Filtering out impossible tasks 

In order to prevent losing computational budget on infeasible
tasks, we construct a matrix of, per step, where a target answer is computable:
for example, a \[comparison task is simply not constructable on tasks\] is
constuctable on at least 3 logical steps, and we don’t attempt to sample less
than 3 steps for the answer type. On the other hand, some configurations can
never reach high steps by definition.

## Balancing the dataset 

The dataset is balanced according to set by configuration
necessary quantities – shares of target types per step. For example, we expect
that a position answer is expected at step 5 in 20% of tasks, and the algorithm
greedily picks targets (task answers) which satisfy the goal. This reodering
happens frequently, so balancing isn’t static but is dynamic during dataset
creation.

##  Producing the tasks

The task is a set of predicates a model needs to apply in order to narrow down
to a particular entity. We formulate the problem similarly: pick the final
result (it can be an entity or a property of an entity, e.g. area of a face, or
a relation), and using DFS, search for an order of clues that would produce a
correct chain of predicates (clues) at the length of clues required to reach the
final goal. In the worked example of Figure 1, the algorithm pick the final edge
and using DFS which narrows set of answers, looks for a chain of predicates that
express it.

A useful optimization “Every clue is necessary” is a useful property that makes
narrowing cheap: Any clue is a predicate: it removes at least one possible
answer.

Per CAD program, we would attempt to fill the budget with
multiple final answers

## Procedure of validation of no ambiguity in tasks

In this section we will describe the manual procedure of ensuring task
correctness. It is necessary to ensure tasks are unambiguously answerable
correctly, we conduct it in two phases:

- Manual review - we conduct manual review by attempting to solve a stratified
  subset of tasks, and asserting human answer match gold answers. The stratified
  sample is defined as matrix of combination of clue types and answer types.

- Evaluation and failure analysis of evaluation rollouts – we do a similar
  procedure and evaluate LLMs on a larger set of such tasks, and after conduct
  analysis where LLMs fail. This helps fixing another set of edgecases and
  dataset ambiguity. The advantage of this is primarily scale and speed – it
  takes a human expert 5~25 minutes to solve a task, whereas it takes 1-2
  minutes for a LLM on no_tools sampleable at concurrency of 100.

We do multiple rounds of this procedure until we
verify major task combinations and edge-cases are solved correctly or find
models genuinely fail reasoning.

## Evaluation procedure (per trial)

Given a task as rendered by prompt renderer, we supply the
LLM with a task as structured in the prompt, paired with a generic, not giving
any additional conventions or answers, system prompt. The model should respond
in a single structured tool call per task such as \`submit_position(x: float, y:
float, z: float)\`. Due to numeric error as well as insignificant mathematics
errors of LLMs themselves, we expect that an answer is corect to 4 significant
digits, so for an answer of \`11111.1\` we say that any answer 11110+-5 is
valid.

In CadQuery and NumPy harnesses, models additionally have a
\`bash()\` tool with an access to a (sandboxed) filesystem; and in both CadQuery
and NumPy harnesses they have up to 10 attempts to solve a task. This is so that
they have freedom of executing scripts if they need to.

For experiment-wide evaluation setting we refer to Section
3.3.

# Implementation

The code is split into two independent sections with separate documentation and
codebases - dataset generation and evaluation.

# Split between Python and Go 

For developer convenience and speed of dataset generation, we split the dataset
generation into two languages, Go and Python, with Go running most of the data
transforms (this is useful when running transforms over 2M relations in graph
involving substantial geometry computation and persistence), and a number of
Python workers doing CadQuery and other processes dependent on Python. This has
significantly contributed to iteration speeds on the dataset due to faster
iteration on the dataset generation and test suites.

By default, we run all processing in Go, with three workers
as exception:

- Program normalization – one step we do during preprocessing
  is normalization of programs for AST processing, as a defensive
  measure.

- AST extraction is using python’s AST native
  capabilities,

- CadQuery worker – CadQuery is a python library and demands
  Python.

Between Go and Python bulk data is exchanged in Parquet files
and small files are \`stdin\`/\`stdout\` JSON.

## Dataset and evaluation run viewer 

For manual review as in Section 4.9 we construct a dataset viewer allowing
visual assistance during review of datasets, having:

- A 3D viewer,

- Colored review of each clue (a reviewer can pan around and see what each clue
  narrowed down to as well as the final solution shown in 3d),

- Distribution of the dataset,

- Accept/defect buttons per task – rejections are stored and debugging/test
  cases can later be introduced.

- Viewer of evaluation rollouts – we can see reasoning and
  tool calls of the dataset.

This significantly aids in rapidly finding and
elimiating issues in the dataset – due to the volume of review this dataset
demands. The dataset viewer is implemeneted as a small static Vite
application.

## Evaluation runner 

The evaluation runner is a standard evaluation runner, except
implemented in a mix of Go and Python. Python takes a row from the dataset and
querying a LLM for a result, Golang asserts the result is correct. The split
between Go and Python is done because Golang already had certain useful
correctness-critical functions, in particular around evaluation of answer
correctness.

## Dataset generation performance considerations

We found empirically that complexity of generating a task
scales exponentially as number of steps grows.

|  |  |  |
|:---|:---|:---|
| **Run** | **Number of DFS descensions per task** | **Share of programs that yielded no task** |
| Steps 1-5 | 5,324 | 58.6% |
| Step 8 | 75,666 | 95.4% |
| Step 9 | 104,144 | 96.2% |
| Step 10 | 137,934 | 95.7% |

Table 1: Processing consumption growth on longer tasks

As such, sampling higher-step tasks becomes more ~26 times more complex than
lower-step ones. We see two ways to mitigate this: a a larger program sample so
that task scheduling has larger sample to pick from (the final dataset was
gnerated with 1500 programs) and a scheduler that assigns programs better for
long-step tasks in particular. 

# Evaluation 

We evaluate 3 LLMs on a total of 2,163 trials, as described
in Section 3.3. We find LLM success differs by harness, and not necessarily more
obviously: at no tools mode, models are 76.6% successful at \$0.53/100 trials,
when given the cadquery harness the success rates improve to 89.5% and cost
\$0.42/100 trials, and when using numpy, the cost rises to \$1.08/100 trials,
while success rates consistently remain equivalent to using no tools —
76.7%.

We conduct analysis on reasoning patterns of LLMs by
manual analysis. To save time and budget, we describe
detailed metrics only on DeepSeek-v4.1-Flash-1017, being the strongest amongst 3
models evaluated.

Aggregate success metrics per model are shown in Table
2:

|  | DeepSeek-v4.1-Flash-1017 | Hy4-flash (tencent) | MiMo-V2.6-Flash (Xiaomi) |
|:---|----|----|----|
| No tools harness | 262/309 (84.8%) | 249/309 (80.6%) | 199/309 (64.4%) |
| NumPy harness | 173/206 (84.0%) | 162/206 (78.6%) | 139/206 (67.5%) |
| CadQuery harness | 187/206 (90.8%) | 182/206 (88.3%) | 184/206 (89.3%) |

Table 2: Aggregate success metrics per model

In addition, we have evalauted NVIDIA Nemotron 3.5, but it
has shown to be unsuccessful on most tasks, and has been the most expensive in
model while being priced equally and repeatedly failed submission of the
answer.

Note that experiment-wide evaluation procedure and per-trial
evaluation were described in Section 3.3 and Section 4.10, respectively.

## Statistical analysis of the dataset

We make significant efforts towards making the dataset
balanced, as described in “4.3 Validity rules and quality gates”. We make
significant efforts towards making the dataset balanced, as described in “4.3
Validity rules and quality gates”. Our dataset has resulted to be diverse, as
described in charts – a plurality of operations are present, including rarer
operations and clues. Certain target are more frequent due to their natural
occurence – for example, vertex, edge and face entities are always present in
CAD models, and certain clue operations are more frequent due to being combined
– for example, “centroid” measures centroid of faces, edges and solids, thus
combining multiple tasks.

Figure 2b shows the distribution of target categories per
reasoning step count.

“Solid state” tasks appear only on step 1 – they are tasks to
estimate the bounding box or volume of a solid, which by definition doesn’t
transfer to higher step counts.

<!-- EMBEDDED IMAGE: media/image3.png (anchored figure, rendered above the Figure 2 caption) -->

Figure 2: Dataset statistics. (a) Share of clue operations (b) Share of target
categories per step (c) answer mening by reasoning step (d) task count by
reasoning step

Emprically, we find that sampling different types of tasks such as vertex tasks
becomes too difficult at higher step counts – the DFS search budget is exhausted
before tasks are found. There is no issue on sampling more tasks at step 10 and
above, however, we do not sample more step 9 and 10 tasks for budget concerns.

## Analysis of consistently successful tasks

## Analysis of reasoning patterns in no tools harness

Successful rollouts perform a successful world model of a 3d
model and deduce mathematics. A lot of reasoning is spent on mathematics – No
Tools mode has spent \#.#x more reasoning tokens than CadQuery, although still
\#.# less than NumPy. Models are observed recalling how cadquery works,
attempting to make a coherent 3d model in reasoning.

## Analysis of successful rollouts in \`cadquery\` harness

The models are successfully solving ~90% of tasks, and the pattern is: get all
entities of targets type, for example, centroids of all faces or lengths of
edges with their centroid and deduce which one is most relevant, then get
properties of that entity. While leading to correct answer in most cases, we
believe this is an inefficiency – why aren’t models doing it deterministically,
in a SQL-query way? We know that all of our tasks are solvable within exactly
one well-constructed cadquery/kernel operation. For example, it’s possible to
answer the question in Figure 1 by doing a CadQuery script such as “find all
edges on the top face intersecting a circular face”, in a way similar to SQL
queries; yet the models deduce it manually.

## Analysis of successful rollouts in \`numpy\` harness

It is remarkable that numpy harness is the most
expensive harness, while being by a small margin the least successful. The
investigated model is found unable and/or unwilling to use to use numpy to model
3d CAD – in fact previous, unrecorded attempts to force it to model in NumPy
have seen steeper declines in performance to ~60pp. Of its correct trials, 75.1%
use one or no NumPy call and 67.1% use none at all, while 75.8% of incorrect
trials do use the tool. Zero-tool trials are correct 93.5% of the time against
69.5% for tool-using trials, showing correlation between using NumPy to model 3d
CAD and failure.

## Analysis of failure modes

We find models are strong in mathematics and computing – including in no_tools
mode where the model has no access to kernel, and failures are concentrated in
exactly what our benchmark was attempting to elicit: entity identification and
geometry construction, with some failures in following instructions (note: we
have manually verified each instruction to be correct, reinforced by the fact
that most trajectories do get the intruction right). In particular we attribute
failures across harnesses in table \#2:

|                  |                    |                   |                       |
|:-----------------|:-------------------|-------------------|:----------------------|
|                  | **% wrong entity** | **% failed math** | **% wrong CAD logic** |
| No tools harness | 66.7% (22)         | 9.1% (3)          | 24.2% (8)             |
| NumPy harness    | 69.6% (16)         | 13.0% (3)         | 17.4% (4)             |
| CadQuery harness | 66.7% (8)          | 33.3% (4)         | 0.0% (0)              |

Table 3: Failure modes by harness, analysis of DeepSeek v4.1 failures. %wrong
entity denotes misidentification of an entity, % identifies failure to
faithfully reproduce CadQuery,

# Conclusion and Future Work

We present a dataset generation system for evaluating models on long 3D CAD
geometry reasoning, and evaluate models on it. We show that while the strongest
models are strong on solving tasks, scoring 80% pass rates, on tasks involving
10 reasoning steps, models still fail some of them.

# Discussion

While we establish there is headroom, and we observe models
definitely failing a share of tasks, only minor improvements need to be made for
the models needs to be evaluated to achieve \>95pp pass rates
(DeepSeek-v4.1-flash) – adding only 10pp points pass rates; whereas other
benchmarks such as Parametric CAD Bench v3 score
\[40-60pp\]\[citation necessary\].

Nevertheless, our dataset is large, reliable, diverse, and
readily extendable by modifying undelying software – it is our hope that

# Future work

We identify 4 areas of future work:

1.  Evaluating gains made by this dataset: we do not train a
    model or evaluate transfer of learning to answer these questions better to
    other CAD datasets. We do believe so: as geometry reasoning is taught to do
    less errors, this is plausible, but this was not demostrated.

2.  Visual reasoning: while visual reasoning evaluation
    exists, our, or similar to our approach can be readily extended to supply
    visual clue input, approximately as “the target face is higher than the face
    in the image 3”, which allows to train models on comprehension on image
    data.

3.  Semantic comprehension: our dataset is largely using
    geometric entity naming, whereas real usage may ask “what distance does the
    shaft travel?”. Datasets like QueryCAD (Kienle et al., 2024)
    have explored it, however QueryCAD is only 110 questions
    and simple QA as discussed earlier – not scaled to thousands of questions or
    complex parts.

4.  More complex and realistic CAD datasets: while datasets
    like CadEvolve and Zero-to-CAD have made the geometry more complex beyond
    previous datasets, we do not find synthetic datasets for e.g. assemblies, or
    realistic geometry, or geometry involving other entities, such as fluids,
    motors, electronics; which inevitably appear during engineering
    usage.

# References

References follow the Harvard (author–date) style, as in the CA2 manuscript.
Every entry resolves to a DOI, a proceedings page or an arXiv identifier.

Ataei, M., Askari, F., Malekshan, K.R. and Jayaraman, P.K. (2026) Zero-to-CAD:
Agentic Synthesis of Interpretable CAD Programs at Million-Scale Without Real
Data, arXiv preprint arXiv:2604.24479.

Chen, M., Xia, Y. and Mao, H. (2026) Parametric CAD Bench v3: Evaluating Agentic
Parametric CAD Authoring from Text and Engineering Drawings, arXiv preprint
arXiv:2611.02659.

Elistratov, M., Barannikov, M., Ivanov, G., Khrulkov, V., Konushin, A.,
Kuznetsov, A. and Zhemchuzhnikov, D. (2026) CADEvolve: Creating Realistic CAD
via Program Evolution, arXiv preprint arXiv:2602.16317.

Guo, Z., Yang, Z., Li, Y., Zhang, X., Gao, W., Wang, J., Li, C., Liu, X. and
Jian, P. (2026) Can LLMs See Without Pixels? Benchmarking Spatial Intelligence
from Textual Descriptions, arXiv preprint arXiv:2601.03590.

Kabisov, S., Savrasov, G., Elistratov, M., Rodriguez, A., Ignatiev, D.,
Gavrilov, N., Uzdenov, R., Boyko, A.I., Pasechnik, I., Konushin, A. and
Kuznetsov, A. (2026) CADENA: Stepwise CAD Reverse Engineering, arXiv preprint
arXiv:2608.00799.

Kienle, C., Alt, B., Katic, D., Jäkel, R. and Peters, J. (2024) QueryCAD:
Grounded Question Answering for CAD Models, arXiv preprint arXiv:2409.08704.

Ma, X., Sun, T., Chen, S., Bhalgat, Y., Gu, J., Chang, A.X., Armeni, I., Laina,
I., Peng, S. and Prisacariu, V.A. (2026) Do 3D Large Language Models Really
Understand 3D Spatial Relationships?, *International Conference on Learning
Representations (ICLR)*.

Wang, B., Zhao, X., Yu, S., Li, X., Yong, S., Yang, C., Chen, T., Du, R., He,
H., Zhao, C. and Wu, T. (2026) 3DCodeEdit: Benchmarking Instruction-Guided 3D
Program Editing, arXiv preprint arXiv:2610.38231.

Wang, J., Liang, B., Hu, C., Zhang, L., Liu, X., Zhang, M., Li, J. and Li, X.
(2026) SuCo: Sufficiency-guided Continuous Adaptive Reasoning, *International
Conference on Machine Learning (ICML)*.

Wang, T., An, K., Du, C., Yang, Z., Zhu, Y., Yang, X., Zhu, H., Wang, Z., Qian,
F., Yang, Y. and Ren, Q. (2026) MechReason: Benchmarking Multi-Image Multi-Hop
Reasoning in Mechanical Engineering, arXiv preprint arXiv:2609.16012.

Zhai, C., Cheng, X., Cheng, H., Guan, Z., Fan, M., Tang, Y., Feng, P. and Zeng,
L. (2026) ConCAD: Constraint-Aware Image-to-CAD Generation with Dual-Granularity
Rewards, arXiv preprint arXiv:2609.34494.

Zhang, H., Liu, K., Chen, M., Li, L., Yang, S., Peng, C. and Chen, H. (2026)
BenchCAD: A Comprehensive, Industry-Standard Benchmark for Programmatic CAD,
arXiv preprint arXiv:2605.10865.

[^1]:
    > brep-bench, a benchmark that measures capabilities of open-source B-rep
    > kernels: https://brepbench.org (accessed 27 November 2026).

[^2]:
    > BenchCAD 2.0 release notes, covering the reconstruction, assembly and
    > PCB-wiring tasks: https://benchcad.com/blog/benchcad-2 (accessed 27
    > November 2026).

[^3]: Target categories: This is standard terminology for CAD so we leave it not
    explained in the paper; documentation on each can be found in the dataset
    documentation or in CadQuery documentation.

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
