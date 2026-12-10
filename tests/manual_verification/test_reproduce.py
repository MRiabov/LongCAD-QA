"""Tests for the reproduction CLI's inputs, summary, and defaults."""

from __future__ import annotations

import hashlib
import http.server
import json
import os
import sys
import threading
import urllib.parse
from pathlib import Path
from typing import override

import pyarrow as pa
import pyarrow.parquet as pq
import pytest
import yaml

TOOLS = Path(__file__).resolve().parents[2] / "tools" / "manual-verification"
sys.path.insert(0, str(TOOLS))

import reproduce
import reproduce_fetch
import reproduce_pool
import reproduce_review


def test_load_pipeline_pool_names_the_three_fixture_programs() -> None:
    pool = reproduce_pool.load_pipeline_pool()

    assert len(pool.programs) == 3
    assert len({program.cadevolve_id for program in pool.programs}) == 3
    assert all(len(program.program_sha256) == 64 for program in pool.programs)


def test_write_pipeline_inputs_replicates_the_end_to_end_seam(tmp_path: Path) -> None:
    pool = reproduce_pool.load_pipeline_pool()
    inputs = reproduce_pool.write_pipeline_inputs(pool, tmp_path / "inputs")

    table = pq.read_table(inputs.external_dataset)
    assert table.num_rows == 3
    assert table.column("source_id").to_pylist() == [
        program.cadevolve_id for program in pool.programs
    ]
    metadata = table.schema.metadata
    assert metadata[b"cadqa.cache_revision"] == pool.cache_revision.encode()

    selection = yaml.safe_load(inputs.selection_policy.read_text("utf-8"))
    assert selection == pool.selection_policy

    coverage = json.loads(inputs.coverage_fixtures.read_text("utf-8"))
    assert coverage["pool_row_count"] == 3
    assert [program["source_id"] for program in coverage["programs"]] == [
        program.cadevolve_id for program in pool.programs[1:]
    ]
    assert inputs.plan_seed == 7
    assert inputs.release_seed == 11


def test_pinned_pool_manifest_is_unique_and_complete() -> None:
    manifest = reproduce_pool.PoolManifest.model_validate_json(
        reproduce_pool.DEV_SAMPLE_POOL.read_text("utf-8")
    )

    assert len(manifest.rows) == 100
    assert len({row.cadevolve_id for row in manifest.rows}) == 100
    assert len({row.row_group for row in manifest.rows}) > 1
    assert manifest.hf_revision == reproduce_pool.CAD_EVOLVE_REVISION
    assert manifest.cache_revision == reproduce_pool.DEFAULT_CACHE_REVISION
    assert all(row.normalized_source_code_hash for row in manifest.rows)


def test_dev_sample_selection_requires_the_coverage_fixtures() -> None:
    policy = yaml.safe_load(reproduce_pool.DEV_SAMPLE_SELECTION.read_text("utf-8"))
    manifest = reproduce_pool.PoolManifest.model_validate_json(
        reproduce_pool.DEV_SAMPLE_POOL.read_text("utf-8")
    )
    pinned = {row.cadevolve_id for row in manifest.rows}

    assert policy["required_ids"]
    assert set(policy["required_ids"]).issubset(pinned)
    assert policy["active_count"] == 100
    assert policy["usable_floor"] == 50


def test_choose_split_prefers_test_then_the_largest_split(tmp_path: Path) -> None:
    asked = tmp_path / "asked.parquet"
    pq.write_table(pa.table({"split": ["train"]}), asked)
    assert reproduce.choose_split(asked, "validation") == "validation"

    with_test = tmp_path / "with-test.parquet"
    pq.write_table(pa.table({"split": ["train", "train", "test"]}), with_test)
    assert reproduce.choose_split(with_test, None) == "test"

    no_test = tmp_path / "no-test.parquet"
    pq.write_table(pa.table({"split": ["train", "validation", "validation"]}), no_test)
    assert reproduce.choose_split(no_test, None) == "validation"


