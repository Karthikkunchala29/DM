# CS5600 Assignment 1 — Starter Skeleton (Python)

This repo is a clean starting point for the **Amazon Appliances similar‑items** assignment.

## Quickstart

```bash
# 1) Create a venv (Python 3.10+ recommended)
python3 -m venv .venv
source .venv/bin/activate  # on Windows: .venv\Scripts\activate

# 2) Install dependencies
pip install -r requirements.txt

# 3) Put dataset file here
#   Place the file `meta_Appliances.json.gz` into `data/` (not tracked in git).
#   (From Amazon Review Data 2018 — category "Appliances")

# 4) Build a tiny test index (uses first N items)
python -m src.app.cli --data data/meta_Appliances.json.gz build-index --out artifacts/index_minimal.pkl --limit 5000

# 5) Query a product by ASIN (returns Top-10 similar by PST/PSD/PSTD)
python -m src.app.cli --data data/meta_Appliances.json.gz query --index artifacts/index_minimal.pkl --asin B000000000 --mode PST --topk 10
```

> **Note**: This is a *minimal* but working baseline with your **own** MinHash & LSH (no external lib). 
You will still tune: **K (char‑shingles)**, **num_perm** (number of hash functions), and **LSH (bands, rows)**.

## Project layout
```
src/
  data/
    loader.py           # parse meta_Appliances.json.gz
  text/
    normalize.py        # clean text
    shingles.py         # build K-char shingles
  sim/
    minhash.py          # MinHash signature
    lsh.py              # LSH index
    jaccard.py          # set-based Jaccard (for exact rerank)
  eval/
    metrics.py          # precision@k, AP@k, MAP@k
    eval_runner.py      # Top-100 eval set + MAP@10 sweep (stubs provided)
  app/
    cli.py              # small CLI to build index & query
requirements.txt
README.md
```

## What you’ll add next
- UI (Streamlit/Flask/React) for **Exercise 1 & 2** screenshots.
- Full **evaluation pipeline** (Exercise 3): build Top‑100 items, compute **precision@10** and **MAP@10** while varying **K**, **num_perm**, **(b,r)**.
- Plots/tables for the report.
