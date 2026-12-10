"""Assemble the published evaluation-trace bundle.

One `eval traces` export is one run: one model, one harness mode, one sample.
The published trajectory dataset is several arms, a filter, and numbers that
match the files. This module composes that bundle, documents it in a generated
card, and refuses an input that would misstate a run.

The contract is ``docs/eval/implementation/publication.md``; the one-run export
it wraps is ``eval.traces``. The tool never uploads: publishing is one directory
upload of the output.
"""

from __future__ import annotations

import json
import re
import shutil
from collections import defaultdict
from datetime import UTC, datetime
from enum import StrEnum
from pathlib import Path

from pydantic import BaseModel, ConfigDict, Field

from eval.contracts import Attempt, AttemptStatus, Mode, RunManifest, RunStatus
from eval.errors import EvalError
from eval.grading import read_run_grades
from eval.report import build_report, write_report
from eval.runs import RunDirectory, atomic_write
from eval.selection import read_prompt_only
from eval.traces import export_traces

DEFAULT_EXCLUDED_MEANINGS: tuple[str, ...] = ("distance",)
SLUG = re.compile(r"[^A-Za-z0-9._-]+")


class PublicationError(EvalError):
    """The bundle would misstate a run."""


class SizeCategory(StrEnum):
    LT_1K = "<1K"
    LT_10K = "1K<n<10K"
    LT_100K = "10K<n<100K"
    LT_1M = "100K<n<1M"
    GT_1M = "n>1M"


class ArmRequest(BaseModel):
    """One run to publish, labelled with its task sample."""

    model_config = ConfigDict(frozen=True)

    sample: str = Field(min_length=1, max_length=100)
    run_dir: Path


class PublishRequest(BaseModel):
    """Everything the bundle is built from."""

    model_config = ConfigDict(frozen=True)

    arms: tuple[ArmRequest, ...] = Field(min_length=1)
    out: Path
    exclude_answer_meanings: tuple[str, ...] = DEFAULT_EXCLUDED_MEANINGS
    force: bool = False


class ArmSummary(BaseModel):
    """One published arm, as the card and `publication.json` report it."""

    model_config = ConfigDict(frozen=True)

    model: str = Field(min_length=1)
    sample: str = Field(min_length=1)
    mode: Mode
    run_id: str = Field(min_length=1)
    trials: int = Field(ge=1)
    tasks: int = Field(ge=0)
    excluded_tasks: int = Field(ge=0)
    attempts: int = Field(ge=0)
    correct: int = Field(ge=0)
    rate: float = Field(ge=0.0, le=1.0)
    cost_usd: float = Field(ge=0.0)
    total_cost_usd: float = Field(ge=0.0)
    task_set_sha256: str = Field(min_length=1)
    prompt_only_sha256: str = Field(min_length=1)
    code_commit: str = Field(min_length=1)


class PublicationSummary(BaseModel):
    """The bundle's own record, written to `reports/publication.json`."""

    model_config = ConfigDict(frozen=True)

    created_at: datetime
    models: tuple[str, ...]
    samples: tuple[str, ...]
    arms: tuple[ArmSummary, ...]
    excluded_answer_meanings: tuple[str, ...]
    excluded_task_count: int = Field(ge=0)
    total_attempts: int = Field(ge=0)
    total_correct: int = Field(ge=0)
    total_cost_usd: float = Field(ge=0.0)
    out_of_sample_task_count: int = Field(default=0, ge=0)


class PublishedBundle(BaseModel):
    """The written bundle, as the command reports it."""

    model_config = ConfigDict(frozen=True)

    out: Path
    summary: PublicationSummary


class PreparedArm(BaseModel):
    """One arm resolved against the bundle's shared task sample."""

    model_config = ConfigDict(frozen=True, arbitrary_types_allowed=True)

    request: ArmRequest
    run_dir: RunDirectory
    manifest: RunManifest
    model: str = Field(min_length=1)
    model_dir: str = Field(min_length=1)
    sample: str = Field(min_length=1)
    sample_dir: str = Field(min_length=1)
    mode: Mode
    excluded: frozenset[str] = Field(default_factory=frozenset)


