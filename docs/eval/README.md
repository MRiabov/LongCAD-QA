# Evaluation

**Status:** active, 2026-12-05. The evaluation runner operates on the
prompt-only view of a dataset release. The training-arm evaluation in
[`../_archive/train-and-eval/evaluation/`](../_archive/train-and-eval/evaluation/)
is superseded design input.

This directory owns the evaluation of LLM models on the LongCAD-QA release. It
does not own the dataset or the grader: the prompt-only view, the grader, and
the release contract stay in [`../dataset/`](../dataset/).

## Documents

| Document | What it defines |
|---|---|
| [`requirements/prd.md`](requirements/prd.md) | What the measurement must show: the claim, the unit of analysis and slices, the access conditions, scale, budget, and definition of done. |
| [`implementation/runner.md`](implementation/runner.md) | The batch runner: inputs, provider, run identity and resume, modes, tool loop, sandbox, attempts, CLI, and verification. |
| [`implementation/report.md`](implementation/report.md) | The grading handoff, the failure rule and canary screen, the cells, and the mode transition. |
| [`implementation/decisions.md`](implementation/decisions.md) | Evaluation decisions (`EV-*`). |

## Code

The runner is the Python package [`eval/`](../../eval/) at the repository root.
It reads the prompt-only view, writes the responses and the attempts ledger, and
shells out to `generator eval grade`; it never imports `generator` code and
never writes a release artifact (`EV-01`).

## Related

- Dataset-side evaluation material (prompt-only view, grader):
  [`../dataset/implementation/evaluation.md`](../dataset/implementation/evaluation.md).
- The superseded training-arm design:
  [`../_archive/train-and-eval/evaluation/plan.md`](../_archive/train-and-eval/evaluation/plan.md).
