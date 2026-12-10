"""Write the publication export of one release directory.

The publication export is the bundle that is uploaded to the Hugging Face Hub.
It carries the same rows as the release, with two changes and nothing else:

- every Parquet UUID logical column is rendered as its canonical text, so
  the Hub's dataset viewer can read the table at all;
- columns are ordered reader-first, because the Hub renders columns in schema
  order and there is no card setting for column order.

The contract is ``docs/dataset/implementation/devtools/publication-export.md``,
owned by ``docs/dataset/implementation/pipeline/05-validate-and-export-release/publication-export.md``.
The tool is a manual-verification devtool; the generator never imports it, and
``05`` is expected to write the same files itself.
"""

from __future__ import annotations

import argparse
import hashlib
import json
import shutil
import sys
import uuid
from enum import StrEnum
from pathlib import Path
from typing import Any

import pyarrow as pa
import pyarrow.parquet as pq
from pydantic import BaseModel, ConfigDict, Field

# The reader-first order of every table a release carries. The first columns are
# the question and the answer; identifiers, family ids, and content hashes come
# after them; a large nested evidence struct is last so it does not push the
# readable columns off the first screen.
TABLE_COLUMNS: dict[str, tuple[str, ...]] = {
    "release": (
        "prompt",
        "gold_answer",
        "answer_format",
        "answer_meaning",
        "choices",
        "target_category",
        "task_reasoning_step_count",
        "clue_types",
        "clue_operations",
        "clue_reduction_form_profile",
        "geometry_required",
        "split",
        "scoring_rule",
        "answer_schema_version",
        "task_id",
        "program_id",
        "cadevolve_program_family_id",
        "definition_sha256",
        "prompt_sha256",
        "program_sha256",
        "answer_sha256",
        "answer_evidence",
    ),
    "failures": (
        "reason_code",
        "detail",
        "pipeline_stage",
        "disposition",
        "program_line",
        "program_span",
        "occurrence_count",
        "task_id",
        "program_id",
        "failure_id",
        "input_sha256",
    ),
    "absence-ledger": (
        "subject_kind",
        "subject_identity",
        "deficit_class",
        "reason_code",
        "disposition",
        "evidence",
        "pipeline_stage",
        "run_id",
        "release_id",
        "ledger_id",
        "evidence_sha256",
    ),
    "task-provenance": (
        "task_id",
        "source_label",
        "split",
        "run_id",
        "release_id",
    ),
    "family-split-registry": (
        "cadevolve_program_family_id",
        "split",
    ),
}

# The config name the Hub shows in its dropdown, per table. The split is always
# `rows`: these tables are not Hugging Face splits, and the real
# train/validation/test assignment is the `split` column inside the release.
CONFIG_NAMES: dict[str, str] = {
    "release": "tasks",
    "failures": "failures",
    "absence-ledger": "absence",
    "task-provenance": "provenance",
    "family-split-registry": "families",
}

SPLIT_NAME = "rows"

# The subset the Hub opens first. The viewer orders configs default-first and
# then alphabetically, so without the flag a reader lands on `absence`.
DEFAULT_CONFIG = "tasks"

# The one table whose absence makes a directory not a release.
REQUIRED_TABLE = "release"

# Control documents copied byte for byte; they carry no UUID column.
COPIED_FILES = ("dataset-card.md",)


class SizeCategory(StrEnum):
    """The Hub's row-count buckets, spelled as the Hub spells them."""

    LT_1K = "n<1K"
    LT_10K = "1K<n<10K"
    LT_100K = "10K<n<100K"
    LT_1M = "100K<n<1M"
    GT_1M = "n>1M"


class PublicationTable(BaseModel):
    """One table in the publication export."""

    model_config = ConfigDict(frozen=True)

    name: str = Field(min_length=1)
    config_name: str = Field(min_length=1)
    columns: tuple[str, ...] = Field(min_length=1)


class PublicationExport(BaseModel):
    """The written publication directory, as the tool reports it."""

    model_config = ConfigDict(frozen=True)

    release_dir: Path
    output: Path
    tables: tuple[PublicationTable, ...]
    task_count: int = Field(ge=0)
    size_category: SizeCategory


def size_category(task_count: int) -> SizeCategory:
    """The Hub bucket for a task count."""

    if task_count < 1_000:
        return SizeCategory.LT_1K
    if task_count < 10_000:
        return SizeCategory.LT_10K
    if task_count < 100_000:
        return SizeCategory.LT_100K
    if task_count < 1_000_000:
        return SizeCategory.LT_1M
    return SizeCategory.GT_1M


def sha256_file(path: Path) -> str:
    """Return the SHA-256 of one file."""

    digest = hashlib.sha256()
    with path.open("rb") as stream:
        for chunk in iter(lambda: stream.read(1024 * 1024), b""):
            digest.update(chunk)
    return digest.hexdigest()


