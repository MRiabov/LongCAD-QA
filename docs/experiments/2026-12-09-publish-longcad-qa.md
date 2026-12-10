# Publish LongCAD-QA to the Hugging Face Hub

**Date:** 2026-12-09. **Status:** published; branch `hf-tasks-default` awaits
the owner's squash-merge.

## Purpose

Publish the merged P1 release as the full `LongCAD-QA` dataset — not the
`LongCAD-QA-partial` slice — with the `distance` answer family purged and the
`tasks` subset opened by default.

## Dataset and split assignment

The merged release at
`runs/manual_verification/p1-merge-2026-12-07/merged/` is the input, produced by
`merge_releases.py` from eight run releases. Publication is the bundle the
`05/publication export` contract defines: UUID columns as canonical text,
reader-first column order, `README.md` as the dataset card.

| split | tasks |
| --- | --- |
| train | 5,646 |
| validation | 968 |
| test | 1,154 |
| **total** | **7,768** |

Three `distance` tasks were purged on the owner's instruction (train 5,649 →
5,646). The merge dropped their `release.parquet` and `task-provenance.parquet`
rows; no `failures.parquet` row named them. Removing them left every remaining
row byte-identical, and no family split changed. The purge is recorded in the
merged `manifest.json` as `purged_answer_meanings` / `purged_task_count` and in
the card as `purged: distance (3)`.

## Commands

```bash
bash runs/manual_verification/p1-merge-2026-12-07/merge-now.sh   # --exclude-answer-meaning distance
.venv/bin/python tools/manual-verification/publication_export.py \
  --release-dir runs/manual_verification/p1-merge-2026-12-07/merged \
  --out runs/manual_verification/p1-merge-2026-12-07/merged/publication --force
```

The upload is a directory upload of `publication/` to `MRiabov/LongCAD-QA` with
`huggingface_hub.HfApi.upload_folder` (public dataset repo, no transformation
outside the export).

## Outcome

- Published commit: `6af6632` on `MRiabov/LongCAD-QA`; the first upload of the
  full set was `672506a`.
- Hub `release.parquet` reads back 7,768 rows × 22 columns, `answer_meaning`
  `distance` count 0, and rows identical to the local bundle.
- Every Parquet file's LFS SHA-256 matches the local bundle; the JSON and
  Markdown files match by size.
- The Hub orders the subset dropdown default-first, then alphabetically, so the
  bundle had opened on `absence`. The `tasks` config now carries
  `default: true` in the `README.md` frontmatter, in both the `05` Go writer and
  the merged-release devtool; the viewer indexed `tasks` first after the
  republish.
- The dataset card was rewritten on 2026-12-09 (commit `d14981c`) from the
  generated "Merged P1 dataset" stub into a self-contained benchmark card: what
  LongCAD-QA asks, a worked example, the split/step/answer-meaning/format/target
  tables, the three harnesses, provenance and validation, intended use and
  limitations, loading, and a citation. The reason it was a stub is that the
  card body came from the merge tool, which only summarised the run; the
  product-level text now lives in the published card.

## Failures

None. The auxiliary configs (`absence`, `failures`, `provenance`, `families`)
were still queued on the Hub's datasets-server when this record was written;
`tasks` was indexed and verified.

## Reproduce

The merge script and `merge-now.sh` live in the run directory; the export is the
repo devtool. The bundle is gitignored run output at
`/home/maksym/Work/proj/Problemologist/CAD-QA/runs/manual_verification/p1-merge-2026-12-07/merged/publication/`.