def model_slug(model: str, *, field: str) -> str:
    """The directory name for a model id."""

    cleaned = SLUG.sub("-", model.rsplit("/", 1)[-1]).strip("-.")
    if not cleaned:
        raise PublicationError(f"{field} has no usable directory name")
    return cleaned


def sample_slug(sample: str) -> str:
    """The directory name for a caller's sample label."""

    cleaned = SLUG.sub("-", sample).strip("-.")
    if not cleaned:
        raise PublicationError("the sample label has no usable directory name")
    return cleaned


def size_category(attempts: int) -> SizeCategory:
    if attempts < 1_000:
        return SizeCategory.LT_1K
    if attempts < 10_000:
        return SizeCategory.LT_10K
    if attempts < 100_000:
        return SizeCategory.LT_100K
    if attempts < 1_000_000:
        return SizeCategory.LT_1M
    return SizeCategory.GT_1M


def excluded_task_ids(
    manifest: RunManifest, meanings: tuple[str, ...]
) -> frozenset[str]:
    """Task ids in this run whose answer meaning is excluded."""

    if not meanings:
        return frozenset()
    rows = read_prompt_only(Path(manifest.prompt_only_path))
    wanted = set(meanings)
    return frozenset(row.task_id for row in rows if row.answer_meaning in wanted)


def keep_attempt(attempt: Attempt, excluded: frozenset[str]) -> bool:
    """Whether an attempt belongs in a published bundle."""

    return (
        attempt.task_id not in excluded
        and attempt.status is not AttemptStatus.INFRASTRUCTURE_FAILURE
    )


def arm_task_ids(manifest: RunManifest) -> frozenset[str]:
    """The tasks an arm ran, whether or not the bundle publishes them."""

    if manifest.task_ids:
        return frozenset(manifest.task_ids)
    rows = read_prompt_only(Path(manifest.prompt_only_path))
    return frozenset(row.task_id for row in rows)


def shared_task_ids(answered: dict[str, frozenset[str]]) -> frozenset[str]:
    """The tasks every LLM model answered: the sample a bundle can compare."""

    if not answered:
        return frozenset()
    return frozenset.intersection(*answered.values())


def _load(request: ArmRequest) -> tuple[RunDirectory, RunManifest]:
    run_dir = RunDirectory(request.run_dir)
    manifest = run_dir.read_manifest()
    if manifest is None:
        raise PublicationError(f"{request.run_dir} has no manifest; it is not a run")
    if manifest.status is not RunStatus.COMPLETE:
        raise PublicationError(
            f"{request.run_dir} is {manifest.status.value}, not complete; "
            "a published arm must be a finished run"
        )
    return run_dir, manifest


def _prepare_output(out: Path, force: bool) -> None:
    if out.exists() and any(out.iterdir()):
        if not force:
            raise PublicationError(
                f"{out} is not empty; pass --force to replace the bundle"
            )
        for entry in sorted(out.iterdir()):
            if entry.is_dir() and not entry.is_symlink():
                shutil.rmtree(entry)
            else:
                entry.unlink()
    out.mkdir(parents=True, exist_ok=True)


def _graded(run_dir: RunDirectory, attempts: list[Attempt]) -> tuple[int, float]:
    grades = read_run_grades(run_dir)
    correct = sum(
        1
        for attempt in attempts
        if grades.get((attempt.trial, attempt.task_id)) == "correct"
    )
    cost = sum(attempt.cost_usd or 0.0 for attempt in attempts)
    return correct, cost


def _summary(
    request: ArmRequest,
    run_dir: RunDirectory,
    manifest: RunManifest,
    attempts: list[Attempt],
    arm_excluded: frozenset[str],
) -> ArmSummary:
    correct, cost = _graded(run_dir, attempts)
    return ArmSummary(
        model=manifest.identity.model.model,
        sample=request.sample,
        mode=manifest.mode,
        run_id=manifest.run_id,
        trials=manifest.trials,
        tasks=len({attempt.task_id for attempt in attempts}),
        excluded_tasks=len(arm_excluded),
        attempts=len(attempts),
        correct=correct,
        rate=correct / len(attempts) if attempts else 0.0,
        cost_usd=cost,
        total_cost_usd=manifest.cost_usd,
        task_set_sha256=manifest.identity.task_set_sha256,
        prompt_only_sha256=manifest.identity.prompt_only_sha256,
        code_commit=manifest.identity.code_commit,
    )


