# 05/publication export — test contract

**Parent:**
[`../05-validate-and-export-release.md`](../05-validate-and-export-release.md).

**Contract under test:**
[`../../05-validate-and-export-release/publication-export.md`](../../05-validate-and-export-release/publication-export.md).

The contract is written and the `05` step is `missing`
([`UF-25`](../../../unimplemented-fixes.md)). Until it lands,
`tests/manual_verification/test_publication_export.py` covers the contract
through `tools/manual-verification/publication_export.py`. When `05` writes the
bundle itself, the same assertions move to a Go test in `05`, and the tool test
stays as the merged-release path.

## Tests

`test_orders_columns_and_renders_uuids_as_text` — a synthetic release with a
UUID at a struct field, a UUID inside a list-of-struct, and a top-level UUID
column produces a bundle whose schema names equal the declared order for each
table, whose schema text carries no `uuid`, and whose UUID values equal the
canonical text of the release values. A non-UUID column and a nested non-UUID
field keep their values, and the row count is unchanged.

`test_declared_order_must_cover_every_column` — a table carrying a column the
declared order omits stops the export and names the mismatch. The same applies
in the other direction: a declared column absent from the table stops it.

`test_export_requires_the_release_table` — a directory with the other tables but
no `release.parquet` stops the export and names the file.

`test_readme_declares_one_config_per_table` — the composed `README.md` parses as
YAML frontmatter with `pretty_name`, the row-count `size_categories` bucket, and
one `configs` entry per table; every entry's split is `rows` and its path is
`<table>.parquet`. A frontmatter block on the release's `dataset-card.md` is
removed rather than nested, the card body is present verbatim, and the
publication note is present.

`test_size_category_boundaries` — the row-count bucket flips at 1,000, 10,000,
100,000, and 1,000,000.

`test_main_refuses_a_non_empty_output` — an existing non-empty output directory
is refused without overwrite, and with overwrite a stale file from the previous
bundle is removed rather than uploaded next to the new tables.

## Not covered by a test

The bundle's equality with a real release is a review step, not an assertion: a
synthetic fixture cannot prove that a run's `answer_evidence` converts without
loss. A release bundle is checked by reading one row back and comparing it with
the release row, which the published dataset makes visible.
