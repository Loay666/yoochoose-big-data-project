# M4 — Purchase & Customer Behaviour Analysis

**File:** `M4_Purchase_Analysis.ipynb`
**Owner:** Member 4

## Role

Analyses purchasing behaviour and compares buying with non-buying sessions using
PySpark and Spark SQL.

**Transaction definition:** all buy events in the same `session_id`.

## Inputs

* `processed/buys_clean.parquet`, `processed/clicks_clean.parquet` (M1 outputs)
* Falls back to the raw `.dat` files if M1 was not run.

## Processing

1. Purchase overview: buy events, transactions, unique items, share of missing prices,
   date range.
2. Transactions by month, weekday and hour (Spark SQL + bar charts).
3. Top 20 purchased items ranked by number of transactions (not quantity, because
   quantity is 0 in more than half of the rows).
4. Basket analysis: unique items per transaction, distribution and summary statistics.
5. Session behaviour: clicks, viewed items, duration, then a left join to buying
   sessions to compare “Buy” vs “No buy”.
6. Purchase rate by click-depth bucket (1, 2, 3–5, 6–10, 11–20, 21+).
7. Time from first click to first purchase.
8. Auto-generated `M4_conclusions.md` from the computed values.

## Outputs

`m4_outputs/*.csv`, `m4_outputs/*.png` and `m4_outputs/M4_conclusions.md`.
All committed. See `m4_outputs/README.md`.

## Key findings

* 1,150,607 buy events → 509,696 transactions → 19,949 distinct items.
* Conversion: 5.51% of sessions bought something.
* 2.06 items per transaction; 50.9% single-item baskets.
* Buying sessions are longer and deeper: 6.5 clicks vs 3.4, median duration 7.9 vs 2.0 min.
* Purchase rate rises monotonically with click depth: 1.8% → 28.3%.
* Median time to first purchase: 14.4 minutes.

## Run

After M1. The path-setup cell handles the working directory.
