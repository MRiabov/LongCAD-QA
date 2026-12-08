"""Reproduce the LongCAD-QA dataset pipeline and LLM model evaluation.

The tool is written for a person, not for CI: every subcommand has a default
for every input, so the whole run is one short command. It writes under
``runs/manual_verification/reproduction/<command>/`` and prints the paths of the
artifacts it produced.

Subcommands:

``quickstart``
    Run the whole pipeline on the three-program fixture pool, render the
    prompt-only view, and run the scripted LLM evaluation. It produces a real,
    tiny run, not an oracle; it needs no network, no API key, and no large
    download, and finishes in about a minute.

``dev-sample``
    Run the production dev sample (100 programs, 500-task target) over a pinned
    CADEvolve slice. The slice is fetched from the pinned Hugging Face revision
    with HTTP range requests, so only the row groups that hold the selected
    programs are downloaded. A local pool or a small uploaded pool can be used
    instead.

``fetch``  Download and verify a published release for a read-only review.

``eval``
    Run the Python evaluation runner against a release. The scripted provider is
    the default; a real OpenAI-compatible endpoint is opt-in and reads its key
    from the environment variable named on the command line.

``eval-study``
    Run the three LLM harness modes over the same task selection, then build the
    cross-mode report. It defaults to a real OpenAI-compatible endpoint over 20
    tasks and three trials and fails before the first run when the API key named
    by the model configuration is not set.

``review``
    Serve a run or an exported release in the dataset browser and print its URL.
    The CAD graph, support table, derived ledgers, and the reproduction's
    evaluation runs are derived from the input, so the reviewer does not retype
    the browser's path flags. It serves release tasks only; gold records are
    not a review input. The browser never runs the generator or the evaluation.

``verify``
    Read a run or release directory and print the counts and hashes a reviewer
    checks.

``prepare-pool``
    Owner-only: slice a local CADEvolve cache to the selected programs and write
    the small pool plus the pinned manifest that ``dev-sample`` fetches. Print
    the Hugging Face upload command for the slice.

Run ``reproduce.py <subcommand> --help`` for the flags.
"""

from __future__ import annotations

import argparse
import json
import os
import shutil
import sys
from collections import Counter
from collections.abc import Sequence
from pathlib import Path
from typing import Any

import pyarrow.parquet as pq
from pydantic import BaseModel, ConfigDict, Field
from reproduce_eval import (
    EvaluationRequest,
    HarnessMode,
    Provider,
    add_evaluation_flags,
    add_study_flags,
    build_generator,
    choose_split,
    command_eval,
    command_eval_study,
    evaluation_request_from_args,
    prompt_only,
    run_evaluation,
)
from reproduce_fetch import add_fetch_command
from reproduce_pool import (
    CAD_EVOLVE_FILE,
    COVERAGE_FIXTURES,
    DEV_SAMPLE_POOL,
    DEV_SAMPLE_SELECTION,
    REPO_ROOT,
    SKELETON_CHECKS,
    PipelineInputs,
    PipelinePool,
    PoolManifest,
    download_pool,
    fetch_pinned_pool,
    load_pipeline_pool,
    pinned_pool_is_valid,
    prepare_pool,
    run_checked,
    write_pipeline_inputs,
)
from reproduce_review import (
    REPRODUCTION_ROOT,
    add_review_flags,
    command_review,
    review_command_line,
)

__all__ = [
    "EvaluationRequest",
    "HarnessMode",
    "Provider",
    "choose_split",
    "evaluation_request_from_args",
]


class ReleaseSummary(BaseModel):
    """The counts and identities a reviewer reads from a release."""

    model_config = ConfigDict(extra="forbid")

    release_id: str | None = None
    task_count: int = Field(ge=0)
    failure_count: int = Field(ge=0)
    row_count: int = Field(ge=0)
    distinct_task_count: int = Field(ge=0)
    split_counts: dict[str, int] = Field(default_factory=dict)
    answer_format_counts: dict[str, int] = Field(default_factory=dict)
    task_reasoning_step_counts: dict[str, int] = Field(default_factory=dict)
    run_mode: str | None = None
    release_parquet: str
    release_manifest: str | None = None
    run_manifest: str | None = None


def find_run_directory(runs_root: Path) -> Path:
    """Return the lowest numbered run directory under ``runs_root``."""

    candidates = sorted(
        path for path in runs_root.glob("run[0-9][0-9][0-9][0-9]") if path.is_dir()
    )
    if not candidates:
        raise SystemExit(f"no run directory under {runs_root}")
    return candidates[0]


