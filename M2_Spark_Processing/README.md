# M2 — Spark Processing & Data Integration

**File:** `M2_Spark_Processing_Integration-v2.ipynb`
**Owner:** Member 2

## Role

Second stage. Integrates clicks and purchases, enriches them, runs Spark SQL analytics
and produces session/category datasets for later analysis.

## Inputs

* `processed/clicks_clean.parquet`, `processed/buys_clean.parquet` (M1 outputs)
* Falls back to the raw `.dat` files with the same cleaning logic if M1 was not run.

## Processing

1. Normalise `category` (`NULL` → `"0"`).
2. Compute `revenue = price * quantity` only when both are > 0.
3. Aggregate buys per `(session_id, item_id)` (`first_buy_ts`, `quantity_bought`,
   `revenue`) **before** joining, so repeated clicks do not duplicate purchases.
4. Left-join clicks with the aggregated buys and add `is_purchased`.
5. Spark SQL queries:
   * category performance (clicks, unique sessions, converted clicks, conversion rate),
   * top 10 items by recorded revenue,
   * overall session conversion.
6. Build `session_analytics`: clicks, unique items/categories, session start/end,
   duration in seconds, converted flag.

## Outputs

```
processed/session_analytics.parquet
processed/category_summary.parquet
```

Both are single named Parquet files written with the same `repartition(1)` helper as M1.

## Run

After M1 (or directly — the fallback reads the raw files). The path-setup cell handles
the working directory.

## Notes

* The notebook is named `…-v2` in the original archive; the name is preserved.
* The `save_parquet` helper is duplicated from M1 on purpose (self-contained notebooks).
  See `docs/INTEGRATION_NOTES.md`.
