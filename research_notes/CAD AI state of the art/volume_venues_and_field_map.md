# AI-for-CAD: field size, growth, venues and people, 25 Aug – 25 Nov 2026

Retrieval date for every number below: **2026-11-25** (UTC), from the machine running these
queries. Primary analysis window: **2026-08-25 → 2026-11-25 inclusive** (93 days). Historical
windows are the identical 93-day spans one and two years earlier, and are labelled as
comparison only.

---

## 1. Summary (~150 words)

CAD-adjacent arXiv output in the 93-day window is **199 papers** (query below), against **109**
in the same 2025 window and **89** in 2024 — **+83 % year on year and +124 % over two years**,
i.e. roughly a 49 % annual compounding rate. A looser, independent Semantic Scholar count of
AI-matching CAD papers grows more slowly (**234 vs 193 vs 160**, +21 %), and its newest-window
retrieval is visibly thinner, so the arXiv series is the better growth estimate and the S2
series a lower bound. The surge is **not** visible at the established mechanical-CAD venues:
NeurIPS 2026's main track contains 4 CAD papers and none of its 125 workshops is CAD-dedicated,
CAD'26 has 27 papers total with 5 CAD-generation ones, and the Computer-Aided Design journal ran
35 articles with 10 AI-titled in the window.
The growth is concentrated in arXiv preprints, text-to-CAD program synthesis, agent harnesses and
a benchmark boom (29 dedicated CAD benchmarks counted 2024–Sept 2026, 16 of them Apr–Sep 2026).

---

## 2. Volume

### 2.1 Primary query (arXiv)

Exact query, submitted to `https://export.arxiv.org/api/query` with `max_results=1` and the
count read from `opensearch:totalResults`. No `cat:` restriction (all of arXiv), abstract field
only, `submittedDate` range:

```
(abs:"CAD" OR abs:"computer-aided design" OR abs:"computer aided design")
  AND submittedDate:[YYYYMMDD0000 TO YYYYMMDD2359]
```

| Period | Query | Count | Source |
|---|---|---|---|
| 2026-08-25 → 2026-11-25 | Q_arXiv above | **199** | arXiv API, retrieved 2026-11-25 15:24 UTC |
| 2025-08-25 → 2025-11-25 | Q_arXiv above | **109** | arXiv API, retrieved 2026-11-25 15:24 UTC |
| 2024-08-25 → 2024-11-25 | Q_arXiv above | **89** | arXiv API, retrieved 2026-11-25 15:24 UTC |

Derived: 199/109 = **+82.6 %** YoY; 199/89 = **+123.6 %** vs 2024; two-year CAGR
`sqrt(199/89)-1` = **+49.5 %/yr**. (Arithmetic on measured counts, not an estimate.)

**Method caveat that must travel with these three numbers:** about ten minutes after capture,
`export.arxiv.org` began returning **HTTP 429 for every subsequent request from this host** and
kept doing so for the remaining ~50 minutes of the session (both `curl` and the harness fetch
path; a third-party fetch proxy could still read arXiv pages, but it strips
`opensearch:totalResults` when rendering the Atom feed to markdown). The three counts above were
therefore captured **once, before the block**, and could not be re-confirmed. They are
reproducible in principle but were not reproduced in this session.

### 2.2 Independent cross-check (Semantic Scholar bulk search)

Same windows, S2 `paper/search/bulk`, `query="CAD"`, `fieldsOfStudy=Computer Science`, then a
local classifier over title+abstract: drop medical/dental "CAD" (coronary artery disease,
computer-aided diagnosis, dentistry) by regex, keep records matching AI vocabulary
(LLM/agent/diffusion/transformer/neural/learning/generative/benchmark/VLM/multimodal/foundation
model).

| Window | S2 records retrieved | Dropped as medical "CAD" | AI-matching CAD | Source |
|---|---|---|---|---|
| 2026-08-25 → 2026-11-25 | 631 | 195 (31 %) | **234** | S2 bulk API, 2026-11-25 |
| 2025-08-25 → 2025-11-25 | 699 | 275 (39 %) | **193** | S2 bulk API, 2026-11-25 |
| 2024-08-25 → 2024-11-25 | 712 | 265 (37 %) | **160** | S2 bulk API, 2026-11-25 |

