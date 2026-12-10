"""Tests for the publication-export tool.

The contract is
``docs/dataset/implementation/pipeline/05-validate-and-export-release/publication-export.md``;
the tool document is
``docs/dataset/implementation/devtools/publication-export.md``. The tests use
synthetic release tables; they never read a run artifact.
"""

from __future__ import annotations

import hashlib
import json
import sys
import uuid
from pathlib import Path

import pyarrow as pa
import pyarrow.parquet as pq
import pytest
import yaml

TOOLS = Path(__file__).resolve().parents[2] / "tools" / "manual-verification"
sys.path.insert(0, str(TOOLS))

from publication_export import (  # noqa: E402
    CONFIG_NAMES,
    SPLIT_NAME,
    TABLE_COLUMNS,
    PublicationTable,
    export,
    main,
    ordered_table,
    readme,
    size_category,
)

ENTITY_UUID = uuid.UUID("1f62f2da-1df4-5b93-b5c5-c5e84b890587")
MEASUREMENT_ID = uuid.UUID("d5e68a40-44ab-578b-9a0b-1a069173dc4c")
FAILURE_ID = uuid.UUID("a1b2c3d4-1111-4222-8333-444455556666")
TYPED_TABLE_HASH = "a" * 64

UUID = pa.uuid()
PROMPT = "What is the volume of the target region?"


def struct_with_uuid(field: str) -> pa.DataType:
    return pa.struct([pa.field(field, UUID, nullable=True)])


def release_schema() -> pa.Schema:
    """The declared release columns, typed for the fields the test asserts on."""

    column_types: dict[str, pa.DataType] = {
        "gold_answer": pa.struct(
            [
                pa.field("kind", pa.string(), nullable=True),
                pa.field("entity", struct_with_uuid("node_id"), nullable=True),
            ]
        ),
        "answer_evidence": pa.struct(
            [
                pa.field("evidence_kind", pa.string(), nullable=True),
                pa.field(
                    "evidence_refs",
                    pa.list_(
                        pa.field(
                            "element",
                            pa.struct(
                                [
                                    pa.field("kind", pa.string(), nullable=True),
                                    pa.field("measurement", struct_with_uuid("measurement_id"), nullable=True),
                                ]
                            ),
                            nullable=True,
                        )
                    ),
                    nullable=True,
                ),
            ]
        ),
        "task_reasoning_step_count": pa.int64(),
        "geometry_required": pa.bool_(),
    }
    return pa.schema(
        [pa.field(column, column_types.get(column, pa.string()), nullable=True) for column in TABLE_COLUMNS["release"]]
    )


def failures_schema() -> pa.Schema:
    column_types: dict[str, pa.DataType] = {"failure_id": UUID, "program_line": pa.int64()}
    return pa.schema(
        [pa.field(column, column_types.get(column, pa.string()), nullable=True) for column in TABLE_COLUMNS["failures"]]
    )


def uuid_array(value: uuid.UUID) -> pa.Array:
    """A one-row Parquet UUID array; ``from_pylist`` cannot build the extension type."""

    return pa.array([value], type=UUID)


def gold_answer_array() -> pa.Array:
    entity = pa.StructArray.from_arrays([uuid_array(ENTITY_UUID)], names=["node_id"])
    return pa.StructArray.from_arrays(
        [pa.array(["number"], type=pa.string()), entity],
        names=["kind", "entity"],
    )


def answer_evidence_array() -> pa.Array:
    measurement = pa.StructArray.from_arrays([uuid_array(MEASUREMENT_ID)], names=["measurement_id"])
    element = pa.StructArray.from_arrays(
        [pa.array(["measurement"], type=pa.string()), measurement],
        names=["kind", "measurement"],
    )
    refs = pa.ListArray.from_arrays(pa.array([0, 1], type=pa.int32()), element)
    return pa.StructArray.from_arrays(
        [pa.array(["derived"], type=pa.string()), refs],
        names=["evidence_kind", "evidence_refs"],
    )


def release_table() -> pa.Table:
    values: dict[str, pa.Array] = {
        "prompt": pa.array([PROMPT], type=pa.string()),
        "split": pa.array(["train"], type=pa.string()),
        "task_reasoning_step_count": pa.array([9], type=pa.int64()),
        "geometry_required": pa.array([True], type=pa.bool_()),
        "gold_answer": gold_answer_array(),
        "answer_evidence": answer_evidence_array(),
    }
    arrays = [values.get(column, pa.nulls(1)) for column in TABLE_COLUMNS["release"]]
    return pa.Table.from_arrays(arrays, schema=release_schema())


