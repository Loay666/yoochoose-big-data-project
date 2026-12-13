# M5 — Project-Specific Analysis & Evaluation

**File:** `member5_analysis.py`
**Owner:** Member 5

## Role

Standalone PySpark script for the analytical/evaluation layer: descriptive click
statistics, conversion, correlation between views and purchases, detection of
high-traffic/low-conversion items, revenue KPIs, weekly conversion and an independent
Spark SQL cross-check of the main conversion metric.

## Inputs (command line)

```
--clicks   path to yoochoose-clicks.dat   (required)
--buys     path to yoochoose-buys.dat     (optional)
--out      output folder                  (default: results)
--min-views minimum views for weak-item detection (default: 100)
```

Without `--buys`, only the click statistics are produced; conversion, revenue and
purchase analyses are skipped with a message.

## Methods

1. **Cleaning** — explicit schemas, drop null keys, de-duplicate; data cached on disk.
2. **Click statistics** — sessions, mean/median clicks, single-click share, median
   duration; exports top 100 items, clicks per hour, clicks per day.
3. **Conversion** — session-level and clicked-item-level conversion from the distinct
   `(session_id, item_id)` pairs.
4. **Click vs purchase relationship** — Pearson and Spearman correlation using
   `VectorAssembler` + `Correlation` from `pyspark.ml.stat`.
5. **Weak items** — items with views ≥ max(P90, `--min-views`) whose Wilson 95% upper
   bound for their conversion rate is below their category baseline; ranked by estimated
   missed sales.
6. **KPIs** — revenue (price units), average order value, revenue per session, share of
   purchase rows without price/quantity.
7. **Validation** — recomputes session conversion with a Spark SQL join and asserts it
   matches the DataFrame result; also counts purchased pairs that have no click.
8. **Weekly conversion** — sessions and conversion rate per week.

## Run (from the repository root)

```bash
python M5_Analysis_Evaluation/member5_analysis.py \
  --clicks Data/yoochoose-clicks.dat/yoochoose-clicks.dat \
  --buys   Data/yoochoose-buys.dat/yoochoose-buys.dat \
  --out results
```

`spark-submit` can be used if a standalone Spark distribution is installed.

## Outputs

Spark CSV output folders under `results/`:

* `top_items/`
* `clicks_by_hour/`
* `clicks_by_day/`
* `weak_items/` (only with `--buys`)
* `weekly_conversion/` (only with `--buys`)

These outputs are **not committed** because the script has not been executed inside this
repository yet; run the command above once to generate them. Key statistics are printed
to the console during the run.

## Notes

* The script uses `coalesce(1).write.csv(...)`, so each output is a folder containing one
  `part-*.csv` file.
* `spark.sql.shuffle.partitions` is 64 and the session timezone is UTC.
* A run over the full dataset takes several minutes on a laptop; the weak-item query is
  the most expensive step.