Derived: +21 % YoY, +46 % vs 2024. Note the retrieved denominator *falls* in the newest window
(631 vs 699 vs 712), which is the signature of S2's indexing lag for Aug–Nov 2026 — so this
series **undercounts 2026** and its +21 % is a floor, not a point estimate.

Classifier sensitivity: a stricter rule requiring a CAD-specific term in the *title*
(`CAD|computer-aided design|B-rep|boundary representation`) yields **156** for the 2026 window
instead of 234. Both variants are shown so the reader can see the coding choice move the number
by ~50 %.

### 2.3 Sub-topic breakdown

arXiv's own per-topic `totalResults` could **not** be obtained (429 block, §2.1), so the
breakdown below is the S2 classifier applied to the same three windows — a different universe
from §2.1 (S2 covers journals and conference papers, not only arXiv) and with the same
newest-window lag. Counts are **multi-label** (one paper can hit several rows) over the
AI-matching CAD sets above (234 / 193 / 160).

| Sub-topic (abstract regex) | 2026W | 2025W | 2024W | Change |
|---|---|---|---|---|
| text-to-CAD / image→CAD / CAD program synthesis / "CAD generation" | 63 | 35 | 20 | **3.2×** vs 2024 |
| CAD agents / agentic / tool-use / harness | 47 | 13 | 11 | **4.3×** vs 2024 |
| B-rep, boundary representation, equivariant, GNN, isogeometric, NURBS, topology | 37 | 29 | 17 | 2.2× |
| Engineering / technical / CAD drawings | 31 | 18 | 18 | 1.7× |
| Assembly (CAD assembly, assembly generation) | 22 | 6 | 7 | 3.1× |
| Survey / review / roadmap / position / perspective | 31 | 13 | 10 | 3.1× |
| Manufacturing, machining, toolpath, CAM, DFM, inspection | 50 | 47 | 35 | 1.4× |
| Any evaluation/benchmark vocabulary (loose regex) | 181 | 122 | 88 | 2.1× |

**CAD question answering is nearly absent as a named task.** A whole-corpus S2 phrase search
(no field restriction) for `"CAD question answering" | "CAD VQA" | "CAD understanding"` returns
**1 / 1 / 3** papers in the 2026 / 2025 / 2024 windows (S2 bulk API, 2026-11-25). CAD evaluation
in this field is *execution- and artefact-based* (does the STEP file rebuild, is it watertight,
does it pass DFM), not VQA-shaped; the few VQA-flavoured papers that do exist are about
*drawings* (ArchPlanVQA on floor-plan drawings, CivilCADBench on civil drawing sets) rather than
solid models. This is the strongest single signal in the data about what the field actually
optimises.

The loose "evaluation" row is inflated by words like "evaluat*" appearing anywhere; the curated
count of papers that are *actually* a benchmark, dataset or metric contribution in the 2026
window is ~20–24 [approx — manual coding of titles, see §5].

Reading the ratios rather than the absolute counts: **agents (+330 %) and program-synthesis-style
text-to-CAD (+215 %)** are the fastest-growing sub-topics; **manufacturing applications (+43 %)**
are the slowest; geometry-native representation learning (B-rep/GNN) grows solidly but from a
small base and is the least "hyped" part of the field.

---

## 3. Venues

