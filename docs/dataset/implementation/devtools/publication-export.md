# Publication export tool

**Status:** `available`, written 2026-12-08. The tool writes the Hub publication
bundle from a merged-release directory. The format contract is
[`../pipeline/05-validate-and-export-release/publication-export.md`](../pipeline/05-validate-and-export-release/publication-export.md);
`05` writes the same files for a single-run release, so the tool remains the
merged-release path.

## 1. What the tool proves

That the published rows are the release rows. It converts the UUID columns to
text and orders the columns reader-first, and changes nothing else: same rows,
same order, every other value equal. A reviewer who reads a bundle row and the
matching release row sees the same task.

It also makes publishing reproducible. The Hub upload is a directory upload of
the tool's output, so the published dataset is not assembled by hand and cannot
drift from the release it names.

## 2. Invocation

```bash
uv run python tools/manual-verification/publication_export.py \
  --release-dir runs/<run>/release/<release_id> \
  --out runs/<run>/release/<release_id>/publication \
  [--force]
```

`--release-dir` is a release directory or a merged-release directory: it must
contain `release.parquet`, and may contain `failures.parquet`,
`absence-ledger.parquet`, `task-provenance.parquet`,
`family-split-registry.parquet`, `manifest.json`, and `dataset-card.md`.

`--out` is the bundle directory. It is created when missing. A non-empty
directory is refused unless `--force` is passed, and `--force` replaces its
contents, so a table from an earlier bundle cannot be uploaded next to a new
one.

The tool prints the release directory, the task count, the Hub size bucket, one
line per table with its config name and byte size, and the output path.

## 3. Outputs

The bundle layout, the per-table column order, and the `README.md` composition
are the contract's, not the tool's:
[`publication-export.md`](../pipeline/05-validate-and-export-release/publication-export.md)
sections 2–4. The tool implements that list and refuses a table whose columns
disagree with it.

Publishing is then one upload of the bundle directory. The tool never calls the
Hub and holds no credentials.

## 4. What it does not prove

That the release is correct, that a task is solvable, or that an answer is
right. Every release check ran before the release existed. The tool also does
not prove that the viewer renders a given table: it proves the file is readable
by `datasets` feature inference, which is what the viewer needs, and the
rendered page is the confirmation.

## 5. Test

`tests/manual_verification/test_publication_export.py` builds synthetic tables
with a UUID at a struct field, inside a list-of-struct, and as a top-level
column, and asserts the declared order, the absence of any UUID column, the
canonical text values, the `README.md` frontmatter, and the refusal paths. The
step's own contract is asserted by the Go test in `05`; the tool test covers the
merged-release path. The test contract is
[`../pipeline/testing/05-validate-and-export-release/publication-export.md`](../pipeline/testing/05-validate-and-export-release/publication-export.md).
