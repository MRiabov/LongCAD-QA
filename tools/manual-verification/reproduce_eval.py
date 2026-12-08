"""The LLM evaluation commands behind ``reproduce.py``.

``eval`` runs one harness mode; ``eval-study`` runs the three modes over the
same task selection and builds the cross-mode report. Both commands shell out
to ``python -m eval``; this module never imports the evaluation runner.

This is a manual-verification devtool.
"""

from __future__ import annotations

import argparse
import json
import os
import subprocess
import sys
import tomllib
from collections import Counter
from enum import StrEnum
from pathlib import Path
from typing import Any

import pyarrow.parquet as pq
import yaml
from pydantic import BaseModel, ConfigDict, Field
from reproduce_pool import REPO_ROOT, run_checked
from reproduce_review import review_command_line

DEFAULT_MODE_ENV_ROOT = Path.home() / ".local" / "share" / "cadqa" / "envs"


class Provider(StrEnum):
    """The LLM model response provider."""

    SCRIPTED = "scripted"
    OPENAI = "openai"


class HarnessMode(StrEnum):
    """The LLM harness mode: the tool set and the environment."""

    NO_TOOLS = "no_tools"
    NUMPY = "numpy"
    CADQUERY = "cadquery"


class EvaluationRequest(BaseModel):
    """One LLM model evaluation invocation."""

    model_config = ConfigDict(arbitrary_types_allowed=True)

    release: Path
    prompt_only: Path
    output: Path
    generator: Path
    provider: Provider
    mode: HarnessMode
    mode_env: Path | None = None
    split: str | None = None
    trials: int = Field(ge=1)
    limit: int | None = Field(default=None, ge=1)
    max_cost_usd: float = Field(default=40.0, ge=0.0)
    model_config_path: Path | None = None
    base_url: str | None = None
    llm_model_name: str | None = None
    api_key_env: str = Field(default="OPENAI_API_KEY", min_length=1)
    reasoning_effort: str | None = None
    service_tier: str | None = None
    temperature: float = Field(default=1.0, ge=0.0, le=2.0)
    seed: int | None = Field(default=7, ge=0)
    max_tokens: int = Field(default=128_000, ge=1)
    request_timeout_s: float = Field(default=660.0, gt=0.0)
    llm_concurrency: int = Field(default=100, ge=1)
    shell_concurrency: int = Field(default=8, ge=1)


class StudyModeSummary(BaseModel):
    """One mode's run inside an evaluation study."""

    model_config = ConfigDict(extra="forbid")

    output: Path
    report: Path
    tasks: int = Field(ge=0)
    attempts: int = Field(ge=0)
    cost_usd: float = Field(ge=0.0)


class StudySummary(BaseModel):
    """The JSON summary ``eval-study`` prints."""

    model_config = ConfigDict(extra="forbid")

    command: str = "eval-study"
    release: Path
    prompt_only: Path
    modes: dict[str, StudyModeSummary]
    report: Path
    total_cost_usd: float = Field(ge=0.0)
    review_command: str


def build_generator(root: Path, output: Path) -> Path:
    """Build the generator binary into ``output`` and return its path."""

    output.parent.mkdir(parents=True, exist_ok=True)
    try:
        completed = subprocess.run(
            ["go", "build", "-o", str(output), "."],
            cwd=root / "generator",
            check=False,
            text=True,
            capture_output=True,
        )
    except FileNotFoundError as error:
        raise SystemExit(
            "cannot find the Go toolchain; install Go or pass --generator"
        ) from error
    if completed.returncode != 0:
        raise SystemExit(
            "cannot build the generator:\n" + completed.stdout + completed.stderr
        )
    return output


def prompt_only(generator: Path, release: Path, output: Path, root: Path) -> Path:
    """Write the answer-free prompt-only view of a release."""

    output.parent.mkdir(parents=True, exist_ok=True)
    run_checked(
        [
            str(generator),
            "eval",
            "prompt-only",
            "--release",
            str(release),
            "--out",
            str(output),
        ],
        root,
        dict(os.environ),
    )
    return output


def choose_split(prompt_only_path: Path, requested: str | None) -> str:
    """Return the requested split, or the split with the most rows."""

    if requested is not None:
        return requested
    table = pq.read_table(prompt_only_path, columns=["split"])
    counts = Counter(table.column("split").to_pylist())
    if not counts:
        raise SystemExit(f"prompt-only view {prompt_only_path} has no rows")
    if "test" in counts:
        return "test"
    return counts.most_common(1)[0][0]