def publication_manifest(typed_manifest: Path, published_release: Path) -> dict[str, Any]:
    """Return the manifest that describes the published release table.

    The typed release's hash describes a table whose UUID columns are the
    Parquet logical type. The bundle's table renders them as text, so the
    typed hash cannot verify the published bytes. Keep the typed hashes under
    ``typed_*`` and make ``release_table_file_sha256`` the bundle's own hash.
    """

    document: dict[str, Any] = json.loads(typed_manifest.read_text(encoding="utf-8"))
    for typed_key, published_key in (
        ("release_table_sha256", "typed_release_table_sha256"),
        ("release_table_file_sha256", "typed_release_table_file_sha256"),
    ):
        value = document.pop(typed_key, None)
        if value is not None:
            document[published_key] = value
    document["release_table_file_sha256"] = sha256_file(published_release)
    return document


def text_type(data_type: pa.DataType) -> pa.DataType:
    """The same Arrow layout with every UUID column replaced by ``string``."""

    if pa.types.is_struct(data_type):
        return pa.struct(
            [pa.field(field.name, text_type(field.type), nullable=field.nullable) for field in data_type]
        )
    if pa.types.is_list(data_type):
        return pa.list_(text_type(data_type.value_type))
    if pa.types.is_large_list(data_type):
        return pa.large_list(text_type(data_type.value_type))
    if pa.types.is_map(data_type):
        return pa.map_(data_type.key_type, text_type(data_type.item_type))
    if is_uuid(data_type):
        return pa.string()
    return data_type


def text_value(value: object) -> object:
    """The same nested value with every UUID replaced by its canonical text."""

    if isinstance(value, uuid.UUID):
        return str(value)
    if isinstance(value, dict):
        return {key: text_value(item) for key, item in value.items()}
    if isinstance(value, list):
        return [text_value(item) for item in value]
    return value


def is_uuid(data_type: pa.DataType) -> bool:
    """Whether a Parquet UUID logical column surfaced as an Arrow extension type."""

    return "uuid" in str(data_type).lower()


def uuid_fields(data_type: pa.DataType) -> list[str]:
    """Every nested field path that still carries the UUID extension type."""

    if pa.types.is_struct(data_type):
        found: list[str] = []
        for field in data_type:
            found += [f"{field.name}.{path}" for path in uuid_fields(field.type)]
        return found
    if pa.types.is_list(data_type) or pa.types.is_large_list(data_type):
        return [f"[].{path}" for path in uuid_fields(data_type.value_type)]
    return [""] if is_uuid(data_type) else []


def ordered_table(name: str, table: pa.Table) -> pa.Table:
    """One table with UUIDs as text and its columns in the declared order."""

    expected = TABLE_COLUMNS[name]
    present = table.schema.names
    missing = [column for column in present if column not in expected]
    absent = [column for column in expected if column not in present]
    if missing or absent:
        raise SystemExit(
            f"publication_export: {name} columns do not match the declared order "
            f"(undeclared={missing}, declared-but-absent={absent}); "
            "the order is a contract, so add the column to the doc and the tool together"
        )

    schema = pa.schema(
        [
            pa.field(
                column,
                text_type(table.schema.field(column).type),
                nullable=table.schema.field(column).nullable,
            )
            for column in expected
        ]
    )
    rows_table = table.combine_chunks()
    if rows_table.num_rows != table.num_rows:
        raise SystemExit(f"publication_export: {name} chunk count changed while combining")
    rows = [{column: text_value(row[column]) for column in expected} for row in rows_table.to_pylist()]
    rebuilt = pa.Table.from_pylist(rows, schema=schema)
    if rebuilt.num_rows != table.num_rows:
        raise SystemExit(f"publication_export: {name} lost rows: {table.num_rows} -> {rebuilt.num_rows}")

    left = [column for column, field in zip(schema.names, schema, strict=True) if uuid_fields(field.type)]
    if left:
        raise SystemExit(f"publication_export: {name} still carries a UUID column after conversion: {left}")
    return rebuilt


def frontmatter(export_tables: tuple[PublicationTable, ...], category: SizeCategory) -> str:
    """The YAML block the Hub reads from ``README.md``."""

    lines = [
        "---",
        "pretty_name: LongCAD-QA",
        "size_categories:",
        f"- {category.value}",
        "tags:",
        "- cad",
        "- cadquery",
        "- benchmark",
        "- question-answering",
        "configs:",
    ]
    for table in export_tables:
        lines.append(f"- config_name: {table.config_name}")
        if table.config_name == DEFAULT_CONFIG:
            lines.append("  default: true")
        lines += [
            "  data_files:",
            f"  - split: {SPLIT_NAME}",
            f"    path: {table.name}.parquet",
        ]
    lines.append("---")
    return "\n".join(lines)


def card_body(card: str) -> str:
    """The dataset card without a frontmatter block, if one is present."""

    if not card.startswith("---\n"):
        return card.strip()
    end = card.find("\n---\n", 4)
    if end == -1:
        return card.strip()
    return card[end + len("\n---\n") :].strip()