def generator_environment(python: Path) -> dict[str, str]:
    """Return the environment the generator uses for its Python worker."""

    environment = dict(os.environ)
    environment.setdefault("LONGCADQA_PYTHON", str(python))
    return environment


def generator_run_command(
    generator: Path,
    runs_root: Path,
    external_dataset: Path,
    external_dataset_revision: str,
    selection_policy: Path,
    coverage_fixtures: Path,
    cache_dir: Path | None,
    plan_seed: int,
    release_seed: int,
    jobs: int,
    dev_sample: bool,
    checks: Path | None = None,
    log_level: str = "info",
) -> list[str]:
    """Build the ``generator run`` argument list for one reproduction path."""

    command = [
        str(generator),
        "run",
        "--runs-root",
        str(runs_root),
        "--external-dataset",
        str(external_dataset),
        "--external-dataset-revision",
        external_dataset_revision,
        "--selection-policy",
        str(selection_policy),
        "--plan-seed",
        str(plan_seed),
        "--release-seed",
        str(release_seed),
        "--scope",
        "p0",
        "--balance",
        "generator/config/balance.yaml",
        "--scope-constants",
        "generator/config/scope-constants.yaml",
        "--prompts",
        "generator/config/prompts.yaml",
        "--tolerance-policy",
        "generator/config/tolerance.yaml",
        "--coverage-fixtures",
        str(coverage_fixtures),
        "--jobs",
        str(jobs),
        "--shard-count",
        "16",
        "--log-level",
        log_level,
    ]
    if dev_sample:
        command.append("--dev-sample")
    if cache_dir is None:
        command.append("--no-cache")
    else:
        command.extend(["--cache-dir", str(cache_dir)])
    if checks is not None:
        command.extend(["--checks", str(checks)])
    return command


def summarize_release(
    release_parquet: Path, run_directory: Path | None
) -> ReleaseSummary:
    """Read a release table and its manifest into a reviewer summary."""

    table = pq.read_table(release_parquet)
    release_directory = release_parquet.parent
    manifest_path = release_directory / "manifest.json"
    manifest: dict[str, Any] = {}
    if manifest_path.is_file():
        manifest = json.loads(manifest_path.read_text("utf-8"))
    run_manifest = None
    run_mode = None
    if run_directory is not None and (run_directory / "run.json").is_file():
        run_manifest = str(run_directory / "run.json")
        run_mode = json.loads((run_directory / "run.json").read_text("utf-8")).get(
            "run_mode"
        )
    task_ids = (
        table.column("task_id").to_pylist() if "task_id" in table.column_names else []
    )
    split_counts = (
        dict(Counter(table.column("split").to_pylist()))
        if "split" in table.column_names
        else {}
    )
    format_counts = (
        dict(Counter(table.column("answer_format").to_pylist()))
        if "answer_format" in table.column_names
        else {}
    )
    step_counts = (
        dict(Counter(table.column("task_reasoning_step_count").to_pylist()))
        if "task_reasoning_step_count" in table.column_names
        else {}
    )
    return ReleaseSummary(
        release_id=manifest.get("release_id"),
        task_count=int(manifest.get("task_count", len(task_ids))),
        failure_count=int(manifest.get("failure_count", 0)),
        row_count=table.num_rows,
        distinct_task_count=len(set(task_ids)),
        split_counts={str(key): value for key, value in split_counts.items()},
        answer_format_counts={str(key): value for key, value in format_counts.items()},
        task_reasoning_step_counts={
            str(key): value for key, value in step_counts.items()
        },
        run_mode=run_mode,
        release_parquet=str(release_parquet),
        release_manifest=str(manifest_path) if manifest_path.is_file() else None,
        run_manifest=run_manifest,
    )


def release_path_for(run_directory: Path) -> Path:
    """Return the release table a run's ``current`` link points at."""

    current = run_directory / "release" / "current"
    release_directory = current.resolve()
    if not release_directory.is_dir():
        raise SystemExit(f"{run_directory} has no release directory")
    return release_directory / "release.parquet"


def print_summary(summary: ReleaseSummary, extra: dict[str, Any] | None = None) -> None:
    """Print the reviewer summary as one indented JSON document."""

    document = summary.model_dump(mode="json")
    if extra:
        document.update(extra)
    print(json.dumps(document, indent=2, sort_keys=True))


