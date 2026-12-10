# 05/publication export — the bundle that is uploaded

**Status:** `verified`, 2026-12-08. `05` writes the bundle as part of the
release export, and its Go test asserts the contract. A merged release — one
directory that unions several run releases — is written by
`tools/manual-verification/publication_export.py`
([`../../devtools/publication-export.md`](../../devtools/publication-export.md)).

Parent:
[`../05-validate-and-export-release.md`](../05-validate-and-export-release.md).

## 1 — Why the release is not the uploaded artifact

A release is uploaded to the Hugging Face Hub so that a reader can see the tasks
in a browser and download the tables. The release table cannot serve that
purpose as written, for two independent reasons.

**The viewer cannot read a UUID column.** The release stores identifiers in the
Parquet `UUID` logical type, and PyArrow exposes that as
`extension<arrow.uuid>`. The Hub's dataset viewer infers `datasets` features
from the Arrow schema of every Parquet file in the repository, and that
inference has no dtype for the extension type:

```text
Arrow type extension<arrow.uuid> does not have a datasets dtype equivalent.
```

The failure is not a defect in the release: the logical type is the contract
(`DS-ADR-05`), and the viewer simply has no mapping for it. Deleting the
configuration is not an option either, because a viewer that silently drops the
identifiers it cannot type is worse than one that shows them as text.

**The viewer renders columns in schema order.** The release schema is ordered by
`04` and `05` for the release artifacts, so the first screen is `task_id`,
`definition_sha256`, `split`, and two more hash columns ahead of the prompt. A
reader has to scroll past six 64-character hashes before the question appears.
The Hub exposes no column-order setting, so the only lever is the order in the
file.

Both problems are presentation, so the answer is a separate derived bundle
rather than a change to the release.

## 2 — What the bundle contains

`05` writes it next to the release it describes:

```text
<run_dir>/release/<release_id>/publication/
  release.parquet
  failures.parquet
  absence-ledger.parquet
  task-provenance.parquet
  family-split-registry.parquet
  manifest.json
  README.md
```

- One Parquet file per release table, under the release file's own name. A table
  the release does not carry is absent here too.
- `manifest.json`, written for the bundle. `release_table_file_sha256` is the
  bundle's own `release.parquet` hash, so `fetch` verifies the bytes it
  downloaded. The typed release's hashes are kept as
  `typed_release_table_sha256` and `typed_release_table_file_sha256`.
- `README.md`, composed as section 4 describes.

The bundle is the upload payload: publishing is a directory upload, not a
transformation a person performs by hand. Nothing outside this directory is
uploaded.

Not in the bundle: the typed release tables (they sit one level up, and the
bundle must not shadow them), the three review ledgers, the completion
markers, and the run manifest. The review ledgers are internal
review provenance; they name reviewers and verdicts, and they are not part of
the published dataset.

A merged release — one directory that unions several run releases — is published
under the same contract. The merge step calls the same export, so a merged
bundle and a single-run bundle are the same shape.

## 3 — Column order

The order below is the contract, not a rendering preference that a tool may
re-derive. Each list names every column of its table exactly once.

```text
release.parquet
  prompt, gold_answer, answer_format, answer_meaning, choices,
  target_category, task_reasoning_step_count, clue_types, clue_operations,
  clue_reduction_form_profile, geometry_required, split, scoring_rule,
  answer_schema_version,
  task_id, program_id, cadevolve_program_family_id,
  definition_sha256, prompt_sha256, program_sha256, answer_sha256,
  answer_evidence
```

```text
failures.parquet
  reason_code, detail, pipeline_stage, disposition,
  program_line, program_span, occurrence_count,
  task_id, program_id, failure_id, input_sha256
```

```text
absence-ledger.parquet
  subject_kind, subject_identity, deficit_class, reason_code, disposition,
  evidence, pipeline_stage, run_id, release_id, ledger_id, evidence_sha256
```

```text
task-provenance.parquet
  task_id, source_label, split, run_id, release_id
```

```text
family-split-registry.parquet
  cadevolve_program_family_id, split
```

Three rules keep the order honest:

