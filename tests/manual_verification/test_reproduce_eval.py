"""Tests for the three-mode evaluation study in the reproduction CLI."""

from __future__ import annotations

import argparse
import json
import sys
from pathlib import Path

import pytest

TOOLS = Path(__file__).resolve().parents[2] / "tools" / "manual-verification"
sys.path.insert(0, str(TOOLS))

import reproduce
import reproduce_eval
import reproduce_review


def test_eval_study_parser_defaults() -> None:
    args = reproduce.parser().parse_args(["eval-study", "--release", "release.parquet"])

    assert args.command == "eval-study"
    assert args.provider == "openai"
    assert args.trials == 3
    assert args.limit == 20
    assert args.mode_env_root == reproduce_eval.DEFAULT_MODE_ENV_ROOT
    assert args.out == reproduce.REPRODUCTION_ROOT / "eval-study"


def test_eval_study_fails_before_running_when_the_key_is_missing(
    tmp_path: Path, monkeypatch: pytest.MonkeyPatch
) -> None:
    model_config = tmp_path / "model.toml"
    model_config.write_text(
        'base_url = "https://example.invalid/v1"\n'
        'model = "model-id"\n'
        'api_key_env = "STUDY_KEY"\n',
        encoding="utf-8",
    )
    args = reproduce.parser().parse_args(
        [
            "eval-study",
            "--release",
            str(tmp_path / "release.parquet"),
            "--model-config",
            str(model_config),
        ]
    )
    monkeypatch.delenv("STUDY_KEY", raising=False)

    with pytest.raises(SystemExit, match="STUDY_KEY"):
        reproduce_eval.command_eval_study(args)


def test_scripted_study_does_not_need_a_key(tmp_path: Path) -> None:
    args = reproduce.parser().parse_args(
        ["eval-study", "--release", str(tmp_path / "release.parquet")]
    )
    args.provider = "scripted"

    reproduce_eval.preflight_provider(args)


def test_eval_study_stops_on_a_missing_mode_environment(tmp_path: Path) -> None:
    release = tmp_path / "release.parquet"
    release.write_text("", encoding="utf-8")
    args = reproduce.parser().parse_args(
        [
            "eval-study",
            "--release",
            str(release),
            "--provider",
            "scripted",
            "--mode-env-root",
            str(tmp_path / "envs"),
        ]
    )
    mode_envs = {
        reproduce_eval.HarnessMode.NO_TOOLS: None,
        reproduce_eval.HarnessMode.NUMPY: tmp_path / "envs" / "numpy",
        reproduce_eval.HarnessMode.CADQUERY: tmp_path / "envs" / "cadquery",
    }

    with pytest.raises(SystemExit, match="numpy"):
        reproduce_eval.preflight_study(args, release, mode_envs)


def _study_args(tmp_path: Path) -> argparse.Namespace:
    release = tmp_path / "release.parquet"
    release.write_text("", encoding="utf-8")
    for mode in ("numpy", "cadquery"):
        interpreter = tmp_path / "envs" / mode / "bin" / "python"
        interpreter.parent.mkdir(parents=True)
        interpreter.write_text("", encoding="utf-8")
    return reproduce.parser().parse_args(
        [
            "eval-study",
            "--release",
            str(release),
            "--provider",
            "scripted",
            "--out",
            str(tmp_path / "study"),
            "--mode-env-root",
            str(tmp_path / "envs"),
            "--trials",
            "2",
            "--limit",
            "4",
        ]
    )