def test_summarize_release_reads_the_table_and_manifest(tmp_path: Path) -> None:
    release_directory = tmp_path / "release" / "cadqarel:test"
    release_directory.mkdir(parents=True)
    pq.write_table(
        pa.table(
            {
                "task_id": ["a", "b", "c"],
                "split": ["train", "train", "test"],
                "answer_format": ["number", "integer", "number"],
                "task_reasoning_step_count": [1, 2, 2],
            }
        ),
        release_directory / "release.parquet",
    )
    (release_directory / "manifest.json").write_text(
        json.dumps(
            {
                "release_id": "cadqarel:test",
                "task_count": 3,
                "failure_count": 1,
            }
        ),
        encoding="utf-8",
    )

    summary = reproduce.summarize_release(release_directory / "release.parquet", None)

    assert summary.release_id == "cadqarel:test"
    assert summary.row_count == 3
    assert summary.distinct_task_count == 3
    assert summary.task_count == 3
    assert summary.failure_count == 1
    assert summary.split_counts == {"train": 2, "test": 1}
    assert summary.answer_format_counts == {"number": 2, "integer": 1}
    assert summary.task_reasoning_step_counts == {"1": 1, "2": 2}


def test_generator_run_command_carries_the_mode_and_cache_choice(
    tmp_path: Path,
) -> None:
    command = reproduce.generator_run_command(
        generator=tmp_path / "generator",
        runs_root=tmp_path / "runs",
        external_dataset=tmp_path / "pool.parquet",
        external_dataset_revision="sha256:test",
        selection_policy=tmp_path / "selection.yaml",
        coverage_fixtures=tmp_path / "coverage.json",
        cache_dir=None,
        plan_seed=7,
        release_seed=7,
        jobs=8,
        dev_sample=True,
    )

    assert "--dev-sample" in command
    assert "--no-cache" in command
    assert "--scope" in command
    assert command[command.index("--scope") + 1] == "p0"
    assert command[command.index("--jobs") + 1] == "8"
    # The tool leaves --cadquery-jobs unset, so the generator's four-child
    # default applies.
    assert "--cadquery-jobs" not in command


def test_parser_defaults_point_at_the_reproduction_root(
    tmp_path: Path,
) -> None:
    args = reproduce.parser().parse_args(
        ["quickstart", "--out", str(tmp_path / "quickstart")]
    )
    assert args.command == "quickstart"
    assert args.out == tmp_path / "quickstart"

    args = reproduce.parser().parse_args(["verify", "--release", "release.parquet"])
    assert args.command == "verify"


def test_dev_sample_defaults_to_the_host_logical_cpu_count(
    tmp_path: Path,
) -> None:
    args = reproduce.parser().parse_args(
        ["dev-sample", "--out", str(tmp_path / "dev-sample")]
    )
    assert args.jobs == (os.cpu_count() or 1)


def test_fetch_parser_defaults(tmp_path: Path) -> None:
    args = reproduce.parser().parse_args(["fetch", "--out", str(tmp_path / "fetch")])

    assert args.command == "fetch"
    assert args.repo == reproduce_fetch.DEFAULT_REPO
    assert args.revision == reproduce_fetch.DEFAULT_REVISION
    assert args.prefix == ""
    assert args.with_traces is False
    assert args.traces_prefix == reproduce_fetch.DEFAULT_TRACES_PREFIX
    assert args.force is False
    assert args.out == tmp_path / "fetch"


def test_fetch_plan_uses_the_release_prefix(tmp_path: Path) -> None:
    request = reproduce_fetch.FetchRequest(
        repo="owner/repo",
        revision="revision",
        prefix="dev-sample",
        output=tmp_path,
    )
    plan = {target.name: target for target in reproduce_fetch.fetch_plan(request)}

    assert plan["release.parquet"].remote_path == "dev-sample/release.parquet"
    assert plan["release.parquet"].local_path == tmp_path / "release.parquet"
    assert plan["release.parquet"].required is True
    assert plan["prompt-only.parquet"].required is False