- The question and the answer come first: `prompt`, then `gold_answer` and the
  answer's meaning and format. `choices` follows its answer, because a
  multiple-choice row is unreadable without the pool its label indexes.
- Everything a reader can act on comes before everything that only identifies or
  proves: identifiers, family ids, and content hashes are grouped after the
  content.
- `answer_evidence` is last. It is a large nested struct, and at the front it
  pushes the readable columns off the first screen.

A column added to a release table is added to this list in the same change. The
export refuses a table whose columns and declared order disagree, in either
direction, so a silently dropped or silently appended column is impossible.

## 4 — `README.md`

The Hub renders `README.md` as the dataset card and reads its YAML frontmatter;
it does not read `dataset-card.md`. The bundle therefore carries `README.md`
composed of three parts, in order:

1. a frontmatter block: `pretty_name`, `size_categories` (the Hub bucket for the
   `release.parquet` row count), the domain tags, and one `configs` entry per
   table;
2. the body of `dataset-card.md`, with any frontmatter block of its own removed
   — the card owns the numbers, and duplicating its frontmatter would let the
   two disagree;
3. a fixed publication note: what the two presentation changes are, that the
   UUID transformation is lossless, why the split is named as it is, and that
   the typed tables are elsewhere.

Each `configs` entry names one table and one split:

```yaml
configs:
- config_name: tasks
  data_files:
  - split: rows
    path: release.parquet
```

The config name is the table: `tasks`, `failures`, `absence`, `provenance`,
`families`. The split is `rows` on every config, because these tables are not
Hugging Face splits and naming one `train` would be false: the real
`train`/`validation`/`test` assignment is the `split` column of the `tasks`
config.

The Hub orders the subset dropdown default-first and then alphabetically, so a
reader who opens the dataset would land on `absence` and have to discover that
the questions are under `tasks`. The `tasks` entry therefore carries
`default: true`:

```yaml
- config_name: tasks
  default: true
  data_files:
  - split: rows
    path: release.parquet
```

Every other entry stays a plain config; the flag selects the subset the viewer
and `load_dataset` open first, and it changes no data.

`dataset-card.md` stays as `05` writes it. It is the release's own document, and
the frontmatter belongs to the published copy, not to it.

## 5 — What the conversion must not change

The bundle is a lossless presentation of the release, and a reviewer comparing
the two is the check that keeps it honest:

- the same rows, in the same order, with no row added, dropped, or collapsed;
- every non-UUID value equal to the release value, including nested structs and
  lists;
- every UUID rendered as its canonical text form — lowercase, hyphenated,
  RFC 4122 — which is the same identity the typed column carries.

The text form is the one PyArrow and Go both print for a UUID, so a reader can
join a bundle row back to the release row by string comparison.

The bundle is derived, not identified: it has no entry in the release's
`manifest.json`, no hash in `release_id`, and no version of its own. Re-running
the export over the same release must produce the same bytes; a bundle that
changes when the release did not is a defect in the export, not a new release.

## 6 — Refusals

The export stops instead of writing a bundle that misrepresents the release:

- the release directory has no `release.parquet`;
- a table's columns and the declared order disagree (an undeclared column, a
  declared column absent from the table, or a repeat);
- a UUID column survives the conversion, at any nesting depth;
- a converted table's row count differs from its release table;
- the output directory is not empty and overwrite was not requested.

## 7 — What the bundle does not prove

It proves that the published rows are the release rows and that the viewer can
read them. It does not validate a task, prove an answer correct, or add a
release check: every check that matters ran before the release existed
([`release-checks.md`](release-checks.md)). A bundle written from a release that
should not have shipped is still that release's bundle.

## 8 — Verification

```bash
(cd generator && go test -count=1 \
  -run 'TestPublication|TestRunWritesThePublication|TestRunRefreshes' \
  ./internal/stages/05-validate-and-export-release/)
uv run pytest -q tests/manual_verification/test_publication_export.py
```

The step is `verified`: `05` writes the bundle itself, and its Go test asserts
the declared column order, the absence of any UUID column, identical rows and
values, the `README.md` frontmatter, the size buckets, the refusals, and the
re-export of a release directory that predates the bundle. The tool test covers
the merged-release path through the same contract.
