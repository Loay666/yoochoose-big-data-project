# Yoochoose Clickstream Big Data Analytics

An academic Big Data project on the **YOOCHOOSE e-commerce clickstream dataset** (ACM
RecSys Challenge 2015). The project cleans 33 million click events and 1.15 million
purchase events with **Apache Spark / PySpark**, integrates the two sources, explores
browsing and purchasing behaviour, evaluates conversion, trains a purchase-prediction
model, and presents the results in a **Streamlit + Plotly dashboard**.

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
| Clicks | 33,003,876 after cleaning; 9,249,729 sessions; 52,739 items |
| Purchases | 1,150,607 buy events; 509,696 transactions |
| Format | Header-less CSV; timestamps `YYYY-MM-DDThh:mm:ss.SSSZ` |
| Licence | [CC BY-NC-ND 4.0](https://creativecommons.org/licenses/by-nc-nd/4.0/) |

**Attribution.** The dataset was created by YOOCHOOSE GmbH for the ACM RecSys Challenge
2015 and was collected from a European online retailer; identifiers and prices were
modified by the provider. It is used here for non-commercial academic purposes only.
Reference: Ben-Shimon et al., *RecSys Challenge 2015 and the YOOCHOOSE Dataset*, RecSys
2015, <https://doi.org/10.1145/2792838.2798723>.

**Source.** <https://recsys.acm.org/recsys15/challenge/> · public mirror
<https://doi.org/10.5281/zenodo.7412233> (used by the notebook) · Kaggle
<https://www.kaggle.com/datasets/chadgostopp/recsys-challenge-2015>.

The raw files (~1.5 GB) are **not committed**. Checksums, schema and placement
instructions are in [`Data/README.md`](Data/README.md).

---

## 3. Repository structure

```
yoochoose-big-data-project/
├── Project_Analysis.ipynb      # end-to-end Google Colab notebook (canonical path)
├── README.md
├── requirements.txt
├── src/pipeline.py             # shared PySpark cleaning, EDA, analysis, ML, CSV export
├── results/                    # canonical shared CSV results used by the dashboard
├── Members/                    # six member workspaces (notebook + README + outputs)
│   ├── Member_01_Data_Understanding_Preprocessing/
│   ├── Member_02_Spark_Processing_Integration/
│   ├── Member_03_Clickstream_EDA/
│   ├── Member_04_Purchase_Customer_Behavior/
│   ├── Member_05_Analysis_Evaluation/
│   └── Member_06_Interactive_Dashboard/   # Streamlit + Plotly dashboard
├── Data/README.md              # dataset source, licence, schema, checksums
└── docs/
    ├── PROJECT_REPORT.md       # concise project report
    ├── DEMO.md                 # demo walkthrough and presentation outline
    └── COMPLIANCE.md           # requirement-to-file checklist
```

### Member responsibilities

| # | Folder | Responsibility |
|---|---|---|
| 1 | `Members/Member_01_Data_Understanding_Preprocessing/` | Dataset inspection, quality audit, cleaning |
| 2 | `Members/Member_02_Spark_Processing_Integration/` | PySpark integration: click–purchase join, `bought` flag, Spark SQL |
| 3 | `Members/Member_03_Clickstream_EDA/` | Traffic, session and category EDA |
| 4 | `Members/Member_04_Purchase_Customer_Behavior/` | Purchases, baskets, buying vs non-buying sessions |
| 5 | `Members/Member_05_Analysis_Evaluation/` | Conversion, correlation, weak items, ML model, KPIs |
| 6 | `Members/Member_06_Interactive_Dashboard/` | Streamlit + Plotly dashboard over `results/` |

Each member folder contains its own notebook, a README with run instructions, and
an `outputs/` folder with that member's report files. All notebooks reuse the
shared `src/pipeline.py` — cleaning and analysis logic is never duplicated.

---

## 4. Setup

Requirements: **Python 3.11+**, **Java 17 or 21**, and about 8 GB of free RAM for the
full dataset. No database, cloud service or credential is required.

```bash
python -m venv .venv
# Windows: .venv\Scripts\activate
# Linux/macOS: source .venv/bin/activate
pip install -r requirements.txt
```

On Windows, Spark also needs Hadoop `winutils.exe`/`hadoop.dll`; set `HADOOP_HOME` to a
matching build, or run in WSL/Linux. `src/pipeline.py` reads `HADOOP_HOME` from the
environment and has no hard-coded path.

---

## 5. How to run

### 5.1 Local pipeline

Place the raw files under `Data/` (see [`Data/README.md`](Data/README.md)), then:

```bash
python -m src.pipeline --results-dir results
```

Options:

```bash
--data-dir Data                 # dataset folder
--results-dir results           # output folder
--sample-rows 200000            # quick test on a subset
--model-sample 1000000          # maximum sessions used for training
```

On Windows with the JDK/winutils outside `PATH`:

```powershell
$env:JAVA_HOME = "C:\path\to\jdk-21"
$env:PATH = "$env:JAVA_HOME\bin;$env:PATH"
$env:HADOOP_HOME = "C:\path\to\hadoop"
python -m src.pipeline --results-dir results
```

### 5.2 Google Colab (reproducible end-to-end path)

1. Open `Project_Analysis.ipynb` in Colab.
2. Add a **Colab secret** named `GITHUB_TOKEN` (key icon) if the repository is private;
   if cloning fails, the notebook asks for a manual upload of `src/pipeline.py`.
3. **Runtime → Run all**.

The notebook installs Java + PySpark, downloads the raw data from Zenodo (or accepts an
upload), imports `src/pipeline.py`, runs the analysis top-to-bottom, writes `results/`
and offers `yoochoose_results.zip`. It does **not** start Streamlit.

To run the notebook locally instead, set `SKIP_INSTALL=1` and `USE_LOCAL_DATA=1`;
`SAMPLE_ROWS=200000` gives a quick smoke run.

### 5.3 Dashboard

```bash
streamlit run Members/Member_06_Interactive_Dashboard/dashboard/app.py
```

Open <http://localhost:8501>. The dashboard reads `results/*.csv` only and never re-runs
Spark. To point it at another folder:

```bash
# Windows PowerShell
$env:YOOCHOOSE_RESULTS_DIR = "C:\path\to\results"
streamlit run Members/Member_06_Interactive_Dashboard/dashboard/app.py

# Linux/macOS
YOOCHOOSE_RESULTS_DIR=/path/to/results streamlit run Members/Member_06_Interactive_Dashboard/dashboard/app.py
```

If the folder is missing, the dashboard shows the pipeline command instead of failing.

### 5.4 Member notebooks in Google Colab

Every workspace has its own notebook that runs end-to-end on a fresh Colab
runtime — no local Python, Spark or dataset setup required. Click a link, then
**Runtime → Run all**:

| Member | Notebook | Colab |
|---|---|---|
| 1 — Data Understanding & Preprocessing | `Members/Member_01_Data_Understanding_Preprocessing/Member_01_Data_Understanding_Preprocessing.ipynb` | [Open in Colab](https://colab.research.google.com/github/Loay666/yoochoose-big-data-project/blob/main/Members/Member_01_Data_Understanding_Preprocessing/Member_01_Data_Understanding_Preprocessing.ipynb) |
| 2 — Spark Processing & Integration | `Members/Member_02_Spark_Processing_Integration/Member_02_Spark_Processing_Integration.ipynb` | [Open in Colab](https://colab.research.google.com/github/Loay666/yoochoose-big-data-project/blob/main/Members/Member_02_Spark_Processing_Integration/Member_02_Spark_Processing_Integration.ipynb) |
| 3 — Clickstream EDA | `Members/Member_03_Clickstream_EDA/Member_03_Clickstream_EDA.ipynb` | [Open in Colab](https://colab.research.google.com/github/Loay666/yoochoose-big-data-project/blob/main/Members/Member_03_Clickstream_EDA/Member_03_Clickstream_EDA.ipynb) |
| 4 — Purchase & Customer Behavior | `Members/Member_04_Purchase_Customer_Behavior/Member_04_Purchase_Customer_Behavior.ipynb` | [Open in Colab](https://colab.research.google.com/github/Loay666/yoochoose-big-data-project/blob/main/Members/Member_04_Purchase_Customer_Behavior/Member_04_Purchase_Customer_Behavior.ipynb) |
| 5 — Analysis & Evaluation | `Members/Member_05_Analysis_Evaluation/Member_05_Analysis_Evaluation.ipynb` | [Open in Colab](https://colab.research.google.com/github/Loay666/yoochoose-big-data-project/blob/main/Members/Member_05_Analysis_Evaluation/Member_05_Analysis_Evaluation.ipynb) |
| 6 — Interactive Dashboard | `Members/Member_06_Interactive_Dashboard/Member_06_Interactive_Dashboard.ipynb` | [Open in Colab](https://colab.research.google.com/github/Loay666/yoochoose-big-data-project/blob/main/Members/Member_06_Interactive_Dashboard/Member_06_Interactive_Dashboard.ipynb) |
| — Master notebook (all stages) | `Project_Analysis.ipynb` | [Open in Colab](https://colab.research.google.com/github/Loay666/yoochoose-big-data-project/blob/main/Project_Analysis.ipynb) |

> ⚠️ **The dataset is ~1.5 GB.** Member notebooks 1–5 download it automatically
> from the public Zenodo mirror on first run — this can take a while depending on
> your connection. Member 6 (dashboard) needs **no dataset** and starts in
> seconds. Downloads are verified against published checksums and skipped if the
> files already exist.
>
> **No GPU is required** — Spark runs on CPU. If a run is interrupted, use
> **Runtime → Run all** again; already-downloaded data is reused. For a quick
> smoke test set `SAMPLE_ROWS=200000` in the environment before running.
>
> A beginner-friendly walkthrough is in [`docs/COLAB_GUIDE.md`](docs/COLAB_GUIDE.md).

---

## 6. Notebook → dashboard flow

```
Project_Analysis.ipynb (Colab or local)
   ├─ downloads Data/*.dat from Zenodo (upload fallback)
   ├─ imports src/pipeline.py
   └─ writes results/*.csv  ──►  yoochoose_results.zip

Local machine
   ├─ unzip the results into the repository root
   └─ streamlit run Members/Member_06_Interactive_Dashboard/dashboard/app.py
```

`results/` is already committed, so the dashboard also works immediately after cloning
and installing the requirements.

---

## 7. Outputs

`results/` (generated by `src/pipeline.py`, consumed by the dashboard):

| File | Content |
|---|---|
| `kpis.csv` | Headline KPI table |
| `daily_clicks.csv`, `clicks_by_hour.csv` | Traffic over time |
| `top_items.csv`, `category_summary.csv` | Item and category performance |
| `purchases_by_month.csv`, `purchases_by_hour.csv` | Purchase timing |
| `basket_stats.csv` | Mean/median/max basket size and single-item share |
| `buy_vs_nobuy.csv`, `buy_rate_by_clicks.csv` | Conversion behaviour |
| `click_purchase_correlation.csv`, `weak_items.csv` | Evaluation |
| `model_metrics.csv` | Logistic-regression test metrics and baseline |

---

## 8. Methods

* **Cleaning.** Remove exact duplicates, parse timestamps, drop null/invalid keys,
  normalise empty categories, keep only non-negative prices/quantities. A price or
  quantity of `0` means “not recorded”, so those rows are kept.
* **Integration.** Purchase pairs are de-duplicated per `(session_id, item_id)` before a
  left join with clicks, so no click is duplicated. Spark SQL computes category
  performance and an independent session-conversion cross-check.
* **EDA.** Traffic by day/hour, top items, session length and duration distributions.
* **Purchase analysis.** Transactions per month/hour, basket size, buying vs non-buying
  profiles, buy rate by click depth, time to first purchase.
* **Evaluation.** Session and clicked-item conversion, Pearson/Spearman correlation
  between views and purchases, and a Wilson 95% upper bound to flag high-traffic
  low-conversion items against their category baseline.
* **Machine learning.** Logistic regression predicts whether a session buys from four
  features: total clicks, unique items clicked, unique categories clicked, and session
  duration. Training uses a deterministic one-million-session sample (ordered by a hash of
  the session ID) and **balanced class weights** because purchases are rare; the split is
  80/20 and AUC-ROC is the primary metric, with accuracy, precision, recall and F1 for the
  purchase class next to the majority-class baseline.
* **Dashboard.** Streamlit + Plotly, one page: KPI cards, five charts (daily traffic,
  hourly traffic, top items, buy rate by click depth, category traffic vs conversion),
  filters (date range, hours, top-N, category), findings and model metrics.

---

## 9. Key results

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
  far from perfectly correlated.
* Several high-traffic items convert below their category baseline even at the upper
  bound of the Wilson interval (`results/weak_items.csv`).
* The logistic-regression baseline reaches **AUC = 0.738** on a held-out 20% split,
  versus a majority-class accuracy baseline of 0.946. Balanced class weights give recall
  0.52, precision 0.14 and F1 0.22; test accuracy (0.80) is below the trivial baseline by
  design, because the model is trained to find buyers rather than to predict “no
  purchase” for every session.

> Price and quantity are missing (recorded as `0`) in 53% of purchase rows, so revenue is
> deliberately not reported; any revenue figure would be a lower bound.

---

## 10. Verification and limitations

**Tested locally** (Python 3.11.2, PySpark 4.3.0, OpenJDK 21, Windows):

* `python -m py_compile` on the pipeline and dashboard.
* Full pipeline run on the complete dataset: 33,003,876 clicks / 1,150,607 buys; every
  `results/*.csv` written and inspected.
* Dashboard startup and rendering with Streamlit’s `AppTest`: no exceptions; KPIs, five
  charts, findings and model metrics render from `results/`.
* `Project_Analysis.ipynb` executed top-to-bottom locally on a 200,000-row sample
  (`SKIP_INSTALL=1`, `USE_LOCAL_DATA=1`, `SAMPLE_ROWS=200000`).
* The notebook JSON validates with `nbformat`; no absolute local paths are used.

**Not tested here:** execution inside the actual Google Colab runtime (no Colab access in
the development environment). The Colab-only branches were exercised locally in their
non-Colab form, and the download URL was verified independently.

**Other limitations**

* Prices/quantities are missing in 53% of purchase rows.
* Sessions are anonymous; there is no persistent customer identifier.
* The model is a simple baseline on session aggregates with a random split; it is not a
  production classifier or a recommender, and correlation is not causation.
* The raw data is not in Git; `Data/README.md` documents checksums and download locations.

---

## 11. Documentation and licence

* [`docs/PROJECT_REPORT.md`](docs/PROJECT_REPORT.md) — concise project report.
* [`docs/DEMO.md`](docs/DEMO.md) — demo walkthrough and presentation outline.
* [`docs/COLAB_GUIDE.md`](docs/COLAB_GUIDE.md) — beginner guide to running everything in Google Colab.
* [`docs/COMPLIANCE.md`](docs/COMPLIANCE.md) — requirement-to-file compliance checklist.
* [`Data/README.md`](Data/README.md) — dataset source, attribution, schema and checksums.

Dataset © YOOCHOOSE GmbH, licensed under CC BY-NC-ND 4.0; used for non-commercial
academic work. No licence is declared for the project source code; contact the authors
before reuse.