def test_release_hash_from_manifest_prefers_the_release_field() -> None:
    first = "a" * 64
    second = "b" * 64

    assert (
        reproduce_fetch.release_hash_from_manifest(
            {"release_table_sha256": first, "release_table_file_sha256": second}
        )
        == first
    )
    assert (
        reproduce_fetch.release_hash_from_manifest(
            {"release_table_file_sha256": f"sha256:{second}"}
        )
        == second
    )
    assert reproduce_fetch.release_hash_from_manifest({}) is None


def test_verify_release_hash_accepts_and_rejects(tmp_path: Path) -> None:
    release = tmp_path / "release.parquet"
    release.write_bytes(b"release payload")
    digest = hashlib.sha256(b"release payload").hexdigest()
    manifest = {"release_table_sha256": digest}

    assert reproduce_fetch.verify_release_hash(release, manifest) == digest

    release.write_bytes(b"changed")
    with pytest.raises(SystemExit):
        reproduce_fetch.verify_release_hash(release, manifest)


def test_local_path_for_refuses_an_escape(tmp_path: Path) -> None:
    output = tmp_path / "fetch"
    output.mkdir()

    assert (
        reproduce_fetch.local_path_for(output, "eval-traces/a.jsonl")
        == output / "eval-traces" / "a.jsonl"
    )
    with pytest.raises(SystemExit):
        reproduce_fetch.local_path_for(output, "../escape.jsonl")


def test_remote_file_url_quotes_revision_and_path() -> None:
    url = reproduce_fetch.remote_file_url(
        "owner/repo", "refs/heads/main", "eval-traces/a b.jsonl"
    )

    assert url == (
        "https://huggingface.co/datasets/owner/repo/resolve/"
        "refs%2Fheads%2Fmain/eval-traces/a%20b.jsonl"
    )


def published_handler(
    directory: Path,
) -> type[http.server.BaseHTTPRequestHandler]:
    """Serve the subset of the Hugging Face dataset API the fetch reads."""

    class Handler(http.server.BaseHTTPRequestHandler):
        def do_GET(self) -> None:
            parsed = urllib.parse.urlparse(self.path)
            parts = parsed.path.split("/")
            if parts[:2] == ["", "datasets"]:
                relative = "/".join(parts[6:])
                file_path = directory / relative
                if file_path.is_file():
                    body = file_path.read_bytes()
                    self.send_response(200)
                    self.send_header("Content-Length", str(len(body)))
                    self.end_headers()
                    self.wfile.write(body)
                else:
                    self.send_error(404)
                return
            if parts[:3] == ["", "api", "datasets"]:
                prefix = "/".join(parts[7:]).strip("/")
                entries = [
                    {"type": "file", "path": path.relative_to(directory).as_posix()}
                    for path in sorted(directory.rglob("*"))
                    if path.is_file()
                    and (
                        not prefix
                        or path.relative_to(directory)
                        .as_posix()
                        .startswith(f"{prefix}/")
                    )
                ]
                body = json.dumps(entries).encode()
                self.send_response(200)
                self.send_header("Content-Type", "application/json")
                self.send_header("Content-Length", str(len(body)))
                self.end_headers()
                self.wfile.write(body)
                return
            self.send_error(404)

        @override
        def log_message(self, format: str, *args: object) -> None:
            return

    return Handler


