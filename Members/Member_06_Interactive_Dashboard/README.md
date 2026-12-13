# Member 6 — Interactive Dashboard

## Scope

A single-page Streamlit + Plotly dashboard that visualises the canonical
`results/*.csv` produced by the PySpark pipeline. It never re-runs Spark.

## Files

| Path | Purpose |
|---|---|
| `Member_06_Interactive_Dashboard.ipynb` | Colab launcher: installs Streamlit, clones the repo, starts the dashboard and shows the proxy link |
| `dashboard/app.py` | The Streamlit application |
| `screenshots/` | Optional dashboard screenshots for the presentation |

## Features

* 8 KPI cards (traffic, sessions, conversion, transactions, time-to-buy, model).
* 5 charts: daily traffic, hourly traffic, top items, buy rate by click depth,
  category traffic vs conversion.
* Sidebar filters: date range, hour range, top-N, category.
* Key findings panel and purchase-prediction model metrics.

## Inputs / dependencies

* Reads `results/*.csv` at the repository root (override with
  `YOOCHOOSE_RESULTS_DIR`). Depends on: Members 3–5 outputs.

## Run

**Colab:** open `Member_06_Interactive_Dashboard.ipynb` → Runtime → Run all.
No dataset download needed; the notebook prints a dashboard link.

**Local:**

```bash
pip install -r requirements.txt
streamlit run Members/Member_06_Interactive_Dashboard/dashboard/app.py
```

Open <http://localhost:8501>. If `results/` is missing the dashboard shows the
pipeline command instead of failing.
