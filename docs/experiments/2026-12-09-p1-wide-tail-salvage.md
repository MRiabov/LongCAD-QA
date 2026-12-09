<!-- dont-say: allow-file -- historical run record. -->
# Wide tail salvage, 2026-12-09

Status: **completed** — `step8910` released 235 tasks (124 step 8, 77 step 9,
34 step 10) after a one-row data repair and a `05` accounting fix. The merged
submission dataset now holds **7,771 tasks**.

## What happened

`step8910` was stopped at 21:10 on 2026-12-08 after its first fill pass had
committed 235 definitions; the ledger was set `fill_complete` and the run
unwound through `03c`, `03d`, `04`, and `05`. `05` refused to export:

```text
pipeline stage 05-validate-and-export-release: failure reconciliation at
02b-execute-cadquery: 3451 entered, 2864 left, 586 recorded
```

Nothing was lost by the stop: the 235 definitions were on disk, and the
rejection was an arithmetic mismatch one row wide.

## Root cause

Two source programs in the 3,500-program selection — one from `shapenet`, one
from `abc` — carry identical canonical text after normalization, so they share
one `program_sha256`:

```text
cadqaprog:0b0c99b3…  95ae1416…  shapenet:02691156+166d333d…+models+model_normalized
cadqaprog:0b0c99b3…  95ae1416…  abc:00125643_189c0ed1e7f6db55…
```

`01d` correctly emits one row per source program (3,500 rows, 3,499 distinct
programs). `02a` extracts both and emits both AST rows, so it enters `02b` with
3,451 accepted units. `02b` keys its work by `program_sha256`, so two of those
units collapse into one execution unit, and its rejection table is also keyed by
`program_sha256`, so the rejected program wrote one row for two entering units.
`05` counted failure **rows**, so `2,864 + 586` read one short of `3,451`.

The rejected program is `fingerprint_collision`: two faces share a fingerprint.

## Fix

`05` counts the summed `occurrence_count`, not the number of rows. The failure
record contract already says repetition lives in `occurrence_count`, and `01d`'s
test doc states the shape as one row with `occurrence_count` 2 rather than two
rows. Both stage docs now say the reconciled count is the sum, and
`TestRejectionCountedByOccurrenceNotRow` pins both directions.

The run needed the missing occurrence on disk, since the pipeline had written 1.
The single `02b` rejection row for `0b0c99b3…` was rewritten with
`occurrence_count: 2` through the run's own `shared.WriteParquetPart`, so the
UUID logical type and part metadata stay what the pipeline produces, and the
`02b` marker's failure-parts hash was recomputed. The tool that did it
(`cmd/tmp-repair-02b-occurrence`) was temporary and is not kept.

## Commands

```bash
# repair one occurrence count, then refresh the 02b marker failure hash
go run ./cmd/tmp-repair-02b-occurrence --run-dir "$RUN_DIR/runs/run0001" \
  --sha 0b0c99b33794e091e601a393bbab5c108956635f5d51f4ee48ddff239abdd314

# re-export from the committed definitions
cadqa-generator-10k run --scope p1 --balance "$RUN_DIR/balance.yaml" … \
  --from 03d-select-release-tasks --to 05-validate-and-export-release

# union every released run, now including the wide tail
bash runs/manual_verification/p1-merge-2026-12-07/merge-now.sh
```

## Result

| Field | Value |
|---|---|
| `step8910` release | 235 tasks, splits 161/36/38, steps 124 step 8 / 77 step 9 / 34 step 10 |
| Merged tasks | 7,771 (8,480 rows joined, 709 collapsed as duplicates) |
| Merged splits | 5,649 train / 968 validation / 1,154 test |
| Merged steps | 1:369 2:954 3:1400 4:1364 5:1132 6:684 7:638 8:659 9:385 10:186 |
| Program cap | 22 tasks, 0.28% (limit 1%) — pass |
| Family cap | 32 tasks, 0.41% — pass |
| Answer cap | integer `1` carries 605 tasks, 7.79% (limit 1%) — **fail, deferred** |

The wide tail added 170 net tasks at step 8 and above (90/53/27): 65 of its 235
definitions already existed in the union, because its selection is a prefix
superset of the earlier 1,500-program sample and the fill had no verdict for
those cells (`UF-25`).
