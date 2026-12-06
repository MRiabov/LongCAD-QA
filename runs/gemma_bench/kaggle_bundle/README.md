# CAD-QA · Gemma-4-E2B bench bundle

One-click Kaggle bundle for the Gemma-4-E2B baseline on CAD-QA.

## Contents

- `cadqa_gemma_e2b_bench.ipynb` — the notebook (7 code cells).
- `requests/rc10_zero_shot.jsonl` — 100 zero-shot requests from the legacy
  `cadqa_cadevolve_rc_10` dataset (comparable in spirit to the old clean-100
  Harbor results).
- `requests/release10k_zero_shot.jsonl` — 100 zero-shot requests sampled from
  the current `release_10k` dataset (public rows only; no gold answers).
- `slices/` — the local grading keys (public/private for release10k, self-contained
  rows for rc10) used by `cadqa evaluation grade-private` / `grade`.
- `build_notebook.py` — regenerates the notebook (source of truth).

## What it runs

`google/gemma-4-E2B-it` (Apache-2.0, not gated) via the canonical
`AutoProcessor` + `AutoModelForMultimodalLM` path, with `enable_thinking=False`:

- **Harness 1 (closed-book):** answer directly.
- **Harness 3 (Python + CadQuery shell):** agent loop — model writes a CadQuery
  script, executed in-process with a 45 s timeout, output fed back, up to 4 turns,
  until `FINAL ANSWER: <value>`.

Checkpointed: completed rows are appended to the output JSONL, so a session
restart resumes.

## Run on Kaggle (manual)

1. New dataset → upload the folder as `cadqa-gemma-bench` (or upload
   `requests/` + notebook into a notebook).
2. Notebook → **Add input** → select `cadqa-gemma-bench`.
3. First smoke: `CADQA_SAMPLE_LIMIT=5` (notebook → Settings → Environment
   variables, or edit Cell 2 directly), run all cells.
4. Full run: set `CADQA_SAMPLE_LIMIT=0`, `CADQA_SLICES=both`.
5. Download `/kaggle/working/responses_h1_<slice>.jsonl` and
   `responses_h3_<slice>.jsonl`.

Tunables (Cell 2, or env vars): `CADQA_SLICES`, `CADQA_RUN_H1/H3`,
`CADQA_SAMPLE_LIMIT`, `CADQA_MAX_TURNS`, `CADQA_EXEC_TIMEOUT`,
`CADQA_MAX_NEW_TOKENS`, `CADQA_TEMPERATURE`, `CADQA_MODEL_ID`.

## Run via CLI (needs Kaggle credentials)

```bash
kaggle datasets create -p kaggle_dataset_dir   # push requests + notebook as dataset
kaggle kernels push -p kaggle_kernel_dir       # push notebook; -m on kernel-metadata.json
kaggle kernels status <owner>/cadqa-gemma-e2b-bench
kaggle kernels output <owner>/cadqa-gemma-e2b-bench -p out/
```

## Grade the responses locally

```bash
rtk uv run cadqa evaluation grade-private \
  --public runs/gemma_bench/slices/release10k/public.jsonl \
  --private runs/gemma_bench/slices/release10k/private.jsonl \
  --responses runs/gemma_bench/responses/responses_h1_release10k.jsonl \
  --out runs/gemma_bench/results/release10k_h1

rtk uv run cadqa evaluation grade \
  --rows runs/gemma_bench/slices/rc10/rows.jsonl \
  --responses runs/gemma_bench/responses/responses_h1_rc10.jsonl \
  --out runs/gemma_bench/results/rc10_h1
```

Both slices were oracle-checked at 100 % (see `slices/*/oracle_check/`).
