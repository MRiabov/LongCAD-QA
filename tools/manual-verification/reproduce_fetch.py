"""Fetch a published LongCAD-QA release for a read-only review.

This is the fetch half of the reproduction CLI. The regeneration half
(``quickstart`` and ``dev-sample``) builds a local run and carries the run
sidecars; the fetch half downloads only the release bundle, verifies the
release table hash, and leaves the browser in its read-only view.

The published repository is a Hugging Face dataset repository. The downloader
uses only the standard library, so a reviewer who only reads the release does
not need the evaluation or CAD extras for the fetch itself.

This is a manual-verification devtool. The generator never imports it.
"""

from __future__ import annotations

import argparse
import hashlib
import json
import os
import shlex
import shutil
import sys
import urllib.error
import urllib.parse
import urllib.request
from collections.abc import Callable
from pathlib import Path
from typing import Any

from pydantic import BaseModel, ConfigDict, Field

DEFAULT_REPO = "MRiabov/cadqa-repro"
DEFAULT_REVISION = "main"
DEFAULT_TRACES_PREFIX = "eval-traces"
HF_DATASET = "https://huggingface.co/datasets"
HF_API = "https://huggingface.co/api/datasets"
USER_AGENT = "cadqa-reproduce/0.1"
DOWNLOAD_TIMEOUT_S = 120.0

REQUIRED_FILES = ("release.parquet", "manifest.json")
OPTIONAL_FILES = (
    "prompt-only.parquet",
    "dataset-card.md",
    "failures.parquet",
    "family-split-registry.parquet",
    "absence-ledger.parquet",
    "residual-ledger.parquet",
    "task-provenance.parquet",
)


class FetchRequest(BaseModel):
    """One published-release download."""

    model_config = ConfigDict(frozen=True)

    repo: str = Field(min_length=1, max_length=200)
    revision: str = Field(min_length=1, max_length=200)
    prefix: str = Field(default="", max_length=200)
    traces_prefix: str = Field(
        default=DEFAULT_TRACES_PREFIX, min_length=1, max_length=200
    )
    output: Path
    with_traces: bool = False
    force: bool = False

    @property
    def release_prefix(self) -> str:
        """The repository directory that holds the release files."""

        return self.prefix.strip("/")


class FetchTarget(BaseModel):
    """One file the fetch reads from the repository."""

    model_config = ConfigDict(frozen=True)

    name: str = Field(min_length=1, max_length=200)
    remote_path: str = Field(min_length=1, max_length=400)
    local_path: Path
    required: bool


class FetchedFile(BaseModel):
    """One downloaded release-bundle file."""

    model_config = ConfigDict(frozen=True)

    name: str = Field(min_length=1, max_length=200)
    path: Path
    size_bytes: int = Field(ge=0)
    sha256: str = Field(min_length=64, max_length=64)


class FetchSummary(BaseModel):
    """The JSON document the fetch command prints."""

    model_config = ConfigDict(frozen=True)

    command: str = Field(default="fetch", min_length=1)
    repo: str = Field(min_length=1, max_length=200)
    revision: str = Field(min_length=1, max_length=200)
    output: Path
    release: Path
    manifest: Path
    prompt_only: Path | None = None
    dataset_card: Path | None = None
    failures: Path | None = None
    family_split_registry: Path | None = None
    absence_ledger: Path | None = None
    residual_ledger: Path | None = None
    task_provenance: Path | None = None
    traces: Path | None = None
    evaluation_trace_file_count: int = Field(default=0, ge=0)
    release_table_sha256: str = Field(min_length=64, max_length=64)
    files: list[FetchedFile] = Field(default_factory=list)
    review_command: str = Field(min_length=1)
    verify_command: str = Field(min_length=1)
    eval_command: str = Field(min_length=1)


def fetch_plan(request: FetchRequest) -> list[FetchTarget]:
    """Return the required and optional files one fetch tries to download."""

    entries = [(name, True) for name in REQUIRED_FILES]
    entries.extend((name, False) for name in OPTIONAL_FILES)
    return [
        FetchTarget(
            name=name,
            remote_path=(
                f"{request.release_prefix}/{name}" if request.release_prefix else name
            ),
            local_path=request.output / name,
            required=required,
        )
        for name, required in entries
    ]


def remote_file_url(repo: str, revision: str, remote_path: str) -> str:
    """Return the Hugging Face resolve URL for one repository file."""

    quoted_revision = urllib.parse.quote(revision, safe="")
    quoted_path = urllib.parse.quote(remote_path, safe="/")
    return f"{HF_DATASET}/{repo}/resolve/{quoted_revision}/{quoted_path}"