def test_fetch_downloads_a_published_bundle(
    tmp_path: Path, monkeypatch: pytest.MonkeyPatch, capsys: pytest.CaptureFixture[str]
) -> None:
    published = tmp_path / "published"
    published.mkdir()
    release_bytes = b"published release"
    (published / "release.parquet").write_bytes(release_bytes)
    digest = hashlib.sha256(release_bytes).hexdigest()
    (published / "manifest.json").write_text(
        json.dumps({"release_table_sha256": digest}), encoding="utf-8"
    )
    (published / "prompt-only.parquet").write_bytes(b"prompt")
    (published / "dataset-card.md").write_text("# card\n", encoding="utf-8")
    evaluation_trace = published / "eval-traces" / "task" / "000.jsonl"
    evaluation_trace.parent.mkdir(parents=True)
    evaluation_trace.write_text("{}\n", encoding="utf-8")
    server = http.server.ThreadingHTTPServer(
        ("127.0.0.1", 0), published_handler(published)
    )
    thread = threading.Thread(target=server.serve_forever, daemon=True)
    thread.start()
    monkeypatch.setenv("NO_PROXY", "127.0.0.1,localhost")
    monkeypatch.setenv("no_proxy", "127.0.0.1,localhost")
    try:
        base = f"http://127.0.0.1:{server.server_port}"
        monkeypatch.setattr(reproduce_fetch, "HF_DATASET", f"{base}/datasets")
        monkeypatch.setattr(reproduce_fetch, "HF_API", f"{base}/api/datasets")
        output = tmp_path / "fetch"
        args = reproduce.parser().parse_args(
            [
                "fetch",
                "--repo",
                "owner/repo",
                "--revision",
                "rev",
                "--out",
                str(output),
                "--with-traces",
            ]
        )

        assert reproduce_fetch.command_fetch(args) == 0
    finally:
        server.shutdown()
        server.server_close()
        thread.join(timeout=5)

    summary = json.loads(capsys.readouterr().out)
    assert (output / "release.parquet").read_bytes() == release_bytes
    assert summary["release_table_sha256"] == digest
    assert summary["prompt_only"] == str(output / "prompt-only.parquet")
    assert summary["dataset_card"] == str(output / "dataset-card.md")
    assert summary["traces"] == str(output / "eval-traces")
    assert summary["evaluation_trace_file_count"] == 1
    assert (output / "eval-traces" / "task" / "000.jsonl").is_file()


def test_fetch_summary_reads_a_prepared_bundle(
    tmp_path: Path, monkeypatch: pytest.MonkeyPatch, capsys: pytest.CaptureFixture[str]
) -> None:
    output = tmp_path / "fetch"
    output.mkdir()
    release = output / "release.parquet"
    release.write_bytes(b"release")
    digest = hashlib.sha256(b"release").hexdigest()
    (output / "manifest.json").write_text(
        json.dumps({"release_table_sha256": digest}), encoding="utf-8"
    )
    prompt_only = output / "prompt-only.parquet"
    prompt_only.write_bytes(b"prompt")

    def present(url: str, destination: Path, *, force: bool) -> bool:
        return destination.exists()

    monkeypatch.setattr(reproduce_fetch, "download_file", present)
    args = reproduce.parser().parse_args(["fetch", "--out", str(output)])

    assert reproduce_fetch.command_fetch(args) == 0

    summary = json.loads(capsys.readouterr().out)
    assert summary["release"] == str(release)
    assert summary["release_table_sha256"] == digest
    assert summary["prompt_only"] == str(prompt_only)
    assert summary["traces"] is None
    assert "--release" in summary["review_command"]