def readme(export_tables: tuple[PublicationTable, ...], category: SizeCategory, card: str | None) -> str:
    """The Hub entry point: frontmatter, the dataset card, and the format note."""

    parts = [frontmatter(export_tables, category)]
    if card:
        parts.append(card_body(card))
    parts.append(
        "\n".join(
            [
                "## Publication export",
                "",
                "This bundle is the publication export of the release: the same rows, with two",
                "presentation changes and nothing else.",
                "",
                "- Every identifier that the release stores as the Parquet UUID logical type is",
                "  written here as its canonical text. The Hub's dataset viewer has no dtype for",
                "  the Arrow UUID extension type, so it cannot read the release table itself. The",
                "  transformation is lossless: the text is the same UUID.",
                "- Columns are ordered reader-first: the question and the answer come before",
                "  identifiers and content hashes. The Hub renders columns in schema order.",
                "",
                "Each config is one table. The split name is `rows` on every config because these",
                "tables are not Hugging Face splits; the real `train` / `validation` / `test`",
                "assignment is the `split` column of the `tasks` config.",
                "",
                "The typed release artifacts are not part of this bundle.",
                "",
                "```python",
                "import pyarrow.parquet as pq",
                "",
                'release = pq.read_table("release.parquet")',
                "```",
            ]
        )
    )
    return "\n\n".join(parts) + "\n"


def export(release_dir: Path, output: Path) -> PublicationExport:
    """Write the publication export of one release directory."""

    for stale in sorted(output.iterdir()) if output.is_dir() else []:
        if stale.is_file() or stale.is_symlink():
            stale.unlink()
        else:
            shutil.rmtree(stale)

    if not release_dir.is_dir():
        raise SystemExit(f"publication_export: no release directory at {release_dir}")
    if not (release_dir / f"{REQUIRED_TABLE}.parquet").is_file():
        raise SystemExit(
            f"publication_export: {release_dir} has no {REQUIRED_TABLE}.parquet"
        )

    tables: list[PublicationTable] = []
    for name, columns in TABLE_COLUMNS.items():
        path = release_dir / f"{name}.parquet"
        if not path.is_file():
            continue
        tables.append(PublicationTable(name=name, config_name=CONFIG_NAMES[name], columns=columns))
    export_tables = tuple(tables)

    output.mkdir(parents=True, exist_ok=True)
    release_rows = 0
    for table in export_tables:
        typed_table = pq.read_table(release_dir / f"{table.name}.parquet")
        if table.name == REQUIRED_TABLE:
            release_rows = typed_table.num_rows
        ordered = ordered_table(table.name, typed_table)
        pq.write_table(ordered, output / f"{table.name}.parquet")

    typed_manifest = release_dir / "manifest.json"
    if typed_manifest.is_file():
        manifest = publication_manifest(
            typed_manifest, output / f"{REQUIRED_TABLE}.parquet"
        )
        (output / "manifest.json").write_text(
            json.dumps(manifest, indent=2, sort_keys=True) + "\n",
            encoding="utf-8",
        )

    for name in COPIED_FILES:
        path = release_dir / name
        if path.is_file():
            shutil.copyfile(path, output / name)

    card_path = release_dir / "dataset-card.md"
    card = card_path.read_text(encoding="utf-8") if card_path.is_file() else None
    category = size_category(release_rows)
    (output / "README.md").write_text(
        readme(export_tables, category, card),
        encoding="utf-8",
    )
    return PublicationExport(
        release_dir=release_dir,
        output=output,
        tables=export_tables,
        task_count=release_rows,
        size_category=category,
    )


def is_empty(path: Path) -> bool:
    """Whether a directory holds no entries, treating a missing directory as empty."""

    return not path.exists() or not any(path.iterdir())


def parse_args(argv: list[str] | None) -> argparse.Namespace:
    parser = argparse.ArgumentParser(description="Write the publication export of a release directory.")
    parser.add_argument(
        "--release-dir",
        type=Path,
        required=True,
        help="release or merged-release directory",
    )
    parser.add_argument("--out", type=Path, required=True, help="publication export directory")
    parser.add_argument(
        "--force",
        action="store_true",
        help="write into a non-empty output directory",
    )
    return parser.parse_args(argv)


def main(argv: list[str] | None = None) -> int:
    args = parse_args(argv)
    if not is_empty(args.out) and not args.force:
        print(f"publication_export: {args.out} is not empty; pass --force to overwrite", file=sys.stderr)
        return 1
    try:
        result = export(args.release_dir, args.out)
    except SystemExit as error:
        print(f"publication_export: {error}", file=sys.stderr)
        return 1

    print(f"release_dir: {result.release_dir}")
    print(f"task_count: {result.task_count}")
    print(f"size_category: {result.size_category.value}")
    for table in result.tables:
        size = (result.output / f"{table.name}.parquet").stat().st_size
        print(f"  {table.name}.parquet -> config {table.config_name} ({size} B)")
    print(f"output: {result.output}")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