def write_model_config(path: Path, request: EvaluationRequest) -> Path:
    """Write a model configuration for an OpenAI-compatible endpoint."""

    document: dict[str, Any] = {
        "base_url": request.base_url,
        "model": request.llm_model_name,
        "api_key_env": request.api_key_env,
        "temperature": request.temperature,
        "seed": request.seed,
        "max_tokens": request.max_tokens,
        "request_timeout_s": request.request_timeout_s,
    }
    if request.reasoning_effort is not None:
        document["reasoning_effort"] = request.reasoning_effort
    if request.service_tier is not None:
        document["service_tier"] = request.service_tier
    path.parent.mkdir(parents=True, exist_ok=True)
    path.write_text(yaml.safe_dump(document, sort_keys=True), encoding="utf-8")
    return path


def run_evaluation(request: EvaluationRequest, root: Path) -> Path:
    """Run the Python evaluation runner and return its report path."""

    split = choose_split(request.prompt_only, request.split)
    command = [
        sys.executable,
        "-m",
        "eval",
        "run",
        "--prompt-only",
        str(request.prompt_only),
        "--release",
        str(request.release),
        "--split",
        split,
        "--mode",
        request.mode,
        "--trials",
        str(request.trials),
        "--generator",
        str(request.generator),
        "--out",
        str(request.output),
        "--max-cost-usd",
        str(request.max_cost_usd),
    ]
    if request.limit is not None:
        command.extend(["--limit", str(request.limit)])
    if request.mode != HarnessMode.NO_TOOLS:
        if request.mode_env is None:
            raise SystemExit(f"--mode {request.mode} needs --mode-env")
        command.extend(["--mode-env", str(request.mode_env)])
    if request.provider == Provider.SCRIPTED:
        command.extend(["--provider", "scripted"])
    else:
        if request.model_config_path is not None:
            model_config = request.model_config_path
        else:
            if not request.base_url or not request.llm_model_name:
                raise SystemExit(
                    "--provider openai needs --base-url and --model-name, "
                    "or --model-config"
                )
            if request.api_key_env not in os.environ:
                raise SystemExit(
                    f"set {request.api_key_env}, or pass --model-config with an "
                    "endpoint that names its own key variable"
                )
            model_config = write_model_config(request.output / "model.toml", request)
        command.extend(
            [
                "--provider",
                "openai",
                "--model",
                str(model_config),
                "--llm-concurrency",
                str(request.llm_concurrency),
                "--shell-concurrency",
                str(request.shell_concurrency),
            ]
        )
    print(
        f"evaluating split {split} with the {request.provider} provider",
        file=sys.stderr,
        flush=True,
    )
    run_checked(command, root, dict(os.environ))
    return request.output / "report.json"


def _model_config_key_env(path: Path) -> str:
    """Return the API-key variable named by a model configuration."""

    try:
        document = tomllib.loads(path.read_text("utf-8"))
    except OSError as error:
        raise SystemExit(f"cannot read model config {path}: {error}") from error
    except tomllib.TOMLDecodeError as error:
        raise SystemExit(f"model config {path} is not valid TOML: {error}") from error
    name = document.get("api_key_env")
    if not isinstance(name, str) or not name:
        raise SystemExit(f"model config {path} does not name api_key_env")
    return name


def preflight_provider(args: argparse.Namespace) -> None:
    """Fail before any run when the provider cannot authenticate."""

    if Provider(args.provider) is not Provider.OPENAI:
        return
    if args.model_config is not None:
        name = _model_config_key_env(args.model_config)
    else:
        if not args.base_url or not args.model_name:
            raise SystemExit(
                "--provider openai needs --model-config, or --base-url and --model-name"
            )
        name = args.api_key_env
    if not os.environ.get(name):
        raise SystemExit(
            f"{name} is not set; export it before the evaluation. The key is "
            "read from the environment and never written to the run directory."
        )


def _mode_env_path(mode: HarnessMode, args: argparse.Namespace) -> Path | None:
    """Return the prepared environment for one compute mode."""

    if mode is HarnessMode.NO_TOOLS:
        return None
    override = getattr(args, f"{mode.value}_mode_env", None)
    if override is not None:
        return override.expanduser().resolve()
    return (args.mode_env_root / mode.value).expanduser().resolve()


