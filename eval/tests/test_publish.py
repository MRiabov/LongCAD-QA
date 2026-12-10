from __future__ import annotations

import hashlib
import json
from pathlib import Path

import pytest

from eval.contracts import (
    ChatMessage,
    Completion,
    Mode,
    ModelConfig,
    RunSelection,
    Split,
    ToolCall,
)
from eval.prompts import load_prompts
from eval.providers.base import ProviderContext
from eval.providers.scripted import ScriptedProvider
from eval.publish import (
    ArmRequest,
    PublicationError,
    PublishRequest,
    publish,
)
from eval.runner import RunRequest, run
from eval.tests.helpers import write_grades, write_prompt_only
from eval.traces import export_traces


def _submit(context: ProviderContext, messages: list[ChatMessage]) -> Completion:
    del messages
    return Completion(
        tool_calls=[
            ToolCall(
                id=f"submit-{context.trial}",
                name="submit_number",
                arguments={"value": 1},
            )
        ]
    )


def _make_run(
    tmp_path: Path,
    name: str,
    meanings: list[str],
    *,
    mode: Mode = Mode.NO_TOOLS,
    trials: int = 1,
    model: str = "scripted",
    prefix: str = "test",
) -> Path:
    tasks = [
        {
            "task_id": f"cadqatask:{prefix}-{index}",
            "split": "test",
            "answer_meaning": meaning,
            "answer_format": "number",
        }
        for index, meaning in enumerate(meanings)
    ]
    prompt_path = tmp_path / f"{name}-prompt.parquet"
    write_prompt_only(prompt_path, tasks)
    request = RunRequest(
        prompt_only_path=prompt_path,
        release_path=None,
        mode=mode,
        model=ModelConfig(
            base_url="scripted://", model=model, api_key_env="SCRIPTED"
        ),
        selection=RunSelection(split=Split.TEST, trials=trials),
        output_dir=tmp_path / name,
        provider=ScriptedProvider(_submit),
        prompt_set=load_prompts(),
        max_cost_usd=None,
        code_commit="test",
        mode_env_digest="none",
    )
    run_dir = run(request)
    for trial in range(trials):
        write_grades(
            run_dir.grades_path(trial),
            {
                task["task_id"]: "correct" if index == 0 else "incorrect"
                for index, task in enumerate(tasks)
            },
        )
    return run_dir.root


def _publish(arms: list[tuple[str, Path]], out: Path):
    return publish(
        PublishRequest(
            arms=tuple(
                ArmRequest(sample=sample, run_dir=run_dir)
                for sample, run_dir in arms
            ),
            out=out,
        )
    )


def test_publish_writes_the_layout_and_the_card(tmp_path: Path) -> None:
    run_dir = _make_run(tmp_path, "run", ["position", "count"])
    bundle = _publish([("sample", run_dir)], tmp_path / "bundle")

    trace = (
        bundle.out
        / "eval-traces"
        / "scripted"
        / "sample"
        / "no_tools"
        / "cadqatask:test-0"
        / "trial-000.jsonl"
    )
    assert trace.exists()
    assert (bundle.out / "reports" / "publication.json").exists()
    assert (bundle.out / "reports" / "scripted" / "sample" / "report.json").exists()

    card = (bundle.out / "README.md").read_text("utf-8")
    assert "LongCAD-QA evaluation trajectories" in card
    assert "| `scripted` | `sample` | `no_tools` | 2 | 1 | 2 | 1 | 50.0% |" in card
    assert (bundle.out / "README.md").read_text("utf-8").startswith("---\n")

    summary = json.loads(
        (bundle.out / "reports" / "publication.json").read_text("utf-8")
    )
    assert summary["total_attempts"] == 2
    assert summary["total_correct"] == 1
    assert summary["arms"][0]["tasks"] == 2


def test_distance_tasks_are_not_published(tmp_path: Path) -> None:
    run_dir = _make_run(tmp_path, "run", ["position", "distance"])
    bundle = _publish([("sample", run_dir)], tmp_path / "bundle")

    distance = (
        bundle.out
        / "eval-traces"
        / "scripted"
        / "sample"
        / "no_tools"
        / "cadqatask:test-1"
    )
    assert not distance.exists()
    assert bundle.summary.excluded_task_count == 1
    assert bundle.summary.arms[0].tasks == 1
    assert bundle.summary.arms[0].excluded_tasks == 1
    report = json.loads(
        (
            bundle.out / "reports" / "scripted" / "sample" / "no_tools" / "report.json"
        ).read_text("utf-8")
    )
    assert report["total_tasks"] == 1
    card = (bundle.out / "README.md").read_text("utf-8")
    assert "removed" in card and "1 task(s)" in card