def test_fetch_summary_counts_the_traces(
    tmp_path: Path, monkeypatch: pytest.MonkeyPatch, capsys: pytest.CaptureFixture[str]
) -> None:
    output = tmp_path / "fetch"
    output.mkdir()
    release = output / "release.parquet"
    release.write_bytes(b"release")
    digest = hashlib.sha256(b"release").hexdigest()
    (output / "manifest.json").write_text(
        json.dumps({"release_table_sha256": digest}), encoding="utf-8"
    )
    evaluation_trace = output / "eval-traces" / "task" / "000.jsonl"
    evaluation_trace.parent.mkdir(parents=True)
    evaluation_trace.write_text("{}\n", encoding="utf-8")

    def present(url: str, destination: Path, *, force: bool) -> bool:
        return destination.exists()

    def traces(repo: str, revision: str, prefix: str) -> list[str]:
        return ["eval-traces/task/000.jsonl"]

    monkeypatch.setattr(reproduce_fetch, "download_file", present)
    monkeypatch.setattr(reproduce_fetch, "list_remote_files", traces)
    args = reproduce.parser().parse_args(
        ["fetch", "--out", str(output), "--with-traces"]
    )

    assert reproduce_fetch.command_fetch(args) == 0

    summary = json.loads(capsys.readouterr().out)
    assert summary["traces"] == str(output / "eval-traces")
    assert summary["evaluation_trace_file_count"] == 1


def test_evaluation_request_uses_the_built_generator(tmp_path: Path) -> None:
    args = reproduce.parser().parse_args(
        [
            "eval",
            "--release",
            str(tmp_path / "release.parquet"),
            "--provider",
            "scripted",
            "--out",
            str(tmp_path),
        ]
    )
    request = reproduce.evaluation_request_from_args(args, tmp_path / "generator")

    assert request.generator == tmp_path / "generator"
    assert request.output == tmp_path / "eval"
    assert request.provider is reproduce.Provider.SCRIPTED
    assert request.mode is reproduce.HarnessMode.NO_TOOLS


def test_evaluation_request_rejects_a_bad_provider() -> None:
    with pytest.raises(ValueError):
        reproduce.EvaluationRequest(
            release=Path("release.parquet"),
            prompt_only=Path("prompt-only.parquet"),
            output=Path("eval"),
            generator=Path("generator"),
            provider="local",
            mode="no_tools",
            trials=1,
        )


def test_latest_reproduction_run_picks_the_newest_output(tmp_path: Path) -> None:
    older = tmp_path / "quickstart" / "runs" / "run0001"
    newer = tmp_path / "dev-sample" / "runs" / "run0001"
    for path, stamp in ((older, 1_700_000_000), (newer, 1_700_000_100)):
        path.mkdir(parents=True)
        os.utime(path, (stamp, stamp))

    assert reproduce_review.latest_reproduction_run(tmp_path) == newer


def test_latest_reproduction_run_prefers_the_last_written_manifest(
    tmp_path: Path,
) -> None:
    older = tmp_path / "quickstart" / "runs" / "run0001"
    newer = tmp_path / "dev-sample" / "runs" / "run0001"
    for path, stamp in ((older, 1_700_000_000), (newer, 1_700_000_100)):
        path.mkdir(parents=True)
        os.utime(path, (stamp, stamp))
    manifest = older / "run.json"
    manifest.write_text("{}", encoding="utf-8")
    os.utime(manifest, (1_700_000_200, 1_700_000_200))

    assert reproduce_review.latest_reproduction_run(tmp_path) == older


def test_review_target_adds_the_reproduction_evaluation_runs(
    tmp_path: Path, monkeypatch: pytest.MonkeyPatch
) -> None:
    monkeypatch.setattr(reproduce_review, "REPRODUCTION_ROOT", tmp_path)
    run = tmp_path / "dev-sample" / "runs" / "run0001"
    run.mkdir(parents=True)
    eval_run = tmp_path / "dev-sample" / "eval"
    eval_run.mkdir(parents=True)
    (eval_run / "manifest.json").write_text("{}", encoding="utf-8")
    nested = eval_run / "canary"
    nested.mkdir()
    (nested / "manifest.json").write_text("{}", encoding="utf-8")
    shared = tmp_path / "eval" / "eval"
    shared.mkdir(parents=True)
    (shared / "manifest.json").write_text("{}", encoding="utf-8")

    args = reproduce.parser().parse_args(["review", "--run", str(run)])
    target = reproduce_review.review_target_from_args(args)

    assert target.run == run.resolve()
    assert target.eval_runs == [
        eval_run.resolve(),
        nested.resolve(),
        shared.resolve(),
    ]


