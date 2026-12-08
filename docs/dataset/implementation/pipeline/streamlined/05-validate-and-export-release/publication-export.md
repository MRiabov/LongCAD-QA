# 05/publication export — the upload bundle

> Authoritative: `../../05-validate-and-export-release/publication-export.md`
> Models: `../models/05-validate-and-export-release.md`

## 1 — Read the release tables

READ:

- `release.parquet` (required), `failures.parquet`, `absence-ledger.parquet`,
  `task-provenance.parquet`, `family-split-registry.parquet` from the release
  directory; a table absent from the release is absent from the bundle
- `manifest.json` and `dataset-card.md`, when present

TRANSFORM:

- read each table's Arrow schema and every row; the row order is the release
  order and is preserved

## 2 — Convert the UUID columns

TRANSFORM:

- a `UUID` logical column surfaces as `extension<arrow.uuid>`; replace it
  with `string` at every nesting depth: struct field, list element, large-list
  element, map value
- render each UUID value as its canonical text: lowercase, hyphenated, RFC 4122
  — the form `uuid.UUID.__str__` and Go's `UUID.String` both produce
- leave every other column and every other value unchanged, including
  nested structs and lists
- a UUID column left after conversion stops the export; a changed row count
  stops the export

## 3 — Order the columns

TRANSFORM:

- reorder each table to its declared column list:
  - `release`: `prompt, gold_answer, answer_format, answer_meaning, choices,
    target_category, task_reasoning_step_count, clue_types, clue_operations,
    clue_reduction_form_profile, geometry_required, split, scoring_rule,
    answer_schema_version, task_id, program_id, cadevolve_program_family_id,
    definition_sha256, prompt_sha256, program_sha256, answer_sha256,
    answer_evidence`
  - `failures`: `reason_code, detail, pipeline_stage, disposition, program_line,
    program_span, occurrence_count, task_id, program_id, failure_id,
    input_sha256`
  - `absence-ledger`: `subject_kind, subject_identity, deficit_class,
    reason_code, disposition, evidence, pipeline_stage, run_id, release_id,
    ledger_id, evidence_sha256`
  - `task-provenance`: `task_id, source_label, split, run_id, release_id`
  - `family-split-registry`: `cadevolve_program_family_id, split`
- the declared list must name every table column exactly once; an extra,
  absent, or repeated column stops the export
- the order is a contract: a new release column is added to the list in the same
  change

## 4 — Compose `README.md`

TRANSFORM:

- frontmatter: `pretty_name: LongCAD-QA`, `size_categories` as the row-count
  bucket of `release.parquet` (`n<1K`, `1K<n<10K`, `10K<n<100K`, `100K<n<1M`,
  `n>1M`), the tags `cad`, `cadquery`, `benchmark`, `question-answering`, and
  one `configs` entry per table
- each `configs` entry: `config_name` is the table name (`tasks`, `failures`,
  `absence`, `provenance`, `families`), `data_files[0].split` is `rows`,
  `data_files[0].path` is `<table>.parquet`
- body: `dataset-card.md` with a frontmatter block of its own removed; the card
  body is copied, never regenerated here
- then a fixed publication note: the two presentation changes, that the UUID
  conversion is lossless, that `rows` is not a real split and the real
  assignment is the `split` column of `tasks`, how to load a table, and that the
  typed tables are not in the bundle
- when the release has no card, the README carries the frontmatter and the note
  without a body

## 5 — Write the bundle

WRITE:

- one Parquet file per release table, under the release file's name, into the
  publication directory; the typed release tables are not copied and not
  shadowed
- `manifest.json` byte for byte
- `README.md`
- the publication directory is replaced as a whole: a previous bundle's files
  are removed, so a stale table cannot be uploaded alongside a new one
- no manifest field, no `release_id` input, and no hash: the bundle is derived,
  and re-running it over the same release produces the same bytes