def command_quickstart(args: argparse.Namespace) -> int:
    """Run the three-program pipeline and the scripted evaluation."""

    output = args.out.resolve()
    if output.exists() and not args.keep:
        shutil.rmtree(output)
    output.mkdir(parents=True, exist_ok=True)
    generator = args.generator or build_generator(REPO_ROOT, output / "generator")
    pool: PipelinePool = load_pipeline_pool()
    inputs: PipelineInputs = write_pipeline_inputs(pool, output / "inputs")
    command = generator_run_command(
        generator=generator,
        runs_root=output / "runs",
        external_dataset=inputs.external_dataset,
        external_dataset_revision=pool.cache_revision,
        selection_policy=inputs.selection_policy,
        coverage_fixtures=inputs.coverage_fixtures,
        cache_dir=None,
        plan_seed=inputs.plan_seed,
        release_seed=inputs.release_seed,
        jobs=1,
        dev_sample=False,
        checks=SKELETON_CHECKS,
        log_level=args.log_level,
    )
    run_checked(command, REPO_ROOT, generator_environment(args.python))
    run_directory = find_run_directory(output / "runs")
    release = release_path_for(run_directory)
    prompt_only_path = prompt_only(
        generator, release, output / "prompt-only.parquet", REPO_ROOT
    )
    report = run_evaluation(
        EvaluationRequest(
            release=release,
            prompt_only=prompt_only_path,
            output=output / "eval",
            generator=generator,
            provider="scripted",
            mode="no_tools",
            trials=1,
            limit=5,
            max_cost_usd=0.0,
        ),
        REPO_ROOT,
    )
    print_summary(
        summarize_release(release, run_directory),
        {
            "command": "quickstart",
            "run_directory": str(run_directory),
            "prompt_only": str(prompt_only_path),
            "eval_report": str(report),
            "review_command": review_command_line("--run", run_directory),
        },
    )
    return 0


def command_dev_sample(args: argparse.Namespace) -> int:
    """Run the production dev sample over the pinned 100-program slice."""

    output = args.out.resolve()
    if output.exists() and not args.keep:
        shutil.rmtree(output)
    output.mkdir(parents=True, exist_ok=True)
    generator = args.generator or build_generator(REPO_ROOT, output / "generator")
    manifest = PoolManifest.model_validate_json(
        args.pool_manifest.resolve().read_text("utf-8")
    )
    selection = args.selection.resolve()
    if args.pool is not None:
        external = args.pool.resolve()
    elif args.pool_repo is not None:
        external = download_pool(
            repo=args.pool_repo,
            revision=args.pool_revision,
            file_name=manifest.pool_file or CAD_EVOLVE_FILE,
            destination=output / "inputs" / CAD_EVOLVE_FILE,
        )
        if not pinned_pool_is_valid(external, manifest):
            raise SystemExit(
                f"downloaded pool {external} does not match the pinned manifest"
            )
    else:
        external = fetch_pinned_pool(
            manifest,
            output / "inputs" / CAD_EVOLVE_FILE,
        )
    command = generator_run_command(
        generator=generator,
        runs_root=output / "runs",
        external_dataset=external,
        external_dataset_revision=manifest.cache_revision,
        selection_policy=selection,
        coverage_fixtures=COVERAGE_FIXTURES,
        cache_dir=None if args.no_cache else args.cache_dir.resolve(),
        plan_seed=args.plan_seed,
        release_seed=args.release_seed,
        jobs=args.jobs,
        dev_sample=True,
        log_level=args.log_level,
    )
    run_checked(command, REPO_ROOT, generator_environment(args.python))
    run_directory = find_run_directory(output / "runs")
    release = release_path_for(run_directory)
    print_summary(
        summarize_release(release, run_directory),
        {
            "command": "dev-sample",
            "run_directory": str(run_directory),
            "review_command": review_command_line("--run", run_directory),
        },
    )
    return 0


def command_verify(args: argparse.Namespace) -> int:
    """Print the counts and identities of a run or release."""

    if args.run is not None:
        run_directory = args.run
        release = release_path_for(run_directory)
    else:
        release = args.release
        if release.is_dir():
            release = release / "release.parquet"
        run_directory = None
    summary = summarize_release(release, run_directory)
    failures = []
    if summary.row_count == 0:
        failures.append("release has no rows")
    if summary.distinct_task_count != summary.row_count:
        failures.append("release has duplicate task ids")
    if summary.task_count != summary.row_count:
        failures.append("release manifest task_count disagrees with the table")
    print_summary(summary, {"command": "verify", "failures": failures})
    return 1 if failures else 0


