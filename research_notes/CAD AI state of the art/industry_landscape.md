# Commercial and open-source AI-in-CAD landscape, 25 Aug – 25 Nov 2026

Scope note: every entry below is dated inside the window unless it sits in the
**Background (pre-window)** block. "Shipped" means a customer can use it today
(purchase, subscription, download, or gated preview/early-access programme).
"Announced" means a stated intention or forward-looking plan, including
vendor text explicitly disclaiming delivery. "Demo" means shown but not
obtainable. Where a vendor's own availability statements conflict, both are
recorded.

---

## 1. Summary (~150 words)

The window's centre of gravity was agentic orchestration, not better geometry
models. Autodesk made Assistant generally available in Fusion and shipped three
MCP servers plus a metered Flex-token allowance, while keeping AutoTimeline a
gated tech preview. Dassault shipped SOLIDWORKS 2027 SP0 (20 Nov) with AI
prompt/image/drawing-to-geometry and BREP-to-parametric conversion; Siemens
shipped agentic design-to-additive workflows with AGIBOT; Trimble moved SketchUp
AI onto Trimble Credits. Startups shipped working agents: Backflip
(drawings/photos to CAD), WOGO's Hacadly, Navier's Prism, Zoo's incremental
releases. The largest event was financial: Schneider Electric's $22.6bn
agreement to buy PTC. Independent evidence stayed sober: CAD Bench V3's best
system scored 61.0 overall, with text-only creation near 51 and create-and-edit
near 40. Open weights remained small, low-adoption research artefacts, not a
frontier CAD model. No CAD-AI startup round was confirmed in the window; the
category's notable cheques were written in 2024–25.

---

## 2. Timeline

Legend: **shipped** = usable now, including paid/gated preview; **announced** =
stated plan or forward-looking; **demo** = shown only. Vendor claims are marked
as such and are not independent evaluations.