def preflight_study(
    args: argparse.Namespace,
    release: Path,
    mode_envs: dict[HarnessMode, Path | None],
) -> None:
    """Check the study's key, release, and compute environments before running."""

    preflight_provider(args)
    if not release.is_file():
        raise SystemExit(f"release table not found: {release}")
    for mode, path in mode_envs.items():
        if path is None:
            continue
        if not (path / "bin" / "python").is_file():
            raise SystemExit(
                f"{mode.value} needs a prepared mode environment at {path}; "
                "build it once as eval/README.md describes, or pass "
                f"--{mode.value}-mode-env"
            )


def evaluation_request(
    args: argparse.Namespace,
    generator: Path,
    *,
    release: Path,
    prompt_only_path: Path,
    output: Path,
    mode: HarnessMode,
    mode_env: Path | None,
) -> EvaluationRequest:
    """Build one typed request from the shared evaluation flags."""

    return EvaluationRequest(
        release=release,
        prompt_only=prompt_only_path,
        output=output,
        generator=generator,
        provider=Provider(args.provider),
        mode=mode,
        mode_env=mode_env,
        split=args.split,
        trials=args.trials,
        limit=args.limit,
        max_cost_usd=args.max_cost_usd,
        model_config_path=args.model_config,
        base_url=args.base_url,
        llm_model_name=args.model_name,
        api_key_env=args.api_key_env,
        reasoning_effort=args.reasoning_effort,
        service_tier=args.service_tier,
        temperature=args.temperature,
        seed=args.seed,
        max_tokens=args.max_tokens,
        request_timeout_s=args.request_timeout_s,
        llm_concurrency=args.llm_concurrency,
        shell_concurrency=args.shell_concurrency,
    )


def evaluation_request_from_args(
    args: argparse.Namespace, generator: Path
) -> EvaluationRequest:
    """Build the typed request from the evaluation flags."""

    return evaluation_request(
        args,
        generator,
        release=args.release,
        prompt_only_path=args.prompt_only or Path(),
        output=args.out.resolve() / "eval",
        mode=HarnessMode(args.mode),
        mode_env=args.mode_env,
    )


def _read_manifest(output: Path) -> dict[str, Any]:
    """Read a run's manifest for the study's post-run assertions."""

    path = output / "manifest.json"
    try:
        return json.loads(path.read_text("utf-8"))
    except OSError as error:
        raise SystemExit(f"cannot read evaluation manifest {path}: {error}") from error


def check_matched_tasks(outputs: dict[HarnessMode, Path]) -> None:
    """Fail when the three runs did not select the same task set."""

    manifests = {mode: _read_manifest(output) for mode, output in outputs.items()}
    expected = manifests[HarnessMode.NO_TOOLS].get("task_ids", [])
    for mode, manifest in manifests.items():
        found = manifest.get("task_ids", [])
        if found != expected:
            raise SystemExit(
                f"{mode.value} selected a different task set than no_tools; "
                "the cross-mode report would compare different tasks"
            )


def command_eval(args: argparse.Namespace) -> int:
    """Run the LLM model evaluation against one release."""

    preflight_provider(args)
    output = args.out.resolve()
    output.mkdir(parents=True, exist_ok=True)
    generator = args.generator or build_generator(REPO_ROOT, output / "generator")
    release = args.release.resolve()
    if release.is_dir():
        release = release / "release.parquet"
    if args.prompt_only is None:
        prompt_only_path = prompt_only(
            generator, release, output / "prompt-only.parquet", REPO_ROOT
        )
    else:
        prompt_only_path = args.prompt_only.resolve()
    request = evaluation_request_from_args(args, generator)
    request.release = release
    request.prompt_only = prompt_only_path
    request.generator = generator
    report = run_evaluation(request, REPO_ROOT)
    print(
        json.dumps(
            {
                "command": "eval",
                "release": str(release),
                "prompt_only": str(prompt_only_path),
                "eval_report": str(report),
                "review_command": review_command_line(
                    "--release", release, eval_run=request.output
                ),
            },
            indent=2,
            sort_keys=True,
        )
    )
    return 0


