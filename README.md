# Yoochoose Clickstream Big Data Analytics

An academic Big Data project on the **YOOCHOOSE e-commerce clickstream dataset** (ACM
RecSys Challenge 2015). The project cleans 33 million click events and 1.15 million
purchase events with **Apache Spark / PySpark**, integrates the two sources, explores
browsing and purchasing behaviour, evaluates conversion, trains a simple purchase
prediction model, and presents the results in a **Streamlit + Plotly dashboard**.

The work of five team members (M1–M5) is preserved in its original folders. One canonical,
tested implementation (`src/pipeline.py`) is shared by the mandatory Colab notebook
(`Project_Analysis.ipynb`) and the dashboard (M6).

---

## 1. Problem statement

An online retailer wants to understand how visitors browse and buy:

* How much traffic is there, and when does it happen?
* Which items and categories attract attention, and which of them convert?
* How long is a session, and how often does a session end with a purchase?
* Which high-traffic items under-perform their category?
* How do buying and non-buying sessions differ?
* Can a simple model rank sessions by purchase probability?

The analysis supports merchandising, campaign timing and conversion optimisation. It is
descriptive and predictive, **not causal**.

---

## 2. Dataset and attribution

| Property | Value |
|---|---|
| Name | YOOCHOOSE / RecSys Challenge 2015 dataset |
| Provider | YOOCHOOSE GmbH, for the ACM RecSys Challenge 2015 |
| Period | April – September 2014 |
| Clicks (raw) | ~33.04 million events, 9,249,729 sessions, 52,739 items |
| Purchases (cleaned) | 1,150,607 buy events, 509,696 transactions |
| Format | Header-less CSV; timestamps `YYYY-MM-DDThh:mm:ss.SSSZ` |
| License | [CC BY-NC-ND 4.0](https://creativecommons.org/licenses/by-nc-nd/4.0/) |

**Attribution.** This project uses the Yoochoose dataset created by YOOCHOOSE GmbH for the
ACM RecSys Challenge 2015. The data was collected from a European online retailer;
identifiers and prices were modified by the provider for privacy. It is used here for
non-commercial academic purposes only. Reference: Ben-Shimon et al., *RecSys Challenge
2015 and the YOOCHOOSE Dataset*, RecSys 2015,
<https://doi.org/10.1145/2792838.2798723>.

**Public sources.** Challenge: <https://recsys.acm.org/recsys15/challenge/>. Mirrors:
Zenodo record <https://doi.org/10.5281/zenodo.7412233> (used for the automatic Colab
download) and Kaggle
<https://www.kaggle.com/datasets/chadgostopp/recsys-challenge-2015>.

### Data files

```
Data/
├── yoochoose-clicks.dat/yoochoose-clicks.dat   # session_id, timestamp, item_id, category
└── yoochoose-buys.dat/yoochoose-buys.dat       # session_id, timestamp, item_id, price, quantity
```

