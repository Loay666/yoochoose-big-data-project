# Member 3 — Clickstream Exploratory Data Analysis

## Scope

Quantify traffic (clicks, sessions, items), analyse daily/hourly patterns, top
items and categories, profile session depth and duration, and produce charts with
written interpretations.

## Files

| Path | Purpose |
|---|---|
| `Member_03_Clickstream_EDA.ipynb` | EDA notebook |
| `outputs/session_summary.csv` | Compact session profile |

Also writes the canonical shared results `results/daily_clicks.csv`,
`clicks_by_hour.csv`, `top_items.csv`, `category_summary.csv` (used by the
dashboard) via `pipeline.click_statistics`.

## Methods

Spark aggregations over the flagged clickstream; matplotlib charts rendered from
the saved CSVs so they match the dashboard exactly.

## Inputs / dependencies

* Cleaned data + `click_flags` (Members 1–2 logic via `src/pipeline.py`).
* Depends on: Members 1–2. Used by: Member 5, dashboard, report.

## Run

**Colab:** open → Runtime → Run all.

**Local:**

```bash
jupyter notebook Members/Member_03_Clickstream_EDA/Member_03_Clickstream_EDA.ipynb
```

Same environment variables as Member 1.
