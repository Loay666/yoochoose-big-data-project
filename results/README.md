# `results/` — dashboard inputs

Every file here is produced by the canonical PySpark pipeline and consumed by
`dashboard/app.py`. The dashboard never recomputes anything, so this folder is the only
contract between the analysis and the visualisation.

## How to regenerate

Local (uses `processed/*_clean.parquet` when present, otherwise the raw `.dat` files):

```bash
python -m src.pipeline --results-dir results
```

From the raw files explicitly:

```bash
python -m src.pipeline --raw --results-dir results
```

In Google Colab, run `Project_Analysis.ipynb` top-to-bottom; it writes the same files and
offers a ZIP download.

## Files

| File | Content |
|---|---|
| `kpis.csv` | Headline metrics used in the dashboard KPI cards |
| `daily_clicks.csv` | Clicks per calendar day |
| `clicks_by_hour.csv` | Clicks per hour of day (UTC) |
| `top_items.csv` | Top 50 most clicked items |
| `category_summary.csv` | Top 50 categories: clicks, sessions, bought clicks, conversion % |
| `purchases_by_month.csv` | Transactions per month |
| `purchases_by_hour.csv` | Transactions per hour (UTC) |
| `purchases_by_weekday.csv` | Transactions per weekday |
| `top_purchased_items.csv` | Top 20 purchased items by number of transactions |
| `basket_size_distribution.csv` | Transactions by number of distinct items (size capped at 10) |
| `basket_stats.csv` | Mean/median/max basket size and single-item share |
| `purchase_overview.csv` | Buy events, transactions, purchased items, missing-price share, date range |
| `buy_vs_nobuy.csv` | Buying vs non-buying session profile |
| `buy_rate_by_clicks.csv` | Buy rate by session click-depth bucket |
| `time_to_buy.csv` | Median/mean minutes from session start to first purchase |
| `click_purchase_correlation.csv` | Pearson and Spearman correlation between item views and purchases |
| `weak_items.csv` | High-traffic items whose Wilson 95% upper conversion bound is below their category baseline |
| `model_metrics.csv` | Logistic-regression test metrics (AUC, accuracy, precision, recall, F1, baseline) |

## Notes

* Prices and quantities are recorded as `0` (unknown) in a large share of purchase rows,
  so revenue is deliberately not reported.
* The model metrics are computed on a random 20% test split of a capped sample of
  sessions (`--model-sample`, default 1,000,000). Precision, recall and F1 refer to the
  purchase class (label = 1).
* Regenerating the folder overwrites these files; it does not touch `m3_outputs/` or
  `m4_outputs/`, which are the original member deliverables.