def test_an_infrastructure_failure_is_refused_when_nothing_is_publishable(
    tmp_path: Path,
) -> None:
    run_dir = _make_run(tmp_path, "run", ["position"])
    attempts = run_dir / "attempts.jsonl"
    lines = [json.loads(line) for line in attempts.read_text("utf-8").splitlines()]
    lines[0]["status"] = "infrastructure_failure"
    attempts.write_text(
        "".join(json.dumps(line, sort_keys=True) + "\n" for line in lines),
        encoding="utf-8",
    )
    with pytest.raises(PublicationError, match="no publishable attempts"):
        _publish([("sample", run_dir)], tmp_path / "bundle")


def test_a_repeated_arm_is_refused(tmp_path: Path) -> None:
    run_dir = _make_run(tmp_path, "run", ["position"])
    with pytest.raises(PublicationError, match="named twice"):
        _publish(
            [("sample", run_dir), ("sample", run_dir)],
            tmp_path / "bundle",
        )


def test_an_incomplete_run_is_refused(tmp_path: Path) -> None:
    run_dir = _make_run(tmp_path, "run", ["position"])
    manifest_path = run_dir / "manifest.json"
    manifest = json.loads(manifest_path.read_text("utf-8"))
    manifest["status"] = "stopped"
    manifest_path.write_text(json.dumps(manifest), encoding="utf-8")
    with pytest.raises(PublicationError, match="not complete"):
        _publish([("sample", run_dir)], tmp_path / "bundle")


def test_the_trace_bytes_are_deterministic(tmp_path: Path) -> None:
    run_dir = _make_run(tmp_path, "run", ["position", "count"], trials=2)
    first = _publish([("sample", run_dir)], tmp_path / "first")
    second = _publish([("sample", run_dir)], tmp_path / "second")

    def digests(root: Path) -> dict[str, str]:
        return {
            str(path.relative_to(root)): hashlib.sha256(
                path.read_bytes()
            ).hexdigest()
            for path in sorted(root.rglob("*.jsonl"))
        }

    assert digests(first.out) == digests(second.out)
    assert len(digests(first.out)) == 4


def test_a_task_only_one_model_ran_is_not_published(tmp_path: Path) -> None:
    wide = _make_run(tmp_path, "wide", ["position", "count"], model="alpha")
    narrow = _make_run(tmp_path, "narrow", ["position"], model="beta")
    bundle = _publish([("sample", wide), ("sample", narrow)], tmp_path / "bundle")

    extra = (
        bundle.out
        / "eval-traces"
        / "alpha"
        / "sample"
        / "no_tools"
        / "cadqatask:test-1"
    )
    assert not extra.exists()
    assert (bundle.out / "eval-traces" / "alpha" / "sample" / "no_tools"
            / "cadqatask:test-0" / "trial-000.jsonl").exists()
    assert bundle.summary.out_of_sample_task_count == 1
    assert bundle.summary.total_attempts == 2
    by_arm = {arm.model: arm for arm in bundle.summary.arms}
    assert by_arm["alpha"].tasks == 1 and by_arm["alpha"].excluded_tasks == 1
    assert by_arm["beta"].tasks == 1 and by_arm["beta"].excluded_tasks == 0
    card = (bundle.out / "README.md").read_text("utf-8")
    assert "outside that shared sample" in card and "1 task(s) here fell" in card


def test_runs_with_no_shared_task_are_refused(tmp_path: Path) -> None:
    alpha = _make_run(tmp_path, "alpha", ["position"], model="alpha", prefix="a")
    beta = _make_run(tmp_path, "beta", ["position"], model="beta", prefix="b")
    with pytest.raises(PublicationError, match="share no task"):
        _publish([("sample", alpha), ("sample", beta)], tmp_path / "bundle")


def test_the_filtered_export_drops_attempts(tmp_path: Path) -> None:
    run_dir = _make_run(tmp_path, "run", ["position"])
    out = tmp_path / "traces"
    from eval.runs import RunDirectory

    exported = export_traces(RunDirectory(run_dir), out=out, keep=lambda attempt: False)
    assert exported.sessions == 0
    assert not list(out.rglob("*.jsonl"))