def _write_report(
    run_dirs: list[RunDirectory], excluded: frozenset[str], path: Path
) -> None:
    write_report(build_report(run_dirs, exclude_task_ids=excluded), path)


def _write_arm_manifest(manifest: RunManifest, path: Path) -> None:
    atomic_write(
        path,
        json.dumps(manifest.model_dump(mode="json"), indent=2, sort_keys=True) + "\n",
    )


def publish(request: PublishRequest) -> PublishedBundle:
    """Write the publication bundle."""

    if not request.arms:
        raise PublicationError("a bundle needs at least one run")

    excluded_meanings = request.exclude_answer_meanings

    seen: dict[tuple[str, str, Mode], Path] = {}
    prepared: list[PreparedArm] = []
    answered: dict[str, frozenset[str]] = {}
    for arm in request.arms:
        run_dir, manifest = _load(arm)
        model = manifest.identity.model.model
        key = (model_slug(model, field="the model id"), sample_slug(arm.sample), manifest.mode)
        if key in seen:
            raise PublicationError(
                f"{model} / {arm.sample} / {manifest.mode.value} is named twice "
                f"({seen[key]} and {arm.run_dir}); one run per arm"
            )
        seen[key] = arm.run_dir
        excluded = excluded_task_ids(manifest, excluded_meanings)
        answered[model] = answered.get(model, frozenset()) | (
            arm_task_ids(manifest) - excluded
        )
        prepared.append(
            PreparedArm(
                request=arm,
                run_dir=run_dir,
                manifest=manifest,
                model=model,
                model_dir=key[0],
                sample=arm.sample,
                sample_dir=key[1],
                mode=manifest.mode,
                excluded=excluded,
            )
        )

    shared = shared_task_ids(answered)
    if not shared:
        raise PublicationError(
            "the arms share no task; a bundle compares LLM models on one task sample"
        )
    meaning_excluded = frozenset().union(*(arm.excluded for arm in prepared))
    out_of_sample = frozenset().union(*answered.values()) - shared

    _prepare_output(request.out, request.force)
    arm_dirs = request.out / "eval-traces"
    reports = request.out / "reports"
    summaries: list[ArmSummary] = []
    excluded: frozenset[str] = frozenset()
    by_sample: dict[tuple[str, str], list[RunDirectory]] = defaultdict(list)

    for arm in prepared:
        manifest = arm.manifest
        arm_excluded = arm.excluded | (arm_task_ids(manifest) - shared)
        excluded = excluded | arm_excluded
        target = arm_dirs / arm.model_dir / arm.sample_dir / arm.mode.value
        exported = export_traces(
            arm.run_dir,
            out=target,
            keep=lambda attempt: keep_attempt(attempt, arm_excluded),
        )
        attempts = [
            attempt
            for attempt in arm.run_dir.latest_attempts().values()
            if keep_attempt(attempt, arm_excluded)
        ]
        if exported.sessions == 0:
            raise PublicationError(
                f"{arm.request.run_dir} has no publishable attempts after the filter"
            )
        if exported.sessions != len(attempts):
            raise PublicationError(
                f"{arm.request.run_dir}: {len(attempts)} publishable attempts but "
                f"{exported.sessions} transcript session(s)"
            )

        summary = _summary(arm.request, arm.run_dir, manifest, attempts, arm_excluded)
        summaries.append(summary)
        by_sample[(arm.model_dir, arm.sample_dir)].append(arm.run_dir)

        arm_reports = reports / arm.model_dir / arm.sample_dir / arm.mode.value
        _write_report([arm.run_dir], arm_excluded, arm_reports / "report.json")
        _write_arm_manifest(manifest, arm_reports / "manifest.json")

    for (model, sample), run_dirs in sorted(by_sample.items()):
        _write_report(run_dirs, excluded, reports / model / sample / "report.json")

    summary = PublicationSummary(
        created_at=datetime.now(UTC),
        models=tuple(sorted({arm.model for arm in summaries})),
        samples=tuple(sorted({arm.sample for arm in summaries})),
        arms=tuple(summaries),
        excluded_answer_meanings=tuple(sorted(excluded_meanings)),
        excluded_task_count=len(meaning_excluded),
        out_of_sample_task_count=len(out_of_sample),
        total_attempts=sum(arm.attempts for arm in summaries),
        total_correct=sum(arm.correct for arm in summaries),
        total_cost_usd=sum(arm.cost_usd for arm in summaries),
    )
    atomic_write(
        reports / "publication.json",
        json.dumps(summary.model_dump(mode="json"), indent=2, sort_keys=True) + "\n",
    )
    atomic_write(request.out / "README.md", render_card(summary))
    return PublishedBundle(out=request.out, summary=summary)