| Venue | When / where | AI+CAD content accepted | Count | Source |
|---|---|---|---|---|
| **NeurIPS 2026** main track | Dec 2026 | Intent2CAD (text-to-CAD supervision); StepCAD (mesh→CAD code generation); SO(3)-Equivariant Learning on CAD B-Reps; DrawingsDreamer (multi-view engineering drawings) | **4** of the main track | OpenReview API `notes/search`, 10 CAD terms × ≤100 hits = 678 unique candidates screened, 2026-11-25 |
| **NeurIPS 2026 workshops** | Dec 2026 | 125 workshops listed; **none** dedicated to CAD / mechanical design / geometry-for-manufacturing. Nearest neighbours: `PhysWorldAI`, `Robotics_World_Modeling`, `AI4ChipDesign` (EDA, not mechanical CAD), `NeuralArtifacts` | 0 | OpenReview API `groups?parent=NeurIPS.cc/2026/Workshop`, all 125 ids enumerated 2026-11-25 |
| **ECCV 2026 workshop "The Path to Manufacturing: Evolving 3D Generation to Intelligent Computer-Aided Design"** | **8 Sept 2026**, Malmömässan, Room K1 | New CAD-dedicated workshop; topics = B-rep/parametric CAD, MLLMs for CAD, program synthesis, geometric deep learning, CAD benchmarks; challenge "Render + TechDraw → STEP B-rep", 8,344 train / 927 hidden test, HF Space leaderboard | 1 new workshop, 1 challenge | [3dgen-cad-workshop.github.io](https://3dgen-cad-workshop.github.io/) |
| **SIGGRAPH Asia 2026** | 1–4 Dec 2026, Kuala Lumpur | Public accepted-paper list **not yet published** at retrieval (Ke-Sen Huang page shows only 4 conditionally accepted entries); one CAD-explicit acceptance visible: *CADKnitter* (Keio) | ≥1, list incomplete | [kesen.realtimerendering.com/siga2026Papers.htm](https://kesen.realtimerendering.com/siga2026Papers.htm); [CADKnitter](https://slg.sfc.keio.ac.jp/research/2026-siggraph-asia-cadknitter) |
| **ICCV 2025 / 2026** | ICCV 2025: Oct 2025, Honolulu. **ICCV 2026 does not exist** (ICCV is biennial, odd years) | No measured count obtained — venue-filtered S2 query returned 0 because the venue string did not match | — | [unverified — needs ICCV 2025 proceedings list] |
| **CAD'26** (23rd Intl. CAD Conference) | 6–8 July 2026, Athens (Univ. of West Attica) | 27 papers total; **5** CAD-generation-focused (LLM feature-based CAD generation; Vision-Language CAD querying; AI+generative design in footwear; sketch→3D learning; image-generative aesthetics), **9** with any AI/ML content (adds Neural VR from AI panoramas, digital-twin defect detection, NeRF-based reconstruction quality, robot digital-twin calibration) | 5 / 27 explicit, 9 / 27 any AI | [CAD'26 proceedings](https://cad-conference.net/files/CAD26/CAD26-athens.html) |
| **SPM 2026** (ACM Solid & Physical Modeling) | 6–9 July 2026, Istanbul | Proceedings published as a **Computer-Aided Design special issue** (Sept 2026 articles, e.g. art. 104085) — i.e. SPM output enters the window through the journal, not as a separate proceedings count | not counted separately | [ScienceDirect special issue](https://www.sciencedirect.com/special-issue/1089DS4WH5H); [solidmodeling.org](http://solidmodeling.org/spm-conferences) |
| **Computer-Aided Design** (Elsevier journal) | window | 35 articles total; **10** AI-titled, e.g. LLM4CAD-DSL (2026-11-14), KDH-CAD (09-15), ChamferCAD two-stage B-rep learning (11-10), TopoGNN B-rep graph learning (09-18), ArchiClip (08-31), Transformer pcurve construction (09-16), GLUE generative system design (10-17), neural toolpath planning (11-17) | 10 / 35 | OpenAlex, ISSN 0010-4485, 2026-11-25 |
| **IEEE TVCG** | window | 189 articles; 32 AI-titled, but essentially **none mechanical-CAD** (graphics, VR/XR, HCI, visualisation). CAD+AI is not a TVCG topic | ~0 / 189 | OpenAlex, ISSN 1077-2626 |
| **JCISE** (ASME J. Comput. Inf. Sci. Eng.) | window | 11 articles; **7** AI-titled (LLM standards navigation, GPT tradespace analysis, PI-GNN selective assembly, physics-informed ML I & II, agent-network mission assurance) | 7 / 11 | OpenAlex, ISSN 1530-9827 |
| **ICCAD 2026** (EDA "CAD") | 8–12 Nov 2026, San Jose | Record submissions ("more than doubled since 2020"); agentic-EDA is the organising theme | n/a — different field | [ICCAD 2026 program PDF](https://confcats-event-sessions.s3.us-east-1.amazonaws.com/iccad26/uploads/ICCAD_2026_Program_v19.pdf) |
| **IEEE CG&A special issue "Intelligent CAD in the Age of AI"** | 2026, issue 3 | Guest editorial + at least one survey ("A Survey on Generative AI for 3-D CAD in Engineering") | 1 special issue | [editorial](https://www.computer.org/csdl/magazine/cg/2026/03/11535932/2gPLgkITpU4) |

**Structural read.** The venues that own mechanical CAD are *small*: CAD'26 is a 27-paper
single-track conference, SPM feeds one journal issue, and NeurIPS' main track takes 4 CAD papers.
A +80 % jump in arXiv postings therefore cannot be coming from these venues' acceptance
decisions — it is preprints, and the publication pipeline behind them is thinner than the
posting rate implies. Conversely, **the one genuinely new piece of venue infrastructure in the
window is a workshop** (ECCV 2026, Sept 8 2026), not a conference or a track at NeurIPS.

---

## 4. People and labs

### 4.1 Institutions (measured)

OpenAlex `group_by=authorships.institutions.lineage` over works in the window whose title or
abstract matches `("text-to-CAD" | "CAD generation" | "B-rep")` — **110 works** matched
(OpenAlex coverage of the window is partial for Nov 2026):

| Institution | Matching works |
|---|---|
| Chinese Academy of Sciences (incl. UCAS) | 5 (+3 UCAS) |
| Beihang University | 4 |
| Northwestern Polytechnical University | 3 |
| Sichuan University | 3 |
| Zhejiang University | 3 |
| Beijing Institute of Technology | 2 |
| USTC | 2 |
| Chongqing University | 2 |
| King Fahd Univ. of Petroleum & Minerals | 2 |
| National University of Singapore | 2 |
| Nanyang Technological University | 2 |

**Chinese engineering universities dominate by count** (CAS/Beihang/NWPU/Sichuan/Zhejiang/BIT/
USTC/Chongqing). This matches the CAD-native, B-rep-and-feature-recognition tradition of those
groups rather than the vision-lab tradition. Caveat: OpenAlex institution attribution for arXiv
preprints is incomplete, so absence is not evidence of absence.

### 4.2 Recurring authors (measured, title+abstract level)

Semantic Scholar authors appearing ≥3 times in the 2026 window's AI-matching CAD set:

| Cluster | Names (papers in window) | Read |
|---|---|---|
| Design-ML academic | **Namwoo Kang** (3) | KAIST-style design/ML lab; the only single PI with 3 window papers [affiliation unverified in S2 record] |
| Russian CAD-reconstruction group | **Gennadiy Savrasov, Soslan Kabisov, A. Konushin, Andrey Kuznetsov, Dmitrii Zhemchuzhnikov** (3 each) + O. Pavlov, Nikita Gavrilov | Co-authors on *CADMAGEDDON: High-Fidelity CAD Reconstruction with Local Inference* (arXiv 2611.22563) and related CAD-reconstruction work; S2 returns **empty affiliation fields** for all of them — industrial vs academic [unverified] |
| Chinese CAD-generation group(s) | **Rui Wang, Wen-Jie Feng, Qi-Yu Kang** (3 each); Hao-Xuan Song, Bing-Chen Yang (2) | Likely one lab publishing a paper family (generation + B-rep) in the window [affiliation unverified] |

### 4.3 Industrial and vendor presence (evidence-backed)

| Actor | Evidence in the window |
|---|---|
| **gNucleus AI** | Publishes *Parametric CAD Bench v3* (100 tasks: 30 text→CAD, 30 create-and-edit, …) with `cadbench.ai`, a Hugging Face dataset hub and a `freecad-validator` scorer on GitHub (arXiv comments, Nov 2026) |
| **Harbor Framework** | Hosts the CAD-Bench v3 dataset/leaderboard hub (`hub.harborframework.com`) |
| **CADDi** (JP, manufacturing AI) | Co-organiser/sponsor of the ECCV 2026 CAD workshop; first international-conference posters, per company tech blog (2026-09-18) |
| **OpenAI / Anthropic** | Frontier-model CAD scores now appear in launches: *"OpenAI reported 95.9 % on BenchCAD for GPT-6 Astra on September 3, 2026"*, self-reported and **not re-graded** by the benchmark authors [commentary source, see §7] |
| Legacy CAD vendors | No vendor paper identified in the window's arXiv/S2 sets by title. Absence of evidence only — vendor labs publish at CAD'26/SPM/SIGGRAPH rather than arXiv |

New collaborations: none verifiable from the metadata I collected. The visible pattern is
*co-authorship inside single labs* (7-author CAD-reconstruction cluster) plus *vendor–benchmark*
pairings (gNucleus + Harbor), not cross-institution consortia. [gap]

---

## 5. Surveys, position papers, benchmarks, leaderboards

### 5.1 Surveys / position / roadmap (window, titles verified in listings)

- *Artificial Intelligence for Engineering-Grade Parametric CAD: A Critical Review of
  Representations, Large Language Models, and Agentic Design Systems* — the most directly
  on-topic critical review of the window.
- *Foundation models in reverse engineering, CAD reconstruction and additive manufacturing: A
  systematic review.*
- *A Systematic Review on Generative Design for Manufacturability.*
- *Evaluating generative AI for dimensionally correct and manufacturable CAD models.*
- Critique/position-flavoured: *Done Is Not Correct: Measuring Silent Failures and
  Self-Verification Calibration When LLM Agents Take CAD Actions*; *Can It Actually Work?
  Synthesizing Functional CAD Mechanisms*; *Hard-CAD: Contract-based diagnostics for generated
  CAD geometry*; *Bookkeeping Is Not Judgement: EJBench…*; *EngiWorld: What Can Frontier Agents
  Deliver in Professional Engineering Environments?*
- Outside arXiv: IEEE CG&A special issue *Intelligent CAD in the Age of AI* (2026 no. 3) with
  guest editorial and *A Survey on Generative AI for 3-D CAD in Engineering*.

### 5.2 Benchmarks and leaderboards

Named CAD benchmarks/datasets with papers in the window: **CADWorld** (computer-use, long-horizon),
**RealCADBench**, **Parametric CAD Bench v3**, **Blueprint2CAD** (drawing→CAD render
correspondence), **IndustrialCAD-1400**, **CivilCADBench**, **ArchPlanVQA**, **DrawScore**,
**PhysicsBench** (unified leaderboard for engineering design/simulation), **Hard-CAD**,
**CNCGEN**, **LM6-CastBench**, **LMBuild**, **MKA**, and "a multimodal benchmark for editable
constraint-preserving history-based CAD modelling". ~20–24 papers [approx — manual title coding].

Aggregate benchmark activity, from a secondary commentary compilation (see §7 caveat):

| Claim | Figure |
|---|---|
| Dedicated CAD benchmarks, 2024 → 27 Sept 2026 | **29** (27 academic, 2 vendor-run) |
| …with verified peer review | **5** (Text2CAD, CADPrompt, CADReview, TriView2CAD, VideoCAD) |
| Release cadence | ~12 in 2024–2025; **16 between April and September 2026**, 6 of them in May |
| Adjacent (drawings, AEC/BIM, structural, general agents) | 12, of which 1 peer-reviewed |
| Capability gap | CADWorld: best computer-use agent **17.5 %** vs human expert **87.0 %** |
| Representation dominance | CadQuery is the dominant program representation |

New leaderboard infrastructure: the ECCV 2026 challenge HF Space (private scoring, public
leaderboard) and `cadbench.ai`. Both are 2026 additions.

---

## 6. Theme mix (with counts)

Partition of the 2026-window AI-matching CAD set (n = 234), by manual coding of titles plus the
regex tallies in §2.3. **These shares are [approx]** — a hand-coded partition of a
machine-retrieved set, not a measured classification:

| Theme | Share | n (of 234) | Evidence |
|---|---|---|---|
| **LLM / code generation** (text→CAD program, image/point/mesh→CAD, DSLs, CadQuery/FreeCAD scripting, editing) | **~45 %** | ~105 | 63 text-to-CAD-family hits; ~35 distinct *-CAD generation/reconstruction papers in the title list (ExpConCAD, PrimitiveCAD, GraphCAD, GOPR-CAD, CIT-CAD, IterCAD, ReliCAD, ConCAD, UniFuse-CAD, CAD-WAM, PhyCAD, DeciCAD, CADFather, CADForge, CADRec, CADMAGEDDON, VGGT-CAD, LLM4CAD-DSL, …) |
| **Agents & tool use** (overlaps the row above; counted here as agent-specific) | **~20 %** | ~47 | CADWorld, CADFather, AgenticCADedit, Design-to-Plan, MillBill, DeciCAD, "Agent Harness", "AI agents can redesign engineering parts with >1000 CAD parameters" |
| **Geometry-native learning** (B-rep GNNs, equivariance, neural implicit/parametric surfaces, meshing) | **~16 %** | ~37 | SO(3)-Equivariant B-Reps (NeurIPS 2026), BRepA, BRepDSN, UniBRep, TopoGNN, ChamferCAD, "Learn the Solid, Not the File", CANTO |
| **Evaluation / benchmarks / audits** | **~9 %** | ~21 | §5.2 list |
| **Applications** (manufacturing/CAM/toolpath, assembly planning, inspection, AEC/floor plans, drawings, education) | **~20 %** | ~47 | 50 manufacturing hits, 31 drawing hits, 22 assembly hits |
| **Surveys / position** | **~5 %** | ~12 | §5.1 |

Rows overlap (an agent paper is also a code-generation paper), so they sum above 100 %; the
"LLM/code-gen + agents" bloc is roughly **half** the field, geometry-native learning about
**one sixth**, and evaluation a fast-growing but still small **tenth**. Notably *absent*:
QA/VQA-style CAD evaluation (1 paper in the window corpus, §2.3).

Direction of travel vs 2024 (from §2.3 regex counts): agents ×4.3, text-to-CAD ×3.2, assembly
×3.1, surveys ×3.1, B-rep ×2.2, manufacturing ×1.4. The mix is **shifting away from
geometry-native work toward LLM-shaped work**, because the LLM rows are growing twice as fast.

---

## 7. Caveats about measurement

1. **"CAD" is a four-way homonym.** Measured impact in this window: of 631 Semantic Scholar CS
   records matching "CAD", **195 (31 %) were medical** (coronary artery disease,
   computer-aided diagnosis/detection, CAD/CAM dentistry). In OpenAlex's 801 title+abstract
   matches for "computer-aided design", the top two sources were *European Heart Journal* (266)
   and *Circulation* (161). Third homonym: **EDA** ("ICCAD", "IEEE Trans. CAD of ICs"), which had
   record submissions in Nov 2026 — a completely different field that inflates any naive "CAD
   papers" count. Fourth: **USD/CAD** appears in the retrieved set as an exchange-rate paper.
   Every count here is therefore either abstract-term-matched on the mechanical sense or
   explicitly filtered; unfiltered "CAD" numbers are meaningless.
2. **arXiv block.** `export.arxiv.org` returned HTTP 429 from 2026-11-25 ~15:35 UTC onward for
   ~50 min, for both `curl` and the harness fetch path. The three headline counts were captured
   before the block and were **not** re-confirmed. Per-topic arXiv counts were therefore
   unobtainable, and §2.3 substitutes a Semantic Scholar classification — a different universe.
3. **S2 indexing lag biases 2026 down.** The retrieved denominator shrinks in the newest window
   (631 vs 699 vs 712), so the S2 growth figure (+21 %) is a **floor**; the arXiv figure (+83 %)
   is the better estimate of the preprint posting rate.
4. **Classifier sensitivity.** Requiring a CAD term in the *title* gives 156 instead of 234 for
   the 2026 window — a ~33 % swing from one coding decision. Treat all S2-derived counts as
   ±1/3.
5. **Window vs announcement.** arXiv `submittedDate` is submission, not announcement; papers
   submitted 24–25 Nov may still be announced in December. Boundary effect is ~2 days of ~93.
6. **Conference coverage is partial by construction.** NeurIPS 2026 was screened via
   relevance-ranked OpenReview search over 10 CAD terms (678 unique candidates), which misses
   papers that never write "CAD"/"B-rep" in the title. SIGGRAPH Asia 2026's accepted list was
   not public at retrieval. ICCV 2026 does not exist (biennial odd-year); ICCV 2025 fell outside
   the window and no count was obtained.
7. **OpenAlex attribution gaps.** Institution counts (§4.1) cover 110 of ~234 window papers;
   missing affiliations are common for preprints, and multi-affiliation papers are attributed by
   lineage.
8. **The benchmark-cadence figures in §5.2 are secondary and non-peer-reviewed** — a
   compilation published by CDFAM and, per its own disclosure, generated by an LLM from web
   research in Sept 2026, explicitly "not a thorough academic review". Its per-benchmark facts
   should be re-checked against primary sources before reuse; its *direction* (acceleration in
   2026) is corroborated by the independent paper counts in §5.2.
9. **No saturation proof.** The evidence for "too many near-identical text-to-CAD papers" is
   distributional, not statistical: ~35 distinct papers in one 93-day window whose titles are
   `<Method>-CAD: <verb> CAD from <modality>`, plus 29 competing benchmarks in 29 months with 5
   peer-reviewed. I did not run a near-duplicate/similarity analysis, so "duplication" here means
   *naming and framing convergence*, not measured textual overlap. [gap]

---

## 8. Sources

**Primary APIs (queried 2026-11-25)**
- arXiv API — `https://export.arxiv.org/api/query` (counts in §2.1; 429 after 15:35 UTC)
- Semantic Scholar Graph API — `https://api.semanticscholar.org/graph/v1/paper/search/bulk`
  (`query="CAD"`, `fieldsOfStudy=Computer Science`, `publicationDateOrYear=<window>`,
  `fields=title,abstract,authors,venue,publicationDate`, `limit=1000`)
- OpenAlex — `https://api.openalex.org/works` (`from_publication_date`, `to_publication_date`,
  `title_and_abstract.search`, `group_by=authorships.institutions.lineage`,
  `primary_location.source.issn`)
- OpenReview API v2 — `https://api2.openreview.net/notes/search?group=NeurIPS.cc/2026/Conference`,
  `https://api2.openreview.net/groups?parent=NeurIPS.cc/2026/Workshop`
- Hugging Face papers API — `https://huggingface.co/api/papers/search` (used for cross-checks and
  arXiv-id resolution)

**Venue and field documents**
- ECCV 2026 workshop, *The Path to Manufacturing* — https://3dgen-cad-workshop.github.io/
  (schedule 8 Sept 2026; challenge due 14 Aug 2026; HF Space leaderboard)
- CAD'26 proceedings, Athens, 6–8 July 2026 — https://cad-conference.net/files/CAD26/CAD26-athens.html
- SPM 2026 — https://spmconf2026.github.io ; CAD special issue
  https://www.sciencedirect.com/special-issue/1089DS4WH5H ; http://solidmodeling.org/spm-conferences
- SIGGRAPH Asia 2026 paper list — https://kesen.realtimerendering.com/siga2026Papers.htm ;
  https://asia.siggraph.org/2026/submissions/technical-papers/ ; CADKnitter
  https://slg.sfc.keio.ac.jp/research/2026-siggraph-asia-cadknitter
- ICCAD 2026 program — https://confcats-event-sessions.s3.us-east-1.amazonaws.com/iccad26/uploads/ICCAD_2026_Program_v19.pdf
- IEEE CG&A, *Intelligent CAD in the Age of AI* —
  https://www.computer.org/csdl/magazine/cg/2026/03/11535932/2gPLgkITpU4 and survey
  https://www.computer.org/csdl/magazine/cg/2026/03/11397452/2e9R0ceuB68
- CDFAM, *AI to CAD Benchmarks 2026* — https://cdfam.com/ai-to-cad-benchmarks-2026
  (secondary, non-peer-reviewed, LLM-compiled, Sept 2026)
- CADDi ECCV 2026 workshop report — https://caddi.tech/2026/09/18/162220

**Reproduction notes.** The arXiv query string, the S2 `query`/filters and the OpenAlex filters
are all given verbatim above; re-running them will not return identical counts because all three
indexes are live, and S2's newest-window coverage in particular will keep rising as Aug–Nov 2026
papers are ingested. Re-run before quoting.