def remote_tree_url(repo: str, revision: str, prefix: str) -> str:
    """Return the Hugging Face tree API URL for one repository prefix."""

    quoted_revision = urllib.parse.quote(revision, safe="")
    url = f"{HF_API}/{repo}/tree/{quoted_revision}"
    if prefix:
        url += "/" + urllib.parse.quote(prefix, safe="/")
    return url + "?recursive=true"


def request_for(url: str) -> urllib.request.Request:
    """Build one authenticated request when the environment names a token."""

    headers = {"User-Agent": USER_AGENT}
    token = os.environ.get("HF_TOKEN")
    if token:
        headers["Authorization"] = f"Bearer {token}"
    return urllib.request.Request(url, headers=headers)


def download_file(url: str, destination: Path, *, force: bool) -> bool:
    """Download one file, skipping an existing copy unless ``force`` is set."""

    if destination.exists() and not force:
        return True
    destination.parent.mkdir(parents=True, exist_ok=True)
    temporary = destination.with_name(destination.name + ".part")
    try:
        with (
            urllib.request.urlopen(
                request_for(url), timeout=DOWNLOAD_TIMEOUT_S
            ) as response,
            temporary.open("wb") as target,
        ):
            shutil.copyfileobj(response, target)
        temporary.replace(destination)
        return True
    except urllib.error.HTTPError as error:
        temporary.unlink(missing_ok=True)
        if error.code == 404:
            return False
        raise SystemExit(f"download {url} failed: HTTP {error.code}") from error
    except OSError as error:
        temporary.unlink(missing_ok=True)
        raise SystemExit(f"download {url} failed: {error}") from error


def list_remote_files(repo: str, revision: str, prefix: str) -> list[str]:
    """List every file under one repository prefix, recursively."""

    url = remote_tree_url(repo, revision, prefix)
    try:
        with urllib.request.urlopen(
            request_for(url), timeout=DOWNLOAD_TIMEOUT_S
        ) as response:
            payload = json.load(response)
    except urllib.error.HTTPError as error:
        if error.code == 404:
            return []
        raise SystemExit(f"list {url} failed: HTTP {error.code}") from error
    except OSError as error:
        raise SystemExit(f"list {url} failed: {error}") from error
    if not isinstance(payload, list):
        raise SystemExit(f"list {url} returned an unexpected document")
    return [
        entry["path"]
        for entry in payload
        if isinstance(entry, dict)
        and entry.get("type") == "file"
        and isinstance(entry.get("path"), str)
    ]


def local_path_for(output: Path, remote_path: str) -> Path:
    """Map one remote path into the output tree without escaping it."""

    root = output.resolve()
    candidate = (output / remote_path).resolve()
    if not candidate.is_relative_to(root):
        raise SystemExit(f"refusing to write outside {output}: {remote_path}")
    return candidate


def sha256_file(path: Path) -> str:
    """Return the SHA-256 of one file."""

    digest = hashlib.sha256()
    with path.open("rb") as stream:
        for chunk in iter(lambda: stream.read(1024 * 1024), b""):
            digest.update(chunk)
    return digest.hexdigest()


def release_hash_from_manifest(manifest: dict[str, Any]) -> str | None:
    """Return the release table hash the manifest records, or none."""

    for key in ("release_table_sha256", "release_table_file_sha256"):
        value = manifest.get(key)
        if isinstance(value, str):
            digest = value.removeprefix("sha256:").strip()
            if digest:
                return digest
    return None


def verify_release_hash(release: Path, manifest: dict[str, Any]) -> str:
    """Check the release table against the manifest's recorded hash."""

    expected = release_hash_from_manifest(manifest)
    if expected is None:
        raise SystemExit(
            f"{release.parent / 'manifest.json'} names no release table hash"
        )
    actual = sha256_file(release)
    if actual != expected:
        raise SystemExit(
            f"release hash mismatch for {release}: manifest {expected}, file {actual}"
        )
    return actual


def verification_commands(release: Path) -> tuple[str, str]:
    """Return the review and verify commands for one downloaded release."""

    executable = ["uv", "run", "python", "tools/manual-verification/reproduce.py"]
    review = shlex.join([*executable, "review", "--release", str(release)])
    verify = shlex.join([*executable, "verify", "--release", str(release)])
    return review, verify


def evaluation_command(release: Path, prompt_only: Path | None) -> str:
    """Return a runnable scripted evaluation command for one release."""

    parts = [
        "uv",
        "run",
        "python",
        "tools/manual-verification/reproduce.py",
        "eval",
        "--release",
        str(release),
    ]
    if prompt_only is not None:
        parts.extend(["--prompt-only", str(prompt_only)])
    parts.extend(["--provider", "scripted", "--limit", "5"])
    return shlex.join(parts)