The raw files (~1.5 GB) are **not committed** (GitHub's 100 MB per-file limit). Sizes,
SHA-256 checksums and placement instructions are in [`Data/README.md`](Data/README.md).

---

## 3. Repository structure

```
yoochoose-big-data-project/
├── Project_Analysis.ipynb          # mandatory end-to-end Colab notebook
├── README.md
├── requirements.txt
├── .gitignore
│
├── src/
│   ├── __init__.py
│   └── pipeline.py                 # canonical PySpark ETL + EDA + ML + CSV export
├── dashboard/
│   └── app.py                      # M6 Streamlit + Plotly dashboard (read-only)
├── results/                        # generated CSV results (committed) + README
│
├── Data/                           # raw dataset (local only)
├── processed/                      # M1/M2 Parquet outputs (local only)
├── m3_outputs/                     # original M3 CSV results (committed)
├── m4_outputs/                     # original M4 CSV/PNG results (committed)
│
├── M1_Data_Preprocessing/          # original notebooks/scripts of each member
├── M2_Spark_Processing/
├── M3_Clickstream_EDA/
├── M4_Purchase_Analysis/
├── M5_Analysis_Evaluation/
│
└── docs/
    ├── PROJECT_REPORT.md           # concise report
    └── INTEGRATION_NOTES.md        # audit, path map, changes, known issues
```

The member notebooks keep every original code cell; one small path-setup cell was added at
the top so they can run from their folder while shared paths stay relative to the
repository root. See [`docs/INTEGRATION_NOTES.md`](docs/INTEGRATION_NOTES.md).

---

## 4. Requirements

* Python 3.11 or newer
* Java 17 or 21 (PySpark 4.x requires Java 17+)
* ~8 GB free RAM recommended for the full dataset (`local[*]`, 4 GB driver)
* Windows only: `winutils.exe` / `hadoop.dll` for Parquet writes (see below)
* No database, cloud service, API key or credential is required

```bash
python -m venv .venv
# Windows: .venv\Scripts\activate
# Linux/macOS: source .venv/bin/activate
pip install -r requirements.txt
```

`requirements.txt` covers PySpark, pandas/NumPy/pyarrow, Matplotlib/Seaborn, Streamlit,
Plotly and the Jupyter tooling.

**Windows note.** M1/M2/M4 look for `C:\hadoop\hadoop-3.5.0\bin\winutils.exe`. If it is
absent, install the matching Hadoop winutils build and set `HADOOP_HOME`, or run the
pipeline in WSL/Linux. `src/pipeline.py` inherits `HADOOP_HOME` from the environment and
needs no hard-coded path.

---

## 5. Team contributions

| Member | Folder / file | Contribution |
|---|---|---|
| **M1** | `M1_Data_Preprocessing/` | Explicit schemas, data-quality audit, cleaning, timestamp parsing, Parquet export of clicks and purchases. |
| **M2** | `M2_Spark_Processing/` | Aggregated buy-side join, revenue/`is_purchased` columns, Spark SQL category and session analytics, Parquet outputs. |
| **M3** | `M3_Clickstream_EDA/` | Streamed clickstream EDA: daily traffic, top items, session-length and duration distributions, weekday/hour profiles. |
| **M4** | `M4_Purchase_Analysis/` | Purchase analysis with Spark SQL: transactions by month/day/hour, top purchased items, basket size, buy vs no-buy sessions, buy rate by click depth, time-to-buy. |
| **M5** | `M5_Analysis_Evaluation/` | Standalone evaluation: conversion metrics, Pearson/Spearman view/purchase correlation, Wilson-bound detection of weak items, Spark SQL consistency check. |
| **M6 / integration** | `src/pipeline.py`, `Project_Analysis.ipynb`, `dashboard/app.py`, `results/` | Consolidates the logic into one reusable pipeline, runs it end-to-end in Colab, saves the results, and presents them in the dashboard. |

---

## 6. How to run

### 6.1 Google Colab (primary end-to-end path)

1. Open `Project_Analysis.ipynb` in Colab (upload it, or *File → Open notebook → GitHub*
   after authorising access to the private repository).
2. For the private-repository clone, add a **Colab secret** named `GITHUB_TOKEN`
   (key icon in the sidebar) containing a GitHub token that can read the repository.
   Without it, the notebook asks you to upload `src/pipeline.py` and the raw data manually.
3. Optional: enable a GPU/High-RAM runtime. No GPU is used.
4. **Runtime → Run all**.

The notebook installs Java + PySpark, downloads the dataset from Zenodo (or accepts an
upload), runs the canonical pipeline, writes `results/*.csv`, and offers
`yoochoose_results.zip` for download. It does **not** start Streamlit.

To run the notebook locally instead, set `SKIP_INSTALL=1 USE_LOCAL_DATA=1` before
executing it; `SAMPLE_ROWS=200000` gives a quick smoke run.

### 6.2 Local pipeline

From the repository root, after placing the raw files under `Data/`:

```bash
# Use processed/*.parquet when present (fastest), else clean the raw files:
python -m src.pipeline --results-dir results

# Force the raw files:
python -m src.pipeline --raw --results-dir results

# Quick test on a subset:
python -m src.pipeline --results-dir results_smoke --sample-rows 200000 --model-sample 100000
```

On Windows (PowerShell) with the JDK and winutils outside `PATH`:

```powershell
$env:JAVA_HOME = "C:\path\to\jdk-21"
$env:PATH = "$env:JAVA_HOME\bin;$env:PATH"
$env:HADOOP_HOME = "C:\path\to\hadoop"
$env:PYSPARK_PYTHON = "C:\path\to\.venv\Scripts\python.exe"
python -m src.pipeline --results-dir results
```

### 6.3 Dashboard (M6)

```bash
streamlit run dashboard/app.py
```

Then open <http://localhost:8501>. The dashboard reads `results/*.csv` only. To point it
at another folder:

```bash
# Windows PowerShell
$env:YOOCHOOSE_RESULTS_DIR = "C:\path\to\results"
streamlit run dashboard/app.py

# Linux/macOS
YOOCHOOSE_RESULTS_DIR=/path/to/results streamlit run dashboard/app.py
```

If the folder is empty or missing, the dashboard shows the exact pipeline command needed
instead of failing.

### 6.4 Original member notebooks (optional, archival)

```bash
jupyter lab
```

Open and run `M1 → M2 → M3 → M4` in order, or execute them headlessly with
`jupyter nbconvert --to notebook --execute --inplace <notebook>`. M5 is a script:

```bash
python M5_Analysis_Evaluation/member5_analysis.py \
  --clicks Data/yoochoose-clicks.dat/yoochoose-clicks.dat \
  --buys   Data/yoochoose-buys.dat/yoochoose-buys.dat \
  --out results_m5
```

---

## 7. Notebook → dashboard flow

```
Project_Analysis.ipynb (Colab)
   ├─ downloads Data/*.dat from Zenodo
   ├─ imports src/pipeline.py
   ├─ cleans + joins with Spark, runs EDA, purchase analysis, ML
   └─ writes results/*.csv  ──►  yoochoose_results.zip (download)

Local machine
   ├─ unzip yoochoose_results.zip into the repository root (replaces results/)
   └─ streamlit run dashboard/app.py
```

The dashboard is deliberately separate: it has no Spark dependency, never re-runs the
pipeline, and can be started in seconds. `results/` is already committed, so the dashboard
also works immediately after cloning and installing the requirements.

---

## 8. Outputs

`results/` (generated by `src/pipeline.py`, consumed by the dashboard):

| File | Content |
|---|---|
| `kpis.csv` | Headline KPI table |
| `daily_clicks.csv`, `clicks_by_hour.csv` | Traffic over time |
| `top_items.csv`, `category_summary.csv` | Item and category performance |
| `purchases_by_month.csv`, `purchases_by_hour.csv`, `purchases_by_weekday.csv` | Purchase timing |
| `top_purchased_items.csv`, `basket_size_distribution.csv`, `basket_stats.csv` | Basket composition |
| `purchase_overview.csv` | Buy events, transactions, purchased items, missing-price share |
| `buy_vs_nobuy.csv`, `buy_rate_by_clicks.csv`, `time_to_buy.csv` | Conversion behaviour |
| `click_purchase_correlation.csv`, `weak_items.csv` | Evaluation |
| `model_metrics.csv` | Logistic-regression test metrics and baseline |

See [`results/README.md`](results/README.md) for columns and regeneration details. The
original member outputs remain in `m3_outputs/` and `m4_outputs/`.

---

## 9. Analytical methods

* **Quality audit and cleaning (M1).** Duplicate removal, timestamp parsing, null/invalid
  keys, non-negative prices/quantities. A price or quantity of `0` means “not recorded”,
  so those rows are kept.
* **Integration (M2).** Purchase pairs are de-duplicated per `(session_id, item_id)`
  before a left join with clicks, so no click is duplicated. Spark SQL computes category
  performance and session conversion.
* **EDA (M3).** Traffic by day/hour, top items, session length and duration distributions.
* **Purchase analysis (M4).** Transactions per month/hour/weekday, top purchased items,
  basket size, buy vs no-buy profiles, buy rate by click depth, time to first purchase.
* **Evaluation (M5).** Session and clicked-item conversion, Pearson/Spearman correlation
  between views and purchases, Wilson 95% upper bound to flag high-traffic low-conversion
  items against their category baseline.
* **Machine learning.** Logistic regression predicts whether a session buys from four
  features: total clicks, unique items clicked, unique categories clicked, and session
  duration. Training uses **balanced class weights** to counter the ~5% positive rate;
  the split is 80/20 and AUC-ROC is the primary metric, with accuracy, precision, recall
  and F1 for the purchase class reported next to the majority-class baseline. Training is
  capped at one million sessions by default (`--model-sample`).
* **Visualisation (M6).** Streamlit + Plotly, one page, KPI cards, five charts
  (daily traffic, hourly traffic, top items, buy rate by click depth, category traffic vs
  conversion), filters (date range, hours, top-N, session type, category), findings and
  model metrics.

---

## 10. Key results (from the committed `results/`)

**Traffic and sessions**

* 33,003,876 cleaned clicks across 9,249,729 sessions and 52,739 items.
* 3.57 clicks per session on average; median 2.
* Median session duration 2.13 minutes (mean 6.36).
* Peak traffic in the late afternoon/evening (UTC); the catalogue is strongly long-tailed.

**Purchases**

* 1,150,607 buy events in 509,696 transactions; 19,949 distinct items bought.
* **5.51%** of sessions end with a purchase.
* Mean basket 2.06 unique items, median 1; 50.9% single-item baskets.
* Buying sessions: 6.5 clicks on average and 7.9 min median duration, vs 3.4 clicks and
  2.0 min for non-buying sessions.
* Buy rate rises from 1.8% (1-click session) to 28.3% (21+ clicks).
* Median time from first click to first purchase: 14.4 minutes.
* Busiest purchase month: August 2014; busiest hour: 18:00 UTC.

**Evaluation and model**

* Item views and purchases are positively correlated (Pearson 0.843, Spearman 0.744) but
  far from perfectly correlated (see `results/click_purchase_correlation.csv`).
* Several high-traffic items convert below their category baseline even at the upper bound
  of the Wilson interval (`results/weak_items.csv`).
* Logistic-regression test metrics are in `results/model_metrics.csv`. The model reaches
  **AUC = 0.733** on a held-out 20% split (majority-class accuracy baseline 0.946).
  Balanced class weights give recall 0.52 at precision 0.14 (F1 0.22); accuracy (0.80) is
  deliberately below the trivial baseline because the model no longer predicts “no
  purchase” for almost every session.

> Price and quantity are missing (recorded as `0`) in a large share of purchase rows, so
> revenue is deliberately not reported; any revenue figure would be a lower bound.

---

## 11. Verification and limitations

**Tested locally** (Python 3.11.2, PySpark 4.3.0, OpenJDK 21, Windows):

* `python -m py_compile` on the pipeline and dashboard.
* Full pipeline run on the cleaned dataset: 33,003,876 clicks / 1,150,607 buys, all
  `results/*.csv` written and inspected.
* Dashboard startup and rendering with Streamlit's `AppTest`: no exceptions, KPI cards,
  five charts, findings and model table render from `results/`.
* `Project_Analysis.ipynb` executed top-to-bottom locally on a 200,000-row sample
  (`SKIP_INSTALL=1`, `USE_LOCAL_DATA=1`, `SAMPLE_ROWS=200000`).
* The notebook JSON validates with `nbformat`; no absolute local paths are used.

**Not tested here:** execution inside the actual Google Colab runtime (no Colab access in
the development environment). The notebook's Colab-only cells are guarded by
`IN_COLAB`/`SKIP_INSTALL` and were exercised locally in their non-Colab branch; the
download URL was verified independently.

**Other limitations**

* Prices/quantities are missing in a large share of purchase rows.
* Sessions are anonymous; there is no persistent customer identifier.
* The model is a simple baseline on session aggregates with a random split; it is not a
  production classifier or a recommender, and correlation is not causation.
* Raw data and large Parquet files are not in Git; `Data/README.md` documents checksums and
  download locations. The committed `results/` and `m3_outputs/`/`m4_outputs/` are the
  actual saved artefacts.

---

## 12. Documentation and licence

* [`docs/PROJECT_REPORT.md`](docs/PROJECT_REPORT.md) — concise report.
* [`docs/INTEGRATION_NOTES.md`](docs/INTEGRATION_NOTES.md) — audit, duplication analysis,
  changes made, verification and known issues.
* [`results/README.md`](results/README.md) — dashboard input contract.
* Per-member READMEs in each `M*/` folder.

Dataset © YOOCHOOSE GmbH, licensed under CC BY-NC-ND 4.0; used for non-commercial academic
work. No licence is declared for the project source code; contact the authors before reuse.