def command_prepare_pool(args: argparse.Namespace) -> int:
    """Slice a local cache to the selected programs and print the upload hint."""

    manifest = prepare_pool(
        full_cache=args.full_cache,
        selection_part=args.selection,
        manifest_path=args.manifest,
        pool_path=args.pool,
    )
    if args.pool is not None:
        repository = manifest.pool_repo or manifest.hf_repo
        file_name = manifest.pool_file or args.pool.name
        print(
            "upload with:\n"
            f"  hf upload {repository} {args.pool} {file_name} --repo-type dataset"
        )
    return 0


def add_output_flag(parser: argparse.ArgumentParser, name: str) -> None:
    """Add the defaulted output directory for one subcommand."""

    parser.add_argument(
        "--out",
        type=Path,
        default=REPRODUCTION_ROOT / name,
        help=f"output directory (default: {REPRODUCTION_ROOT / name})",
    )


def parser() -> argparse.ArgumentParser:
    """Build the command line parser."""

    root = argparse.ArgumentParser(description=__doc__)
    subparsers = root.add_subparsers(dest="command", required=True)

    quickstart = subparsers.add_parser(
        "quickstart", help="three-program trial run of the whole pipeline"
    )
    add_output_flag(quickstart, "quickstart")
    quickstart.add_argument(
        "--keep", action="store_true", help="resume the previous output"
    )
    quickstart.add_argument("--generator", type=Path)
    quickstart.add_argument("--python", type=Path, default=Path(sys.executable))
    quickstart.add_argument("--log-level", default="info")
    quickstart.set_defaults(handler=command_quickstart)

    dev = subparsers.add_parser("dev-sample", help="100-program production dev sample")
    add_output_flag(dev, "dev-sample")
    dev.add_argument("--keep", action="store_true", help="resume the previous output")
    dev.add_argument("--generator", type=Path)
    dev.add_argument("--python", type=Path, default=Path(sys.executable))
    dev.add_argument("--pool", type=Path, help="local pool parquet to use instead")
    dev.add_argument("--pool-manifest", type=Path, default=DEV_SAMPLE_POOL)
    dev.add_argument("--pool-repo", help="Hugging Face dataset repository")
    dev.add_argument("--pool-revision", help="Hugging Face revision")
    dev.add_argument("--selection", type=Path, default=DEV_SAMPLE_SELECTION)
    dev.add_argument("--plan-seed", type=int, default=7)
    dev.add_argument("--release-seed", type=int, default=7)
    dev.add_argument("--jobs", type=int, default=os.cpu_count() or 1)
    dev.add_argument("--cache-dir", type=Path, default=REPO_ROOT / "runs" / "cache")
    dev.add_argument("--no-cache", action="store_true")
    dev.add_argument("--log-level", default="info")
    dev.set_defaults(handler=command_dev_sample)
    add_fetch_command(subparsers, add_output_flag)

    evaluate = subparsers.add_parser("eval", help="run the LLM model evaluation")
    add_output_flag(evaluate, "eval")
    evaluate.add_argument("--release", type=Path, required=True)
    evaluate.add_argument("--prompt-only", type=Path)
    evaluate.add_argument("--generator", type=Path)
    add_evaluation_flags(evaluate)
    evaluate.set_defaults(handler=command_eval)

    study = subparsers.add_parser(
        "eval-study",
        help="run the three-mode LLM evaluation and build the cross-mode report",
    )
    add_output_flag(study, "eval-study")
    study.add_argument("--release", type=Path, required=True)
    study.add_argument("--prompt-only", type=Path)
    study.add_argument("--generator", type=Path)
    add_study_flags(study)
    study.set_defaults(handler=command_eval_study)

    verify = subparsers.add_parser("verify", help="print a run or release summary")
    group = verify.add_mutually_exclusive_group(required=True)
    group.add_argument("--run", type=Path)
    group.add_argument("--release", type=Path)
    verify.set_defaults(handler=command_verify)

    review = subparsers.add_parser(
        "review", help="serve a run or release in the dataset browser"
    )
    add_review_flags(review)
    review.set_defaults(handler=command_review)

    prepare = subparsers.add_parser(
        "prepare-pool", help="slice a local cache for upload"
    )
    prepare.add_argument("--full-cache", type=Path, required=True)
    prepare.add_argument("--selection", type=Path, required=True)
    prepare.add_argument("--manifest", type=Path, default=DEV_SAMPLE_POOL)
    prepare.add_argument("--pool", type=Path)
    prepare.set_defaults(handler=command_prepare_pool)
    return root


def main(argv: Sequence[str] | None = None) -> int:
    """Run one subcommand and return its exit code."""

    args = parser().parse_args(argv)
    return args.handler(args)


if __name__ == "__main__":
    raise SystemExit(main())
