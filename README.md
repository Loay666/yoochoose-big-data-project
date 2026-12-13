# Yoochoose Clickstream Big Data Analytics

An academic Big Data project built on the **YOOCHOOSE e-commerce clickstream dataset**
(ACM RecSys Challenge 2015). The project cleans the raw click and purchase logs with
**Apache Spark / PySpark**, integrates the two sources with joins and Spark SQL, explores
session behaviour, analyses purchasing behaviour, and evaluates conversion metrics.

The repository consolidates the work of five team members (M1–M5) into one runnable
pipeline while keeping each member's original deliverables in a clearly named folder.

---

## 1. Problem statement

An online retailer wants to understand how visitors browse and buy:

* How large is the traffic, and when does it happen?
* Which items and categories attract the most attention?
* How long is a typical session, and how often does a session end with a purchase?
* Which sessions/items convert, and which high-traffic items are under-performing?
* How do buying sessions differ from non-buying sessions?

The analysis supports merchandising, campaign timing and conversion optimisation.

---

## 2. Dataset

| Property | Value |
|---|---|
| Name | YOOCHOOSE / RecSys Challenge 2015 dataset |
| Provider | YOOCHOOSE GmbH, for the ACM RecSys Challenge 2015 |
| Period | April – September 2014 |
| Clicks | 33,003,944 click events, 9,249,729 sessions, 52,739 items |
| Purchases | ~1.15 million purchase events |
| Format | CSV (no header), timestamps `YYYY-MM-DDThh:mm:ss.SSSZ` |
| License | [CC BY-NC-ND 4.0](https://creativecommons.org/licenses/by-nc-nd/4.0/) |

**Attribution.** This project uses the Yoochoose dataset created by YOOCHOOSE GmbH for
the ACM RecSys Challenge 2015. The data was collected from a European online retailer;
identifiers and prices were modified by the provider for privacy. The dataset is used
here for non-commercial academic purposes only.

**Original source:** RecSys Challenge 2015 — <https://recsys.acm.org/recsys15/challenge/>,
<http://2015.recsyschallenge.com/>.
Public mirrors of the training files: Kaggle
<https://www.kaggle.com/datasets/chadgostopp/recsys-challenge-2015> and Zenodo
<https://doi.org/10.5281/zenodo.7412233>.

**Reference paper:** Ben-Shimon et al., *RecSys Challenge 2015 and the YOOCHOOSE Dataset*,
RecSys 2015, <https://doi.org/10.1145/2792838.2798723>.

### Data files

```
Data/
├── yoochoose-clicks.dat/yoochoose-clicks.dat   # session_id, timestamp, item_id, category
└── yoochoose-buys.dat/yoochoose-buys.dat       # session_id, timestamp, item_id, price, quantity
```

The two raw files are **not committed to Git** because they total ~1.5 GB and exceed
GitHub's 100 MB per-file limit. They are preserved in the local working copy. See
[`Data/README.md`](Data/README.md) for sizes, SHA-256 checksums and download/placement
instructions. The smaller analysis outputs (`m3_outputs/`, `m4_outputs/`) are committed.

---

## 3. Technologies

* **Apache Spark / PySpark** — ingestion, cleaning, joins, aggregation, Spark SQL
* **Python 3.11+**, **Jupyter Notebook** — pipeline development
* **pandas / NumPy** — streamed EDA (M3) and result export
* **Matplotlib / Seaborn** — charts in the notebooks
* **Parquet** — intermediate storage between pipeline stages

No database server, cloud service, API key or credential is required.

---

## 4. Repository structure

```
yoochoose-big-data-project/
├── README.md
├── requirements.txt
├── .gitignore
│
├── Data/                          # raw dataset (local only, see Data/README.md)
├── processed/                     # Parquet outputs of M1/M2 (local only)
├── m3_outputs/                    # shared CSV results produced by M3 (committed)
├── m4_outputs/                    # shared CSV/PNG results produced by M4 (committed)
│
├── M1_Data_Preprocessing/
│   ├── M1_Data_Preprocessing.ipynb
│   └── README.md
├── M2_Spark_Processing/
│   ├── M2_Spark_Processing_Integration-v2.ipynb
│   └── README.md
├── M3_Clickstream_EDA/
│   ├── M3_Clickstream_EDA.ipynb
│   └── README.md
├── M4_Purchase_Analysis/
│   ├── M4_Purchase_Analysis.ipynb
│   └── README.md
├── M5_Analysis_Evaluation/
│   ├── member5_analysis.py
│   └── README.md
│
└── docs/
    ├── PROJECT_REPORT.md          # concise project report
    └── INTEGRATION_NOTES.md       # audit, path map, known issues, changes made
```

The notebooks keep every original cell; one small path-setup cell was added at the top
of each notebook so that they can run from their member folder while the shared
`Data/`, `processed/`, `m3_outputs/` and `m4_outputs/` paths stay relative to the
repository root. Details: [`docs/INTEGRATION_NOTES.md`](docs/INTEGRATION_NOTES.md).

---

## 5. Team contributions

| Member | Folder | Contribution |
|---|---|---|
| **M1** | `M1_Data_Preprocessing/` | Loads both raw files with explicit schemas, profiles data quality (duplicates, nulls, invalid prices), cleans, converts timestamps, writes `processed/*_clean.parquet`. |
| **M2** | `M2_Spark_Processing/` | Integrates clicks and buys (aggregated buy-side join), adds revenue and `is_purchased`, runs Spark SQL analytics (category performance, top revenue items, session conversion), writes `session_analytics.parquet` and `category_summary.parquet`. |
| **M3** | `M3_Clickstream_EDA/` | Streamed exploratory analysis of 33M clicks: daily/monthly volume, top items, session-length and duration distributions, weekday/hour patterns; exports `m3_outputs/`. |
| **M4** | `M4_Purchase_Analysis/` | Purchase and customer-behaviour analysis with Spark SQL: transactions by month/day/hour, top purchased items, basket size, buying vs non-buying sessions, buy rate by click depth, time-to-buy; exports `m4_outputs/` and conclusions. |
| **M5** | `M5_Analysis_Evaluation/` | Standalone PySpark evaluation: click statistics, session conversion, click/purchase Pearson & Spearman correlation, high-click/low-purchase item detection with Wilson confidence bounds, revenue KPIs, weekly conversion, and a Spark SQL cross-check. |

---

## 6. Pipeline flow

```
Data/yoochoose-clicks.dat ─┐
Data/yoochoose-buys.dat  ──┴─► M1 clean ─► processed/*_clean.parquet
                                              │
                                              ├─► M2 join + Spark SQL ─► processed/session_analytics.parquet
                                              │                          processed/category_summary.parquet
                                              ├─► M4 purchase analysis ─► m4_outputs/*.csv + *.png
                                              └─► M5 evaluation ────────► results/*.csv
Data/yoochoose-clicks.dat ────────────────────► M3 clickstream EDA ────► m3_outputs/*.csv
```

Run order: **M1 → M2 → M3 → M4 → M5**. M2 and M4 fall back to the raw files if M1
outputs are missing; M5 always reads the raw files.

---

## 7. Setup and execution

### 7.1 Prerequisites

* Python 3.11 or newer (the original runs used Python 3.12)
* Java 17 or 21 (required by Spark 4.x; Spark 3.5 also supports Java 17)
* ~8 GB free RAM recommended for a comfortable local run; the pipeline is designed
  for `local[*]` with a 4 GB driver
* Optional on Windows: `winutils.exe` / `hadoop.dll` for writing Parquet. M1/M2/M4 look
  for `C:\hadoop\hadoop-3.5.0\bin\winutils.exe` and set `HADOOP_HOME` automatically if present.

### 7.2 Install

The GitHub repository is private; clone it with an account that has access.

```bash
git clone https://github.com/Loay666/yoochoose-big-data-project.git
cd yoochoose-big-data-project

python -m venv .venv
# Windows
.venv\Scripts\activate
# Linux / macOS
source .venv/bin/activate

pip install -r requirements.txt
```

### 7.3 Add the dataset

Download `yoochoose-clicks.dat` and `yoochoose-buys.dat` from the mirror listed in
[`Data/README.md`](Data/README.md), then place them exactly here:

```
Data/yoochoose-clicks.dat/yoochoose-clicks.dat
Data/yoochoose-buys.dat/yoochoose-buys.dat
```

PowerShell helper (from the repository root):

```powershell
New-Item -ItemType Directory -Force Data/yoochoose-clicks.dat, Data/yoochoose-buys.dat
Move-Item <downloads>\yoochoose-clicks.dat Data/yoochoose-clicks.dat/
Move-Item <downloads>\yoochoose-buys.dat  Data/yoochoose-buys.dat/
```

### 7.4 Run the notebooks

Launch Jupyter from the repository root:

```bash
jupyter lab
```

Open and run, in order:

1. `M1_Data_Preprocessing/M1_Data_Preprocessing.ipynb`
2. `M2_Spark_Processing/M2_Spark_Processing_Integration-v2.ipynb`
3. `M3_Clickstream_EDA/M3_Clickstream_EDA.ipynb`
4. `M4_Purchase_Analysis/M4_Purchase_Analysis.ipynb`

Or execute them headlessly (the path-setup cell handles the working directory):

```bash
jupyter nbconvert --to notebook --execute --inplace M1_Data_Preprocessing/M1_Data_Preprocessing.ipynb
jupyter nbconvert --to notebook --execute --inplace M2_Spark_Processing/M2_Spark_Processing_Integration-v2.ipynb
jupyter nbconvert --to notebook --execute --inplace M3_Clickstream_EDA/M3_Clickstream_EDA.ipynb
jupyter nbconvert --to notebook --execute --inplace M4_Purchase_Analysis/M4_Purchase_Analysis.ipynb
```

### 7.5 Run the M5 evaluation

From the repository root:

```bash
python M5_Analysis_Evaluation/member5_analysis.py \
  --clicks Data/yoochoose-clicks.dat/yoochoose-clicks.dat \
  --buys   Data/yoochoose-buys.dat/yoochoose-buys.dat \
  --out results
```

`spark-submit M5_Analysis_Evaluation/member5_analysis.py ...` works as well when Spark
is installed as a standalone distribution. With a pip-installed PySpark, the `python`
form above is the simplest option.

Output: CSV folders under `results/` (`top_items/`, `clicks_by_hour/`, `clicks_by_day/`,
`weak_items/`, `weekly_conversion/`). Without `--buys`, only the click statistics run.

Expected run time on a modern laptop: M1 and M3 are the heavy steps (1.5 GB raw file);
the whole pipeline typically takes a few tens of minutes with a warm page cache.

---

## 8. Analytical methods

* **Data quality audit:** duplicate counts, null counts, invalid (negative) prices and
  quantities, zero price/quantity treated as “not recorded” rather than deleted.
* **Cleaning:** de-duplication, timestamp parsing, key completeness, positive IDs.
* **Integration:** buy events aggregated per `(session_id, item_id)` before the left join
  to avoid click duplication; `revenue = price × quantity` only when both are > 0.
* **Spark SQL aggregation:** category performance, top revenue items, session conversion,
  transactions by month/weekday/hour, basket composition.
* **Statistics:** percentiles via `percentile_approx`, Pearson and Spearman correlation
  between clicks and purchases, Wilson 95% upper bound for item conversion rates.
* **Evaluation:** conversion rates, click/purchase correlation, weekly conversion trend,
  independent Spark SQL recomputation of the session conversion rate as a consistency check.

The project is descriptive/analytical; it does not train a predictive ML model, so no
train/test model metrics are reported. (The original challenge was a purchase-prediction
competition; this project covers the analytics track.)

---

## 9. Key results (from the committed outputs)

**Traffic and sessions (M3)**

* 33,003,944 clicks, 9,249,729 sessions, 52,739 unique items.
* 3.57 clicks per session on average; median 2.
* Median session duration 2.13 minutes (mean 6.36).
* Peak traffic around 18:00–19:00 UTC; the catalog is strongly long-tailed (top 15 items
  receive ~3.4% of all clicks).

**Purchases (M4)**

* 1,150,607 buy events in 509,696 transactions, 19,949 distinct items bought.
* 5.51% of sessions ended with a purchase.
* 2.06 unique items per transaction; 50.9% of transactions contain a single item.
* Buying sessions: 6.5 clicks / 7.9 min median duration vs 3.4 clicks / 2.0 min for
  non-buying sessions.
* Purchase rate rises from 1.8% (1-click sessions) to 28.3% (21+ clicks).
* Median time from first click to first purchase: 14.4 minutes.
* Busiest purchase month: August 2014; busiest hour: 18:00 UTC.

**Category/conversion (M2, M5)** — the category summary and conversion tables are
written to `processed/category_summary.parquet` and the M5 `results/` folders when the
pipeline is executed; they are queryable directly with Spark.

> Price and quantity are missing (recorded as 0) in 53% of purchase rows, so any revenue
> figure is a **lower bound**.

---

## 10. Data and reproducibility notes

* Raw data and large Parquet files are **not in Git**. This is a GitHub file-size
  limitation, not a data loss: the files remain in the local working copy and are fully
  reproducible from the notebooks. Checksums are documented in `Data/README.md` and
  `processed/README.md`.
* Notebook outputs embedded in the `.ipynb` files were produced on the authors' machines;
  absolute paths shown in old logs (e.g. `C:\Users\Asus\...`) are historical and do not
  affect execution.
* M3 uses a chunked pandas reader rather than Spark because the click file is a single
  CSV that fits comfortably in streamed memory; Spark is used for the cleaning,
  integration, SQL aggregation and evaluation stages (M1, M2, M4, M5).
* M5 has no pre-computed output committed; it must be run once to create `results/`.
* The repository contains no dashboard: the published deliverables are notebooks, the
  M5 evaluation script and their exported CSV/PNG artefacts.
* Verified in a clean environment with **PySpark 4.3.0 / OpenJDK 21 / Python 3.11** on a
  300k-row subset: Spark cleaning, join, Spark SQL, Parquet round-trip and the complete
  M5 script all pass. The full 33M-row run was not repeated during repository
  consolidation; the committed outputs are the members' originals (checksum-verified).

---

## 11. Documentation

* [`docs/PROJECT_REPORT.md`](docs/PROJECT_REPORT.md) — concise report: problem, data,
  methodology, Spark usage, results, conclusion.
* [`docs/INTEGRATION_NOTES.md`](docs/INTEGRATION_NOTES.md) — full audit, dependency map,
  duplicates/overlaps, changes made during consolidation, known limitations.
* Member READMEs in each `M*/` folder — inputs, outputs and run notes.

---

## 12. Attribution and licence

Dataset © YOOCHOOSE GmbH, licensed under CC BY-NC-ND 4.0; used for non-commercial
academic work. No licence is declared for the project source code; contact the authors
before reuse.