| Date (2026) | Company | Product / feature | What it does | Status | Source |
|---|---|---|---|---|---|
| 09-08 | gnucleus.ai (independent) | Parametric CAD Bench V2 | Corrected 100-task FreeCAD 1.1 benchmark; isolated held-out grader assets; 10 new frontier runs | shipped | [cadbench.ai/news/cad-bench-v2](https://cadbench.ai/cad-bench/news/cad-bench-v2) |
| 09-15 – 09-17 | Autodesk | Autodesk University 2026, Las Vegas | Venue for the AI announcements below | shipped (event) | [conferences.autodesk.com](https://conferences.autodesk.com/flow/autodesk/au2026/web) |
| 09-15 – 09-17 | Autodesk | Autodesk Assistant GA in Fusion; live in Inventor, Moldflow, Vault | Natural-language design/manufacturing actions inside products | shipped (GA) | [Fusion blog, 01 Oct](https://www.autodesk.com/products/fusion-360/blog/changes-to-autodesk-assistant-in-autodesk-fusion-beginning-october-6th/) |
| 09-15 – 09-17 | Autodesk | "Project Intelligence" / standalone agent-first Assistant | Cross-product agent that can spawn agents and generate its own UI | demo / announced (launch stated for 2027) | [Develop3D, 05 Nov](https://develop3d.com/ai/autodesks-most-ambitious-ai-play-yet/) |
| 09-16 | Autodesk | Fusion AI wave: AutoTimeline, AutoAssemble, conversational configurations, AI CAM, Find Similar, duplicate-prevention | Feature-history reconstruction, assembly mates, config logic, toolpaths, part reuse | announced, explicitly forward-looking ("currently in development") | [Fusion blog, 16 Sep](https://www.autodesk.com/products/fusion-360/blog/ai-powered-workflows-coming-to-autodesk-fusion/) |
| 09-17 | Backflip | 2D engineering drawings and phone photos → editable 3D CAD | Image/drawing-to-CAD conversion | shipped | [BusinessWire, 17 Sep](https://www.businesswire.com/news/home/20260917989621/en/Backflip-AI-Converts-2D-Engineering-Drawings-and-Photos-into-3D-CAD-Continuing-the-Path-to-Digitize-the-World) |
| 09-21 | gnucleus.ai | Parametric CAD Bench V3 | 100 FreeCAD tasks: 30 create-from-text, 30 create-and-edit, 40 from engineering drawings; stricter scorer, runtime isolation | shipped | [cadbench.ai/news/cad-bench-v3](https://cadbench.ai/cad-bench/news/cad-bench-v3) |
| 09-24 | gnucleus.ai | CAD Bench V3 leaderboard results | Claude Opus 5.5 + Claude Code: 61.03 overall; 50.87 create, 39.69 create+edit, 84.66 image-to-CAD | shipped (independent eval) | [cadbench.ai/news/cad-bench-v3-opus-5-5](https://cadbench.ai/cad-bench/news/cad-bench-v3-opus-5-5) |
| 10-01 (effective 10-06) | Autodesk | Assistant usage metering: monthly Flex tokens (beta) | Personal 10/month, Commercial 20/month, Students 10, Trial 10; non-AI help does not consume | shipped (beta) | [Fusion blog, 01 Oct](https://www.autodesk.com/products/fusion-360/blog/changes-to-autodesk-assistant-in-autodesk-fusion-beginning-october-6th/) |
| 10-01 (effective 10-06) | Autodesk | Three Fusion MCP servers | Fusion MCP (local modelling), Fusion Data MCP (remote data), Fusion Compute MCP (cloud sessions for agents) | shipped | same Fusion blog |
| 10-04/05 | Schneider Electric → PTC | Definitive agreement to acquire PTC | $205/share cash; ~$22.6bn equity, ~$23.7bn EV; 42.3% premium | announced (pending) | [PTC release](https://www.ptc.com/en/news/2026/schneider-electric-to-acquire-ptc); [Reuters](https://www.reuters.com/business/frances-schneider-electric-nears-20-billion-deal-buy-us-software-group-ptc-ft-2026-10-04/) |
| 10-04 | Bentley Systems | VHB case study on OpenSite+ | Civil site design with AI copilot, automated drawings, layout optimisation | shipped (customer case study) | [construction-property.com, 04 Oct](https://construction-property.com/vhb-embraces-bentley-opensite-to-redefine-civil-site-design/) |
| 10-15 | Dassault Systèmes | SOLIDWORKS 2027 launch broadcast | Launch event for 2027 release; production release not yet available | announced | [live.solidworks.com](https://live.solidworks.com/demand/whats-new-solidworks-2027) |
| 10-19 | Siemens | Target of 70–80% factory automation with AI (from 30–40%) | Corporate automation target, not a CAD feature | announced (executive statement) | [Reuters, 19 Oct](https://www.reuters.com/business/siemens-targets-up-80-factory-automation-with-ai-board-member-says-2026-10-19/) |
| 10-22 | Autodesk | AutoTimeline Tech Preview in Fusion | AI feature recognition rebuilds an editable parametric timeline from history-less B-Rep; candidates are re-executed and geometry-checked | shipped (tech preview; "all Fusion Design Extension users") | [Fusion October update](https://www.autodesk.com/products/fusion-360/blog/october-2026-major-product-update-whats-new/) |
| 10-28 | Huaitian Software (华天软件) | CrownCAD 2027 | Cloud 3D CAD release with AI+CAD theme; prior CAiD agent, natural-language design, AI-assisted secondary development | shipped (launch event; availability per vendor, not independently checked) | [hoteamsoft.com](https://www.hoteamsoft.com/news-2109); [ithome](https://www.ithome.com/1/019/199.htm) |
| 11-02 | Autodesk Research | AutoTimeline technical blog | Model predicts feature type + faces + order; multiple candidates; geometric validation gate; "not recovering history, proposing a plausible one" | shipped (same preview; see conflict note) | [research.autodesk.com](https://www.research.autodesk.com/blog/rebuilding-design-history-with-autotimeline/) |
| 11-02 | gnucleus.ai | CAD Bench V3 arXiv paper | Methodology + 24 Sep results for 13 model-agent systems | shipped | [cadbench.ai/news/cad-bench-v3-paper](https://cadbench.ai/cad-bench/news/cad-bench-v3-paper) |
| 11-03 | OpenAI | "Accelerating engineering for the physical world" | GPT-6/Astra designed enclosure, PCB, UI and firmware for a Codex device; contract manufacturer built prototypes; several review rounds still needed | demo / internal case study | [openai.com](https://openai.com/index/accelerating-engineering-for-the-physical-world/) |
| 11-03 | OpenAI | BenchCAD 2.0 internal result | Newer internal model 0.875 average vs 0.594 for GPT-6 Astra at max reasoning (vendor-internal, not reproducible) | announced (internal benchmark) | same OpenAI post |
| 11-03 | OpenAI + Chip Ganassi Racing / Mazda | Scan-to-CAD and aero/crash simulation collaborations | 3D scans → editable CAD + 2D drawings; Mazda drag-shape exploration | announced (research collaboration) | same OpenAI post |
| 11-03 | Navier AI | Prism desktop app | Agent-driven CAD on Open CASCADE, 12 open-source solver families, in-house GPU FEA (Ferro), report generation; macOS/Windows/Linux | shipped ("free to try") | [navier.ai blog](https://www.navier.ai/blog/2026-11-03-introducing-prism) |
| 11-04 | PTC | Q4/FY26 results | ARR $2,508m (+8% as reported, +9.7% cc, excluding divested Kepware/ThingWorx); revenue $673m (−25%, divestiture-driven). Note: the same release also cites +1% as-reported ARR growth on a total basis | shipped (financial) | [PTC release](https://www.ptc.com/en/news/2026/earnings-results-q4-fy26) |
| 11-05 | WOGO | Hacadly AI Agent | Agent for drawing→STEP and history-less STEP→editable features; add-in to customer CAD; on-device or customer-managed cloud LLM | shipped (available 05 Nov; price on request) | [wogo.ai release](https://www.wogo.ai/en/release/hacadly-ai-agent-launch/) |
| 11-05 | Autodesk | Informed Design for Fusion open beta | Publish Fusion-designed configurable products into Revit/BIM (RFA export) | shipped (open beta) | [Fusion blog](https://www.autodesk.com/products/fusion-360/blog/informed-design-for-fusion-open-beta/) |
| 11-09 | Trimble | SketchUp AI credits become Trimble Credits | Billing/entitlement change for SketchUp AI usage | shipped (pricing change) | [help.sketchup.com](https://help.sketchup.com/en/ai-features) |
| 11-10 → 11-23 | Zoo | Zoo Design Studio 1.5.x releases (v1.5.6 18 Nov, v1.5.7 23 Nov) | Incremental CAD app releases; no new model launch in window | shipped | [zoo.dev/design-studio](https://zoo.dev/design-studio); [download/changelog](https://zoo.dev/design-studio/download) |
| 11-12 | AI-for-CAD (research) | CAD-WAM open-weights model | Qwen2-based CAD action/state "world model" for text-to-CAD; 1.79B params, MIT | shipped (downloadable) | [HF model](https://huggingface.co/AI-for-CAD/CAD-WAM) |
| 11-17 | Siemens + AGIBOT | Agentic AI + additive manufacturing workflow | Prompt-based design adaptation → virtual validation → manufacturing prep, demonstrated on a humanoid-robot gripper; shown at Formnext 2026 | announced / demo | [Siemens press release](https://press.siemens.com/global/en/pressrelease/siemens-combines-industrial-ai-and-additive-manufacturing-adaptive-product-development) |
| 11-19 | Autodesk | New Fusion plans: Starter, Standard, Professional, Enterprise | AI capacity included in every plan; effective 28 Jan 2027 | announced | [Fusion blog](https://www.autodesk.com/products/fusion-360/blog/introducing-new-autodesk-fusion-plans-what-you-need-to-know/) |
| 11-20 | Dassault Systèmes | SOLIDWORKS 2027 SP0 | First production release; AI prompt/image/legacy-drawing→geometry, BREP→parametric conversion, natural-language macros, automated assembly instructions | shipped | [SOLIDWORKS technical alerts](https://www.solidworks.com/sw/support/customerbulletins.html); [release notes](https://files.solidworks.com/Supportfiles/Release_Notes/2027/English/relnotes.htm) |
| 11-24 | Autodesk | Q3 FY27 results | Revenue $2.16bn (+17%); cites a consultancy pilot with >90% less drawing-generation time, ≥50% net savings after QA | shipped (financial); claim is vendor-reported | [ADSK News](https://adsknews.autodesk.com/en/news/5-things-to-know-autodesk-q3fy27-results/) |

### Background (pre-window, labelled)

These explain the state of play but are not evidence of in-window delivery.

- **2025-10-22** — Siemens Designcenter Solid Edge 2026: Magnetic Snap Assembly,
  AI automatic drawings (70–80% complete), Design Copilot (support chatbot
  only). ([Siemens](https://news.siemens.com/en-us/siemens-designcenter-solid-edge-2026/);
  [Engineering.com, 24 Jun 2026](https://www.engineering.com/the-3-ai-features-in-designcenter-solid-edge/))
- **2026-02-05** — Zoo Zookeeper conversational CAD agent, producing editable
  B-Rep with feature tree. ([Zoo](https://zoo.dev/blog/announcing-zookeeper))
- **2026-02-xx** — Dassault unveils LEO agentic companion (beyond AURA) at
  3DEXPERIENCE World 2026, Houston. ([Develop3D](https://develop3d.com/cad/new-solidworks-ai-agents-added-at-3dexperience-world/))
- **2026-03-11** — Synopsys launches Ansys 2026 R1, including Ansys GeomAI and
  agentic simulation features. ([Synopsys IR](https://investor.synopsys.com/news/news-details/2026/Synopsys-Launches-Ansys-2026-R1-to-Re-Engineer-Engineering-with-Joint-Solutions-and-AI-Powered-Products/default.aspx))
- **2026-07-14** — PTC launches Onshape Labs early access; FeatureScript MCP
  server announced 13 Aug 2026. ([PTC](https://www.ptc.com/en/news/2026/onshapelabs);
  [productflo, 13 Aug](https://productflo.io/ai-tools/onshape-featurescript-mcp-server-ptc))
- **2025-12-19 / 2025-10-31 / 2025-05-16** — Backflip $30M Series A; Adam
  $4.1M seed; MecAgent $3M seed. All pre-window.
- **2026-05-28** — Autodesk agreement to acquire MaintainX (closed in Q3 FY27,
  contributing ~$33m revenue). ([ADSK News](https://adsknews.autodesk.com/en/news/autodesk-to-acquire-maintainx-advancing-unified-platform-in-operations/))
- **2026-06-12** — US Commerce Department directed Anthropic to suspend foreign
  access to Fable 5 / Mythos 5; the precedent for AI-model export control, but
  not a CAD-specific rule. ([CSA note](https://labs.cloudsecurityalliance.org/research/csa-research-note-ai-model-export-controls-20260618-csa-styl/))

### Conflict / uncertainty notes

- **AutoTimeline availability**: the 22 Oct product update says "Tech Preview
  available to all Fusion Design Extension users"; the 3 Nov research blog says
  "currently available to members of the Autodesk Fusion Insider Program, and
  will be available to the general public soon." Both are recorded; the
  discrepancy is unresolved.
- **Dassault LEO date**: reseller pages describe LEO as "unveiled at
  3DEXPERIENCE World 2026" (February), i.e. pre-window; the 2027 release is when
  it reaches SOLIDWORKS 2027 users. Do not date LEO to this window.
- **Ansys**: the 2026 R1 AI release is March 2026, outside the window. No
  in-window Ansys CAD announcement was found.
- **Hexagon**: ProPlanAI / Hexagon Copilot pages are live but no in-window dated
  launch was found; the 75% programming-time claim dates to 2024.
- **Bentley Yii 2026**: awards were announced in Singapore in November 2026, but
  the exact date could not be confirmed from a primary page. [unverified date]

---

## 3. Funding / M&A

| Date (2026) | Acquirer / investor | Target | Amount | Structure | Status | Source |
|---|---|---|---|---|---|---|
| 10-04 agreed, 10-05 announced | Schneider Electric | PTC (Nasdaq: PTC) | ~$22.6bn equity; ~$23.7bn EV; $205/share | All cash; 42.3% premium to last close; board-approved | Announced, pending regulatory/ shareholder approval | [PTC](https://www.ptc.com/en/news/2026/schneider-electric-to-acquire-ptc); [WSJ](https://www.wsj.com/business/deals/schneider-electric-to-buy-software-maker-ptc-for-22-6-billion-7a23a60c); [Reuters](https://www.reuters.com/business/frances-schneider-electric-nears-20-billion-deal-buy-us-software-group-ptc-ft-2026-10-04/) |
| Q3 FY27 (quarter ended 10-31) | Autodesk | MaintainX (announced 28 May 2026) | Not disclosed in the Q3 note; ~$33m revenue in first quarter | Acquisition, closed | Closed | [ADSK News, 24 Nov](https://adsknews.autodesk.com/en/news/5-things-to-know-autodesk-q3fy27-results/) |

**No CAD-AI startup funding round was confirmed inside the window.** The
recurring names in the category raised earlier: Zoo ($30M early-stage VC,
21 Feb 2025 per PitchBook), Adam ($4.1M seed, 31 Oct 2025), Backflip ($30M
Series A, 19 Dec 2024), MecAgent ($3M, 16 May 2025). Aggregator pages disagree
on Zoo totals ($5M / $10.12M / $35.5M); treat all three as unreliable.

Adjacent but relevant: Schneider also has a pending acquisition of Cognite
(industrial data/AI), which together with PTC it expects to take software and
services to ~24% of combined group revenue. ([MDM](https://www.naw.org/mdm/news/schneider-electric-to-acquire-ptc-in-22-6b-industrial-software-deal/))

---

## 4. Open weights / open source

Searched with `hf models list --search` / `hf datasets list --search` and sorted
by creation date. What is actually downloadable in-window:

| Date (2026) | Repo | Type | Params | Licence | Claim / content | Downloads at 25 Nov |
|---|---|---|---|---|---|---|
| 11-12 | [AI-for-CAD/CAD-WAM](https://huggingface.co/AI-for-CAD/CAD-WAM) | Model (Qwen2 custom arch, `Qwen2ForCADActionState`) | 1.79B (safetensors total 1,788,516,352) | MIT | Text-to-CAD "world model" with geometric state embedding and state-prediction head; custom code included | 144 |
| 11-09 | [BRR1154/SLM-CadCamCfd-Expert-1.5B](https://huggingface.co/BRR1154/SLM-CadCamCfd-Expert-1.5B) | Model (Qwen2.5-Coder-1.5B fine-tune) | 1.5B | Apache-2.0 | Small language model for CAD/CAM/CFD engineering text; no CAD-kernel execution | 615 |
| 11-08 | [episod/berkelium-qwen3-32b-cadquery-p300](https://huggingface.co/episod/berkelium-qwen3-32b-cadquery-p300) | Model (Qwen3-32B fine-tune) | 32B | `other` (custom) | CadQuery text-to-CAD fine-tune | 0 |
| 11-02 | [0xrushi/Llama-3-8B-Open-CAD-Tokenizer-lora](https://huggingface.co/0xrushi/Llama-3-8B-Open-CAD-Tokenizer-lora) | LoRA adapter | 8B base | Llama 3 | Text-to-CAD and CAD editing with a VQ-VAE tokenizer; ties to arXiv 2509.21150 (2025) | 24 |
| 11-21 / 11-25 | [spacetime-ml/cad-cua-grounding](https://huggingface.co/datasets/spacetime-ml/cad-cua-grounding), [cad-cua-eval](https://huggingface.co/datasets/spacetime-ml/cad-cua-eval) | Datasets | — | not stated on listing | Computer-use grounding/eval data for CAD agents | 72 / 32 |

Notable **absence**: no frontier-lab CAD foundation model, no vendor open-weight
release, and no permissively licensed model above 32B. The strongest public
benchmark artefact (CAD Bench) open-sourced its grader (`freecad-validator`) and
`cad-gen-freecad` dataset in May 2026, before this window.

---

## 5. What this says about real capability

**1. Incumbents shipped automation, not autonomy.** The shipped features are
narrow, verifiable transformations: rebuild a feature tree (AutoTimeline),
create mates (AutoAssemble), generate drawing views (Solid Edge), convert
BREP to parametric (SOLIDWORKS 2027), produce assembly instructions. Where a
vendor described an agent that decides *what* to do, it was demo-only
(Autodesk standalone Assistant, "launch next year"). This is a meaningful
distinction: the shipped work is bounded and checkable; the demo is not.

**2. The winning architecture is propose-then-verify.** Autodesk generates
several candidate timelines and re-executes each in Fusion, accepting only those
that match within tolerance. WOGO rebuilds and validates geometry in FreeCAD.
Navier runs real OpenFOAM/CalculiX/code_aster rather than a learned surrogate,
after concluding its physics-ML models did not generalise. The common pattern is
that the model is a proposal generator and a deterministic kernel is the oracle.
That is the most credible capability signal in the window, and it implies AI CAD
quality is bounded by validation coverage, not model size.

**3. Independent measurement is far below vendor narrative.** CAD Bench V3's
best system (Claude Opus 5.5 + Claude Code) scores 61.03 overall, with 50.87 on
create-from-text, 39.69 on create-and-edit, and 84.66 on image-to-CAD. In other
words: converting an existing drawing/image is comparatively tractable;
authoring an editable parametric part from text, and editing it correctly, is
not. OpenAI's 0.875 on internal BenchCAD 2.0 is not comparable to CAD Bench (a
different task set and scorer) but is also not independently reproducible, and
should not be read as 87.5% CAD competence. No third party reproduced
Autodesk's ">90% less drawing time", WOGO's 23/23, or Siemens' 70–80%
automation target.

**4. Metering replaced seat-only pricing.** Autodesk attaches 10–20 Flex tokens
per month to Fusion tiers and charges beyond that; Trimble converted SketchUp AI
credits into Trimble Credits. AI is being sold as consumption, which also caps
heavy agent use and signals that inference cost is material at CAD scale.

**5. Consolidation, not product competition, was the headline.** Schneider's
$22.6bn PTC bid frames design data as the substrate for industrial AI, alongside
AVEVA and Cognite. The strategic buyer is an automation/energy company, not a
CAD company, which suggests CAD is becoming a data source for plant/factory AI
rather than a standalone AI product category.

**6. Open weights are not yet a substitute.** In-window releases are 1.5–32B
research fine-tunes with tens to hundreds of downloads. The moat is not weights:
it is proprietary parametric corpora, kernel execution, and validation harnesses
— exactly what CAD Bench needed to build (`freecad-validator`, sandboxed
rebuilds) and what vendors keep closed.

**7. Enterprise adoption evidence is still vendor-authored.** Autodesk's
consultancy pilot, Bentley's VHB case study, and OpenAI's Chip Ganassi/Mazda
collaborations are all first-party. They show deployment is happening, but not
independent ROI. The one genuinely independent artefact is the benchmark
leaderboard, and it says the ceiling is mid-range.

---

## 6. Sources

Primary vendor / product:
- Autodesk Fusion blog: [plan changes, 19 Nov](https://www.autodesk.com/products/fusion-360/blog/introducing-new-autodesk-fusion-plans-what-you-need-to-know/) · [Assistant changes, 01 Oct](https://www.autodesk.com/products/fusion-360/blog/changes-to-autodesk-assistant-in-autodesk-fusion-beginning-october-6th/) · [Fusion AI wave, 16 Sep](https://www.autodesk.com/products/fusion-360/blog/ai-powered-workflows-coming-to-autodesk-fusion/) · [October update](https://www.autodesk.com/products/fusion-360/blog/october-2026-major-product-update-whats-new/) · [Informed Design beta](https://www.autodesk.com/products/fusion-360/blog/informed-design-for-fusion-open-beta/)
- [Autodesk Research, AutoTimeline, 03 Nov](https://www.research.autodesk.com/blog/rebuilding-design-history-with-autotimeline/)
- [Autodesk Q3 FY27, 24 Nov](https://adsknews.autodesk.com/en/news/5-things-to-know-autodesk-q3fy27-results/)
- [PTC Onshape Labs](https://www.ptc.com/en/news/2026/onshapelabs) · [PTC Q4 FY26](https://www.ptc.com/en/news/2026/earnings-results-q4-fy26) · [Schneider/PTC](https://www.ptc.com/en/news/2026/schneider-electric-to-acquire-ptc)
- [Siemens Solid Edge 2026](https://news.siemens.com/en-us/siemens-designcenter-solid-edge-2026/) · [Siemens + AGIBOT](https://press.siemens.com/global/en/pressrelease/siemens-combines-industrial-ai-and-additive-manufacturing-adaptive-product-development)
- [SOLIDWORKS 2027 what's new](https://www.solidworks.com/product/whats-new/solidworks-design-2027) · [2027 SP0 bulletin](https://www.solidworks.com/sw/support/customerbulletins.html) · [release notes](https://files.solidworks.com/Supportfiles/Release_Notes/2027/English/relnotes.htm)
- [Trimble SketchUp AI help](https://help.sketchup.com/en/ai-features)
- [Bentley OpenSite+ VHB case](https://construction-property.com/vhb-embraces-bentley-opensite-to-redefine-civil-site-design/) · [Bentley Yii 2026](https://www.bentley.com/en/news/bentley-systems-announces-winners-of-the-2026-year-in-infrastructure-awards/)
- [Synopsys/Ansys 2026 R1](https://investor.synopsys.com/news/news-details/2026/Synopsys-Launches-Ansys-2026-R1-to-Re-Engineer-Engineering-with-Joint-Solutions-and-AI-Powered-Products/default.aspx)
- [CrownCAD 2027](https://www.hoteamsoft.com/news-2109) · [ithome report](https://www.ithome.com/1/019/199.htm)
- [Navier Prism](https://www.navier.ai/blog/2026-11-03-introducing-prism) · [WOGO Hacadly](https://www.wogo.ai/en/release/hacadly-ai-agent-launch/) · [Backflip, 17 Sep](https://www.businesswire.com/news/home/20260917989621/en/Backflip-AI-Converts-2D-Engineering-Drawings-and-Photos-into-3D-CAD-Continuing-the-Path-to-Digitize-the-World) · [Zoo Design Studio](https://zoo.dev/design-studio)
- [OpenAI, 03 Nov](https://openai.com/index/accelerating-engineering-for-the-physical-world/)

Independent evaluation:
- [CAD Bench V3](https://cadbench.ai/) · [V2 note](https://cadbench.ai/cad-bench/news/cad-bench-v2) · [V3 release](https://cadbench.ai/cad-bench/news/cad-bench-v3) · [V3 results](https://cadbench.ai/cad-bench/news/cad-bench-v3-opus-5-5) · [V3 paper](https://cadbench.ai/cad-bench/news/cad-bench-v3-paper)
- [CAD benchmark census, CDFAM](https://cdfam.com/ai-to-cad-benchmarks-2026/)

Trade press / analysis:
- [Develop3D, Autodesk AU 2026](https://develop3d.com/ai/autodesks-most-ambitious-ai-play-yet/) · [Develop3D, SOLIDWORKS agents](https://develop3d.com/cad/new-solidworks-ai-agents-added-at-3dexperience-world/) · [Develop3D, Backflip](https://develop3d.com/ai/backflip-ai-reverse-engineering/)
- [Engineering.com, Solid Edge AI](https://www.engineering.com/the-3-ai-features-in-designcenter-solid-edge/) · [Digital Engineering 24/7](https://www.digitalengineering247.com/article/ai-agents-get-personal)
- [Reuters, Schneider/PTC](https://www.reuters.com/business/frances-schneider-electric-nears-20-billion-deal-buy-us-software-group-ptc-ft-2026-10-04/) · [Reuters, Siemens automation target](https://www.reuters.com/business/siemens-targets-up-80-factory-automation-with-ai-board-member-says-2026-10-19/) · [WSJ, PTC deal](https://www.wsj.com/business/deals/schneider-electric-to-buy-software-maker-ptc-for-22-6-billion-7a23a60c)
- [LA NPDT, AI CAD agents Nov 2026](https://lanpdt.com/ai-cad-agents-prototype-2026/) (secondary; useful for dated pointers, not for claims)

Market estimates (attributed, not verified methodology):
- CAD software market **$21.73bn in 2026**, 5.9% CAGR to $27.35bn by 2030 — [Research and Markets](https://www.researchandmarkets.com/reports/5972859/computer-aided-design-cad-software-market-report)
- Generative AI in industrial design **$1.60bn in 2026 → $13.73bn by 2034** — [Fortune Business Insights](https://www.fortunebusinessinsights.com/generative-ai-in-industrial-design-market-118516)
- Technology CAD software **$13.1bn in 2026 → $22.9bn by 2033**, 8.3% CAGR — [Grand View Research](https://www.grandviewresearch.com/industry-analysis/technology-computer-aided-design-software-market)

Open weights:
- [AI-for-CAD/CAD-WAM](https://huggingface.co/AI-for-CAD/CAD-WAM) · [BRR1154/SLM-CadCamCfd-Expert-1.5B](https://huggingface.co/BRR1154/SLM-CadCamCfd-Expert-1.5B) · [episod/berkelium-qwen3-32b-cadquery-p300](https://huggingface.co/episod/berkelium-qwen3-32b-cadquery-p300) · [0xrushi Llama-3-8B Open-CAD LoRA](https://huggingface.co/0xrushi/Llama-3-8B-Open-CAD-Tokenizer-lora) · [spacetime-ml/cad-cua-grounding](https://huggingface.co/datasets/spacetime-ml/cad-cua-grounding)

---

## Gaps

- **Hexagon**: no in-window dated CAD/CAM AI launch found; ProPlanAI and Copilot
  claims trace to 2024 and 2025.
- **Ansys**: nearest release (2026 R1, with GeomAI) is March 2026, outside the
  window.
- **Bentley**: Yii 2026 award date in Singapore could not be pinned to a day;
  OpenSite+ general availability is described inconsistently across pages.
- **Indian vendors**: only weak signals (SKY-001 "AI model for CAD and BIM",
  22 Oct 2026, [TechGig](https://techgig.com/news/ai/indian-entrepreneur-unveils-ai-model-for-engineering-design-claims-cost-advantage/135094614);
  OriginShape, Bangalore, scan-to-CAD). No major launch, funding, or customer
  proof confirmed.
- **Chinese vendors**: CrownCAD 2027 is confirmed; ZWSOFT/浩辰 2026–2027 AI
  claims appear only in Chinese secondary press and could not be verified on a
  primary product page.
- **No startup funding rounds** in the CAD-AI category were confirmed in-window;
  this may be a real lull or a coverage gap in English-language sources.
- **No standards activity** (ISO 10303 / MBE / digital-thread AI provisions) and
  **no CAD-specific export-control rule** was found for the window. The closest
  regulatory signal is the June 2026 AI-model export-control precedent, which is
  background.
- **No third-party reproduction** of any vendor benchmark (Autodesk, Siemens,
  WOGO, OpenAI internal) was found.
