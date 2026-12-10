# 05/publication export — test contract

**Parent:**
[`../05-validate-and-export-release.md`](../05-validate-and-export-release.md).

**Contract under test:**
[`../../05-validate-and-export-release/publication-export.md`](../../05-validate-and-export-release/publication-export.md).

The contract is `verified` by the Go test in
`generator/internal/stages/05-validate-and-export-release/publication_test.go`.
`tests/manual_verification/test_publication_export.py` covers the same contract
through `tools/manual-verification/publication_export.py` for a merged release.

## Tests

`TestPublicationExportOrdersColumnsAndConvertsUUIDs` — a synthetic release with
a UUID at a struct field, a UUID inside a list-of-struct, and a top-level UUID
column produces a bundle whose schema names equal the declared order for each
table, whose schema text carries no `uuid`, and whose UUID values equal the
canonical text of the release values. A non-UUID column and a nested non-UUID
field keep their values, and the row count is unchanged.

`TestPublicationExportRefusesUndeclaredOrAbsentColumns` — a table carrying a
column the declared order omits stops the export and names the mismatch. The
same applies in the other direction: a declared column absent from the table
stops it.

`TestPublicationExportRequiresTheReleaseTable` — a directory with the other
tables but no `release.parquet` stops the export and names the file.

`TestPublicationReadmeDeclaresOneConfigPerTable` — the composed `README.md`
parses as YAML frontmatter with `pretty_name`, the row-count `size_categories`
bucket, and one `configs` entry per table; every entry's split is `rows` and its
path is `<table>.parquet`. A frontmatter block on the release's
`dataset-card.md` is removed rather than nested, the card body is present
verbatim, and the publication note is present.

`TestPublicationSizeBucketBoundaries` — the row-count bucket flips at 1,000,
10,000, 100,000, and 1,000,000.

`TestPublicationExportIsDeterministic` — two exports of the same release
produce the same bundle bytes.

`TestRunWritesThePublicationExport` — a full `05` export writes
`<release>/publication/`, the bundle carries one table per release table plus
the publication manifest and the README, and the internal review ledgers are not
part of it. The publication manifest's `release_table_file_sha256` is the
bundle release hash, and its `typed_release_table_sha256` is the typed release
hash.

`TestRunRefreshesThePublicationBundleOfAnExistingRelease` — a second pass over
the same release inputs finds the same release table and restores a bundle that
was removed, so a release written before the bundle existed is brought up to
date.

## Not covered by a test

The bundle's equality with a real release is a review step, not an assertion: a
synthetic fixture cannot prove that a run's `answer_evidence` converts without
loss. A release bundle is checked by reading one row back and comparing it with
the release row, which the published dataset makes visible.