def failures_table(undeclared: bool = False) -> pa.Table:
    values: dict[str, pa.Array] = {
        "reason_code": pa.array(["unsupported_operation"], type=pa.string()),
        "failure_id": uuid_array(FAILURE_ID),
        "program_line": pa.array([7], type=pa.int64()),
    }
    arrays = [values.get(column, pa.nulls(1)) for column in TABLE_COLUMNS["failures"]]
    schema = failures_schema()
    if undeclared:
        arrays.append(pa.array(["x"], type=pa.string()))
        schema = pa.schema([*schema, pa.field("undeclared", pa.string(), nullable=True)])
    return pa.Table.from_arrays(arrays, schema=schema)


def write_release(release_dir: Path) -> None:
    release_dir.mkdir(parents=True, exist_ok=True)
    pq.write_table(release_table(), release_dir / "release.parquet")
    pq.write_table(failures_table(), release_dir / "failures.parquet")
    (release_dir / "manifest.json").write_text(
        json.dumps({"task_count": 1, "release_table_sha256": TYPED_TABLE_HASH}) + "\n",
        encoding="utf-8",
    )
    (release_dir / "dataset-card.md").write_text(
        "---\npretty_name: stale frontmatter\n---\n\n# Merged P1 dataset\n\n- tasks: **1**\n",
        encoding="utf-8",
    )


def test_orders_columns_and_renders_uuids_as_text(tmp_path: Path) -> None:
    release_dir = tmp_path / "release"
    write_release(release_dir)
    result = export(release_dir, tmp_path / "publication")

    release = pq.read_table(result.output / "release.parquet")
    assert release.schema.names == list(TABLE_COLUMNS["release"])
    assert "uuid" not in str(release.schema)
    assert release.num_rows == 1

    row = release.to_pylist()[0]
    assert row["prompt"] == PROMPT
    assert row["gold_answer"]["entity"]["node_id"] == str(ENTITY_UUID)
    assert row["answer_evidence"]["evidence_refs"][0]["measurement"]["measurement_id"] == str(MEASUREMENT_ID)

    failures = pq.read_table(result.output / "failures.parquet")
    assert failures.schema.names == list(TABLE_COLUMNS["failures"])
    assert failures.to_pylist()[0]["failure_id"] == str(FAILURE_ID)


def test_publication_manifest_hashes_the_bundle(tmp_path: Path) -> None:
    release_dir = tmp_path / "release"
    write_release(release_dir)
    result = export(release_dir, tmp_path / "publication")

    bundle = result.output / "release.parquet"
    manifest = json.loads((result.output / "manifest.json").read_text(encoding="utf-8"))

    assert manifest["release_table_file_sha256"] == hashlib.sha256(
        bundle.read_bytes()
    ).hexdigest()
    assert manifest["typed_release_table_sha256"] == TYPED_TABLE_HASH
    assert "release_table_sha256" not in manifest


def test_declared_order_must_cover_every_column() -> None:
    with pytest.raises(SystemExit, match="do not match the declared order"):
        ordered_table("failures", failures_table(undeclared=True))


def test_export_requires_the_release_table(tmp_path: Path) -> None:
    release_dir = tmp_path / "release"
    release_dir.mkdir()
    pq.write_table(failures_table(), release_dir / "failures.parquet")

    with pytest.raises(SystemExit, match="no release.parquet"):
        export(release_dir, tmp_path / "publication")


def test_readme_declares_one_config_per_table() -> None:
    tables = tuple(
        PublicationTable(name=name, config_name=CONFIG_NAMES[name], columns=columns)
        for name, columns in TABLE_COLUMNS.items()
    )
    document = readme(tables, size_category(408), "# Merged P1 dataset\n\n- tasks: **408**\n")
    block = document.split("---\n", 2)[1]
    card = yaml.safe_load(block)

    assert card["pretty_name"] == "LongCAD-QA"
    assert card["size_categories"] == ["n<1K"]
    assert [config["config_name"] for config in card["configs"]] == [
        "tasks",
        "failures",
        "absence",
        "provenance",
        "families",
    ]
    for config in card["configs"]:
        assert config["data_files"][0]["split"] == SPLIT_NAME
    assert [config.get("default", False) for config in card["configs"]] == [
        True,
        False,
        False,
        False,
        False,
    ]
    assert "stale frontmatter" not in document
    assert "# Merged P1 dataset" in document
    assert "Publication export" in document


def test_size_category_boundaries() -> None:
    assert size_category(0) == "n<1K"
    assert size_category(999) == "n<1K"
    assert size_category(1_000) == "1K<n<10K"
    assert size_category(10_000) == "10K<n<100K"
    assert size_category(1_000_000) == "n>1M"


def test_main_refuses_a_non_empty_output(tmp_path: Path) -> None:
    release_dir = tmp_path / "release"
    write_release(release_dir)
    output = tmp_path / "publication"
    output.mkdir()
    (output / "stale.parquet").write_bytes(b"")

    assert main(["--release-dir", str(release_dir), "--out", str(output)]) == 1
    assert main(["--release-dir", str(release_dir), "--out", str(output), "--force"]) == 0
    assert (output / "release.parquet").is_file()
    assert not (output / "stale.parquet").exists()
