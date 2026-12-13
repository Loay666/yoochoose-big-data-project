# Member 2 — Spark Processing & Integration

## Scope

Read and clean the raw files with PySpark, integrate clicks and purchases via a
de-duplicated `(session_id, item_id)` left join, create the per-click `bought`
flag and session-level features, and demonstrate Spark SQL on the integrated data.

## Files

| Path | Purpose |
|---|---|
| `Member_02_Spark_Processing_Integration.ipynb` | Integration notebook |
| `outputs/integration_report.csv` | Row-preservation and SQL cross-check stats |

## Methods

`pipeline.build_click_flags`, `pipeline.build_sessions`, Spark SQL temporary view
`clickstream`, category conversion summary, independent session-conversion
cross-check.

## Inputs / dependencies

* Raw `Data/*.dat` + shared cleaning (`pipeline.clean_clicks`, `clean_buys`).
* Depends on: Member 1 cleaning rules. Output (`click_flags`, `sessions`) feeds
  Members 3–5.

## Run

**Colab:** open → Runtime → Run all.

**Local:**

```bash
jupyter notebook Members/Member_02_Spark_Processing_Integration/Member_02_Spark_Processing_Integration.ipynb
```

Same environment variables as Member 1.