def _frontmatter(summary: PublicationSummary) -> str:
    lines = [
        "---",
        "pretty_name: LongCAD-QA evaluation trajectories",
        "size_categories:",
        f"- {size_category(summary.total_attempts).value}",
        "tags:",
        "- agent-traces",
        "- tool-use",
        "- cad",
        "- cadquery",
        "- benchmark",
        "configs:",
        "- config_name: default",
        "  data_files:",
        "  - split: train",
        '    path: "**/*.jsonl"',
        "---",
    ]
    return "\n".join(lines)


def _arm_table(summary: PublicationSummary) -> str:
    lines = [
        "| Model | Sample | Mode | Tasks | Trials | Sessions | Correct | Rate | Cost |",
        "|---|---|---|---:|---:|---:|---:|---:|---:|",
    ]
    for arm in summary.arms:
        lines.append(
            f"| `{arm.model}` | `{arm.sample}` | `{arm.mode.value}` | {arm.tasks} | "
            f"{arm.trials} | {arm.attempts} | {arm.correct} | {arm.rate:.1%} | "
            f"`${arm.cost_usd:.2f}` |"
        )
    total = summary.total_correct / summary.total_attempts if summary.total_attempts else 0.0
    lines.append(
        f"| **total** | | | | | **{summary.total_attempts}** | "
        f"**{summary.total_correct}** | **{total:.1%}** | "
        f"**`${summary.total_cost_usd:.2f}`** |"
    )
    return "\n".join(lines)


def _identity_table(summary: PublicationSummary) -> str:
    lines = [
        "| Model | Sample | Task-set SHA-256 | Prompt-only SHA-256 | Code commit |",
        "|---|---|---|---|---|",
    ]
    seen: set[tuple[str, str]] = set()
    for arm in summary.arms:
        key = (arm.model, arm.sample)
        if key in seen:
            continue
        seen.add(key)
        lines.append(
            f"| `{arm.model}` | `{arm.sample}` | `{arm.task_set_sha256[:16]}` | "
            f"`{arm.prompt_only_sha256[:16]}` | `{arm.code_commit[:16]}` |"
        )
    return "\n".join(lines)