def command_eval_study(args: argparse.Namespace) -> int:
    """Run the three harness modes and build the cross-mode report."""

    output = args.out.resolve()
    release = args.release.resolve()
    if release.is_dir():
        release = release / "release.parquet"
    mode_envs = {mode: _mode_env_path(mode, args) for mode in HarnessMode}
    preflight_study(args, release, mode_envs)
    output.mkdir(parents=True, exist_ok=True)
    generator = args.generator or build_generator(REPO_ROOT, output / "generator")
    if args.prompt_only is None:
        prompt_only_path = prompt_only(
            generator, release, output / "prompt-only.parquet", REPO_ROOT
        )
    else:
        prompt_only_path = args.prompt_only.resolve()
    requests = [
        evaluation_request(
            args,
            generator,
            release=release,
            prompt_only_path=prompt_only_path,
            output=output / mode.value / "eval",
            mode=mode,
            mode_env=mode_envs[mode],
        )
        for mode in HarnessMode
    ]
    reports: dict[HarnessMode, Path] = {}
    outputs: dict[HarnessMode, Path] = {}
    for request in requests:
        print(f"running the {request.mode.value} mode", file=sys.stderr, flush=True)
        reports[request.mode] = run_evaluation(request, REPO_ROOT)
        outputs[request.mode] = request.output
    check_matched_tasks(outputs)
    combined = output / "report.json"
    command = [sys.executable, "-m", "eval", "report"]
    for mode in HarnessMode:
        command.extend(["--run", str(outputs[mode])])
    command.extend(["--out", str(combined)])
    run_checked(command, REPO_ROOT, dict(os.environ))
    combined_report = json.loads(combined.read_text("utf-8"))
    modes = {}
    for mode in HarnessMode:
        manifest = _read_manifest(outputs[mode])
        modes[mode.value] = StudyModeSummary(
            output=outputs[mode],
            report=reports[mode],
            tasks=manifest.get("task_count", 0),
            attempts=manifest.get("attempt_count", 0),
            cost_usd=manifest.get("cost_usd", 0.0),
        )
    summary = StudySummary(
        release=release,
        prompt_only=prompt_only_path,
        modes=modes,
        report=combined,
        total_cost_usd=float(combined_report.get("cost_usd", 0.0)),
        review_command=review_command_line(
            "--release", release, eval_runs=list(outputs.values())
        ),
    )
    print(json.dumps(summary.model_dump(mode="json"), indent=2, sort_keys=True))
    return 0


def add_evaluation_flags(
    parser: argparse.ArgumentParser, *, include_mode: bool = True
) -> None:
    """Add the flags the evaluation runner reads."""

    parser.add_argument(
        "--provider",
        choices=[provider.value for provider in Provider],
        default=Provider.SCRIPTED.value,
    )
    if include_mode:
        parser.add_argument(
            "--mode",
            choices=[mode.value for mode in HarnessMode],
            default=HarnessMode.NO_TOOLS.value,
        )
        parser.add_argument("--mode-env", type=Path)
    parser.add_argument("--split", default=None)
    parser.add_argument("--trials", type=int, default=1)
    parser.add_argument("--limit", type=int)
    parser.add_argument("--max-cost-usd", type=float, default=40.0)
    parser.add_argument("--model-config", type=Path)
    parser.add_argument("--base-url")
    parser.add_argument("--model-name")
    parser.add_argument("--api-key-env", default="OPENAI_API_KEY")
    parser.add_argument("--reasoning-effort")
    parser.add_argument("--service-tier")
    parser.add_argument("--temperature", type=float, default=1.0)
    parser.add_argument("--seed", type=int, default=7)
    parser.add_argument("--max-tokens", type=int, default=128_000)
    parser.add_argument("--request-timeout-s", type=float, default=660.0)
    parser.add_argument("--llm-concurrency", type=int, default=100)
    parser.add_argument("--shell-concurrency", type=int, default=8)


def add_study_flags(parser: argparse.ArgumentParser) -> None:
    """Add the flags ``eval-study`` reads on top of the shared ones."""

    add_evaluation_flags(parser, include_mode=False)
    parser.set_defaults(provider=Provider.OPENAI.value, trials=3, limit=20)
    parser.add_argument(
        "--mode-env-root",
        type=Path,
        default=DEFAULT_MODE_ENV_ROOT,
        help=(
            "directory holding the prepared numpy/ and cadquery/ environments "
            f"(default: {DEFAULT_MODE_ENV_ROOT})"
        ),
    )
    parser.add_argument("--numpy-mode-env", type=Path)
    parser.add_argument("--cadquery-mode-env", type=Path)
