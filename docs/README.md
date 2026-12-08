# LongCAD-QA documentation

**Status:** active, 2026-12-05. The 2026-10 restructure is complete; superseded
docs live under `_archive/` and are not specifications.

This directory is the canonical documentation for LongCAD-QA: a benchmark for
reasoning over procedural CAD programs (CadQuery). The dataset release is the
current deliverable; LLM fine-tuning is deferred to a later phase.

## Reading order

1. **`docs-conventions.md`** — how docs are structured and written. Read first.
2. **`PRD.md`** — what the project is for: questions, claims, deliverables,
   evaluation.
3. **`glossary.md`** — the canonical vocabulary. If a term is unclear anywhere
   else, it is defined here.
4. **`development-context.md`** — project history and the 2026-10 environment
   record. It is stale for code layout after the 2026-11-21 deletion.
5. **`development-plan.md`** — the phased route to completion, and its current
   scope.
6. **`general-architecture/`** — cross-cutting engineering contracts, starting
   with CI/CD.
7. **`prior-art.md`** — mined open-source training/RL/data pipelines.
8. **`research/`** — external study notes and citations for related work.
9. **`dataset/requirements/PRD.md`** — what the dataset must produce. The old
   pipeline docs are archived.
10. **`dataset/implementation/`** — implementation docs for the dataset
    generator, including the generation pipeline.
11. **`_archive/train-and-eval/datasets.md`** — archived design input for the
    deferred training stack; its code was deleted 2026-11-21.
12. **`_archive/train-and-eval/fine-tuning/`** — the archived fine-tuning
    design.
13. **`eval/README.md`** — the LLM model evaluation runner. The older
    `_archive/train-and-eval/evaluation/` design is superseded input for it.

## Canonical references

| What you need | Where |
|---|---|
| How to write a doc | `docs-conventions.md` |
| Why the project exists | `PRD.md` |
| What a term means | `glossary.md` |
| What is true right now | `plans/nov/21/dataset-implementation-plan.md` |
| What happens next | `development-plan.md` |
| What CI runs, and when | `general-architecture/ci-cd.md` |
| What the dataset generator must produce | `dataset/requirements/PRD.md` |
| How the release dataset is laid out | `dataset/requirements/release-dataset-contract.md` |
| How the release dataset is produced | `dataset/implementation/pipeline/00-end-to-end.md` |
| The archived training design (code deleted 2026-11-21) | `_archive/train-and-eval/fine-tuning/training.md` |
| Which data a release would train on, and in what order | `_archive/train-and-eval/fine-tuning/data.md` |
| The archived post-training loop (SFT → RL-readiness gate → RL) | `_archive/train-and-eval/fine-tuning/system.md` |
| How models are evaluated | `eval/README.md` |
| The evaluation design the rebuild replaced | `_archive/train-and-eval/evaluation/plan.md` |
| Which dataset serves which role | `_archive/train-and-eval/datasets.md` |
| Paper citations and study notes | `research/` |
| Past experiments (dated, committed records) | `experiments/` |
| Decisions | `eval/implementation/decisions.md`; `_archive/train-and-eval/fine-tuning/decisions.md`; `dataset/requirements/decisions.md`; `dataset/implementation/decisions.md` |
| The written paper | `paper/CA2_Riabov_final.md` (with `paper/CA2_Riabov_final.tex`) |

## Conventions in one line

Layered docs (WHY / WHAT / CONTRACT / STATUS), one home per fact, stable anchors
never line numbers, one concept per word, and a glossary that governs both docs
and code.

## Archived material

The pre-restructure docs — the status log, handoffs, RL checkpoints, runbooks,
analysis reports, the paper draft, and the agent training trace previews — now
live under `_archive/`. The superseded training and evaluation design is under
`_archive/train-and-eval/`. They are **raw material**, not current specs; the
docs above supersede them. `implementation_status.md` is retired.