def optional_path(output: Path, name: str) -> Path | None:
    """Return one optional downloaded file, or none when it is absent."""

    path = output / name
    return path if path.is_file() else None


def command_fetch(args: argparse.Namespace) -> int:
    """Download a published release and print the reviewer commands."""

    request = FetchRequest(
        repo=args.repo,
        revision=args.revision,
        prefix=args.prefix,
        traces_prefix=args.traces_prefix,
        output=args.out.resolve(),
        with_traces=args.with_traces,
        force=args.force,
    )
    request.output.mkdir(parents=True, exist_ok=True)
    files: list[FetchedFile] = []
    for target in fetch_plan(request):
        url = remote_file_url(request.repo, request.revision, target.remote_path)
        print(f"downloading {url}", file=sys.stderr, flush=True)
        present = download_file(url, target.local_path, force=request.force)
        if not present:
            if target.required:
                raise SystemExit(
                    f"required file {target.remote_path} is missing from "
                    f"{request.repo}@{request.revision}"
                )
            continue
        files.append(
            FetchedFile(
                name=target.name,
                path=target.local_path,
                size_bytes=target.local_path.stat().st_size,
                sha256=sha256_file(target.local_path),
            )
        )
    manifest_path = request.output / "manifest.json"
    manifest = json.loads(manifest_path.read_text(encoding="utf-8"))
    release = request.output / "release.parquet"
    release_hash = verify_release_hash(release, manifest)
    traces: Path | None = None
    evaluation_trace_count = 0
    if request.with_traces:
        traces = request.output / request.traces_prefix.strip("/")
        remote_files = list_remote_files(
            request.repo, request.revision, request.traces_prefix.strip("/")
        )
        if not remote_files:
            print(
                f"no files under {request.traces_prefix}; traces were not fetched",
                file=sys.stderr,
                flush=True,
            )
        for remote_path in remote_files:
            destination = local_path_for(request.output, remote_path)
            url = remote_file_url(request.repo, request.revision, remote_path)
            print(f"downloading {url}", file=sys.stderr, flush=True)
            download_file(url, destination, force=request.force)
            evaluation_trace_count += 1
    prompt_only = optional_path(request.output, "prompt-only.parquet")
    review_command, verify_command = verification_commands(release)
    summary = FetchSummary(
        repo=request.repo,
        revision=request.revision,
        output=request.output,
        release=release,
        manifest=manifest_path,
        prompt_only=prompt_only,
        dataset_card=optional_path(request.output, "dataset-card.md"),
        failures=optional_path(request.output, "failures.parquet"),
        family_split_registry=optional_path(
            request.output, "family-split-registry.parquet"
        ),
        absence_ledger=optional_path(request.output, "absence-ledger.parquet"),
        residual_ledger=optional_path(request.output, "residual-ledger.parquet"),
        task_provenance=optional_path(request.output, "task-provenance.parquet"),
        traces=traces,
        evaluation_trace_file_count=evaluation_trace_count,
        release_table_sha256=release_hash,
        files=files,
        review_command=review_command,
        verify_command=verify_command,
        eval_command=evaluation_command(release, prompt_only),
    )
    print(json.dumps(summary.model_dump(mode="json"), indent=2, sort_keys=True))
    return 0


def add_fetch_flags(parser: argparse.ArgumentParser) -> None:
    """Add the published-release flags to the fetch parser."""

    parser.add_argument(
        "--repo",
        default=DEFAULT_REPO,
        help=f"Hugging Face dataset repository (default: {DEFAULT_REPO})",
    )
    parser.add_argument(
        "--revision",
        default=DEFAULT_REVISION,
        help="repository revision; pin a commit or tag for a reproducible fetch",
    )
    parser.add_argument(
        "--prefix",
        default="",
        help="repository subdirectory that holds the release files",
    )
    parser.add_argument(
        "--with-traces",
        action="store_true",
        help="download the published evaluation traces as well",
    )
    parser.add_argument(
        "--traces-prefix",
        default=DEFAULT_TRACES_PREFIX,
        help=f"repository prefix for the traces (default: {DEFAULT_TRACES_PREFIX})",
    )
    parser.add_argument(
        "--force",
        action="store_true",
        help="re-download files that already exist",
    )


def add_fetch_command(
    subparsers: Any,
    add_output_flag: Callable[[argparse.ArgumentParser, str], None],
) -> None:
    """Register the fetch subcommand on the reproduction parser."""

    fetch = subparsers.add_parser(
        "fetch", help="download a published release for a read-only review"
    )
    add_output_flag(fetch, "fetch")
    add_fetch_flags(fetch)
    fetch.set_defaults(handler=command_fetch)