def render_card(summary: PublicationSummary) -> str:
    """The dataset card: what the traces are, what was selected, how to read."""

    excluded = ", ".join(
        f"`{meaning}`" for meaning in summary.excluded_answer_meanings
    )
    if excluded:
        removed = summary.excluded_task_count
        exclusion = (
            f"The filter excludes {excluded} (`DS-REQ-57`); it removed\n"
            f"  {removed} task(s) from these runs, and none are published."
        )
    else:
        exclusion = "No answer meaning was excluded from these runs."
    if summary.out_of_sample_task_count:
        sample = (
            "- **Tasks one model did not run.** The bundle is one task sample\n"
            "  across every LLM model, so a task is published only when every\n"
            f"  model answered it; {summary.out_of_sample_task_count} task(s) here fell\n"
            "  outside that shared sample and none are published."
        )
    else:
        sample = ""
    body = f"""# LongCAD-QA evaluation trajectories

**Session traces of LLM agents solving LongCAD-QA tasks.**

This dataset is the raw evidence behind the LongCAD-QA evaluation: for each
attempt, the system prompt, the task prompt, the model's reasoning, every tool
call and its sandbox output, the tokens and cost, and the final submitted
answer. It is published so a reader can inspect *how* a model failed a CAD
reasoning task, not only that its answer was wrong.

The traces belong to the task benchmark
[`MRiabov/LongCAD-QA`](https://huggingface.co/datasets/MRiabov/LongCAD-QA).
Three harnesses are represented: `no_tools` (reason from the program text
only), `numpy` (Python with NumPy, no CAD kernel), and `cadquery` (full kernel
execution, an upper bound rather than the benchmark score).

## Runs

{_arm_table(summary)}

`Sessions` counts published trace files, one per attempt; a retried attempt is
an extra `trial-NNN.retry-N.jsonl` file. `Rate` is `correct / sessions` on the
published set, not the nominal task count. `Cost` is the cost recorded on the
published attempts; the runs' full cost, including excluded attempts, is
higher and is kept in `reports/publication.json`.

## What is inside

```text
eval-traces/<model>/<sample>/<mode>/<task_id>/trial-NNN.jsonl
reports/publication.json                      the bundle summary
reports/<model>/<sample>/report.json          cross-mode failure-rule report
reports/<model>/<sample>/<mode>/report.json   per-arm report
reports/<model>/<sample>/<mode>/manifest.json the run identity and counts
```

`<model>` is the model id's last segment; `<sample>` names the task sample;
`<mode>` is the harness. A file is one session in the Hub's
[Session Trace Simple Format](https://huggingface.co/docs/hub/en/session-traces-format),
with `harness` `cadqa.eval`: a `session` header line, then one `message` line
per chat message. Assistant messages carry `reasoningContent` and `toolCalls`;
tool messages carry `toolCallId`, `exitCode`, and `timedOut`. The runner's own
fields (`promptTokens`, `completionTokens`, `costUsd`, `serviceTier`, `status`,
`response`) sit beside the standard ones.

## What was left out

A published trace set is a claim about model behaviour, so the selection is
explicit:

- **Withdrawn answer meanings.** {exclusion}
{sample}
- **Infrastructure failures.** A provider outage, a 429, a timeout, or a
  sandbox that never started is not a model outcome. Those attempts are
  retried and the failed launch is not published.
- **Incomplete and superseded runs.** Only a run whose manifest is `complete`
  is published, and only one run per model/sample/mode. Partial starts, sanity
  samples, and re-runs that replaced an earlier attempt are excluded.

`no_submission` attempts *are* published: the model ran, spent tokens, and
failed to submit, which is a model outcome. Rates are computed over exactly the
files in this repository.

## Run identity

{_identity_table(summary)}

The full manifest of every arm, with decoding settings, model endpoint,
service tier, prompt and tool-schema hashes, and per-arm counts, is under
`reports/<model>/<sample>/<mode>/manifest.json`.

## Reading a trace

```python
import json

path = "eval-traces/<model>/<sample>/no_tools/<task_id>/trial-000.jsonl"
lines = [json.loads(line) for line in open(path, encoding="utf-8")]
header, messages = lines[0], lines[1:]
print(header["model"], header["status"], header["response"])
for message in messages:
    body = message["message"]
    print(body["role"], body.get("reasoningContent") or body.get("content"))
```

A trace holds the task prompt, the harness system prompt, the model's reasoning
and output, and the sandbox command output. It holds **no gold answer, choice
list, tolerance, or scoring rule**; the benchmark card carries those.

## Intended use and limitations

- Use these traces to inspect failure modes, tool use, and reasoning length,
  and as agent-training data with the usual caveats.
- A trace is one sample, not a benchmark estimate. The canary samples are small
  and were chosen to screen task defects, not to rank models.
- The traces are model output. Treat their claims and code as untrusted.
- The harness prompt does not name the dataset, so the traces do not leak a
  benchmark cue into training data.

## Links

- Benchmark: <https://huggingface.co/datasets/MRiabov/LongCAD-QA>
- Code and runner: <https://github.com/MRiabov/LongCAD-QA>
- Contract: `docs/eval/implementation/publication.md` in the code repository.

## Citation

```bibtex
@misc{{riabov2026longcadqa,
  title  = {{LongCAD-QA: A Dataset Verifying Long-Horizon Geometry Reasoning
            over Complex CAD Programs}},
  author = {{Riabov, Maksym}},
  year   = {{2026}},
  note   = {{National College of Ireland, MSc Research Project}},
  url    = {{https://huggingface.co/datasets/MRiabov/LongCAD-QA}}
}}
```
"""
    return _frontmatter(summary) + "\n\n" + body