def _install_study_fakes(
    monkeypatch: pytest.MonkeyPatch,
    requests: list[reproduce_eval.EvaluationRequest],
    task_sets: dict[str, list[str]] | None = None,
) -> list[list[str]]:
    commands: list[list[str]] = []

    def build_generator(root: Path, output: Path) -> Path:
        output.write_text("", encoding="utf-8")
        return output

    def write_prompt_only(
        generator: Path, release: Path, output: Path, root: Path
    ) -> Path:
        output.write_text("", encoding="utf-8")
        return output

    def evaluate(request: reproduce_eval.EvaluationRequest, root: Path) -> Path:
        requests.append(request)
        request.output.mkdir(parents=True)
        task_ids = (task_sets or {}).get(request.mode.value, ["t1", "t2", "t3", "t4"])
        (request.output / "manifest.json").write_text(
            json.dumps(
                {
                    "task_ids": task_ids,
                    "task_count": len(task_ids),
                    "attempt_count": len(task_ids) * request.trials,
                    "cost_usd": 0.5,
                }
            ),
            encoding="utf-8",
        )
        report = request.output / "report.json"
        report.write_text("{}", encoding="utf-8")
        return report

    def checked(command: list[str], root: Path, env: dict[str, str]) -> None:
        commands.append(command)
        if "report" in command:
            output = Path(command[command.index("--out") + 1])
            output.write_text(json.dumps({"cost_usd": 1.5}), encoding="utf-8")

    monkeypatch.setattr(reproduce_eval, "build_generator", build_generator)
    monkeypatch.setattr(reproduce_eval, "prompt_only", write_prompt_only)
    monkeypatch.setattr(reproduce_eval, "run_evaluation", evaluate)
    monkeypatch.setattr(reproduce_eval, "run_checked", checked)
    return commands


def test_eval_study_runs_each_mode_and_builds_the_combined_report(
    tmp_path: Path,
    monkeypatch: pytest.MonkeyPatch,
    capsys: pytest.CaptureFixture[str],
) -> None:
    args = _study_args(tmp_path)
    requests: list[reproduce_eval.EvaluationRequest] = []
    commands = _install_study_fakes(monkeypatch, requests)

    assert reproduce_eval.command_eval_study(args) == 0

    assert [request.mode for request in requests] == [
        reproduce_eval.HarnessMode.NO_TOOLS,
        reproduce_eval.HarnessMode.NUMPY,
        reproduce_eval.HarnessMode.CADQUERY,
    ]
    assert len({request.prompt_only for request in requests}) == 1
    assert requests[0].mode_env is None
    assert requests[1].mode_env == tmp_path / "envs" / "numpy"
    assert requests[2].mode_env == tmp_path / "envs" / "cadquery"
    assert [request.output for request in requests] == [
        tmp_path / "study" / "no_tools" / "eval",
        tmp_path / "study" / "numpy" / "eval",
        tmp_path / "study" / "cadquery" / "eval",
    ]
    assert commands[-1].count("--run") == 3
    assert commands[-1][commands[-1].index("--out") + 1] == str(
        tmp_path / "study" / "report.json"
    )

    summary = json.loads(capsys.readouterr().out)
    assert summary["command"] == "eval-study"
    assert set(summary["modes"]) == {"no_tools", "numpy", "cadquery"}
    assert summary["total_cost_usd"] == 1.5
    assert summary["review_command"].count("--eval-run") == 3


def test_eval_study_rejects_mismatched_task_selections(
    tmp_path: Path, monkeypatch: pytest.MonkeyPatch
) -> None:
    args = _study_args(tmp_path)
    requests: list[reproduce_eval.EvaluationRequest] = []
    _install_study_fakes(
        monkeypatch,
        requests,
        task_sets={
            "no_tools": ["t1", "t2"],
            "numpy": ["t1", "t3"],
            "cadquery": ["t1", "t2"],
        },
    )

    with pytest.raises(SystemExit, match="different task set"):
        reproduce_eval.command_eval_study(args)


def test_review_command_can_attach_several_evaluation_runs(tmp_path: Path) -> None:
    runs = [tmp_path / mode / "eval" for mode in ("no_tools", "numpy", "cadquery")]

    command = reproduce_review.review_command_line(
        "--release", tmp_path / "release.parquet", eval_runs=runs
    )

    assert command.count("--eval-run") == 3
    for run in runs:
        assert str(run) in command