def test_review_target_adds_the_default_eval_study_runs(
    tmp_path: Path, monkeypatch: pytest.MonkeyPatch
) -> None:
    monkeypatch.setattr(reproduce_review, "REPRODUCTION_ROOT", tmp_path)
    run = tmp_path / "dev-sample" / "runs" / "run0001"
    run.mkdir(parents=True)
    study_runs = []
    for mode in ("no_tools", "numpy", "cadquery"):
        eval_run = tmp_path / "eval-study" / mode / "eval"
        eval_run.mkdir(parents=True)
        (eval_run / "manifest.json").write_text("{}", encoding="utf-8")
        study_runs.append(eval_run.resolve())

    args = reproduce.parser().parse_args(["review", "--run", str(run)])
    target = reproduce_review.review_target_from_args(args)

    assert target.eval_runs == study_runs


def test_review_defaults_to_the_newest_reproduction_run(
    tmp_path: Path, monkeypatch: pytest.MonkeyPatch
) -> None:
    monkeypatch.setattr(reproduce_review, "REPRODUCTION_ROOT", tmp_path)
    run = tmp_path / "quickstart" / "runs" / "run0001"
    run.mkdir(parents=True)

    args = reproduce.parser().parse_args(["review"])
    target = reproduce_review.review_target_from_args(args)

    assert target.run == run.resolve()
    assert target.run is not None


def test_browser_argv_derives_the_graph_and_eval_runs(tmp_path: Path) -> None:
    run = tmp_path / "run0001"
    graph = run / "02c-build-cad-graph" / "parts"
    graph.mkdir(parents=True)
    eval_run = tmp_path / "eval"
    eval_run.mkdir()

    request = reproduce_review.ReviewRequest(
        target=reproduce_review.ReviewTarget(run=run, eval_runs=[eval_run]),
        web_dist=tmp_path / "dist",
        cache_dir=tmp_path / "cache",
        port=8767,
        reviewer_name="reviewer",
    )
    argv = reproduce_review.browser_argv(request)

    assert argv[0:2] == [sys.executable, str(reproduce_review.DATASET_BROWSER)]
    assert argv[argv.index("--run") + 1] == str(run)
    assert argv[argv.index("--graph") + 1] == str(graph)
    assert argv[argv.index("--eval-run") + 1] == str(eval_run)
    assert argv[argv.index("--port") + 1] == "8767"
    assert "--reviewer" in argv
    assert argv[argv.index("--reviewer-name") + 1] == "reviewer"


def test_review_command_line_marks_the_mode(tmp_path: Path) -> None:
    release = tmp_path / "release.parquet"

    owner = reproduce_review.review_command_line("--release", release)
    reviewer = reproduce_review.review_command_line(
        "--release", release, reviewer_mode=True
    )

    assert "--no-reviewer" in owner
    assert "--reviewer" in reviewer
    assert "--reviewer" not in owner.split()


def test_review_parser_has_the_browser_defaults(tmp_path: Path) -> None:
    args = reproduce.parser().parse_args(["review"])

    assert args.command == "review"
    assert args.run is None
    assert args.release is None
    assert not hasattr(args, "oracles")
    assert args.eval_run == []
    assert args.host == "127.0.0.1"
    assert args.port == 8765
    assert args.reviewer is True
    assert args.reviewer_name == reproduce_review.DEFAULT_REVIEWER
    assert args.web_dist == reproduce_review.BROWSER_DIST
    assert args.cache_dir == reproduce_review.BROWSER_CACHE


def test_review_can_disable_reviewer_mode() -> None:
    args = reproduce.parser().parse_args(["review", "--no-reviewer"])

    assert args.reviewer is False


def test_review_refuses_a_gold_oracle_input() -> None:
    with pytest.raises(SystemExit):
        reproduce.parser().parse_args(["review", "--oracles", "records"])
