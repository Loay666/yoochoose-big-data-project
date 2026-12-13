# Member 4 — Purchase & Customer Behavior Analysis

## Scope

Analyse purchase events and transactions, top purchased items, basket
composition, buying vs non-buying sessions, click-depth conversion and purchase
timing patterns.

## Files

| Path | Purpose |
|---|---|
| `Member_04_Purchase_Customer_Behavior.ipynb` | Purchase-analysis notebook |
| `outputs/top_purchased_items.csv` | Top 20 purchased items |
| `outputs/basket_size_distribution.csv` | Basket sizes 1–15 |
| `outputs/purchase_overview.csv` | Purchase aggregates |

Also writes the canonical shared results `results/purchases_by_month.csv`,
`purchases_by_hour.csv`, `basket_stats.csv`, `buy_vs_nobuy.csv`,
`buy_rate_by_clicks.csv` via `pipeline.purchase_statistics`.

## Methods

`pipeline.purchase_statistics` (Spark SQL aggregations), session-level basket
analysis. No customer-level claims — the dataset has no customer identifier.

## Inputs / dependencies

* Cleaned data + session features (Members 1–3 logic via `src/pipeline.py`).
* Depends on: Members 1–3. Used by: Member 5, dashboard, report.

## Run

**Colab:** open → Runtime → Run all.

**Local:**

```bash
jupyter notebook Members/Member_04_Purchase_Customer_Behavior/Member_04_Purchase_Customer_Behavior.ipynb
```

Same environment variables as Member 1.
