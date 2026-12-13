# M4 outputs — purchase analysis

CSV and PNG exports written by `M4_Purchase_Analysis/M4_Purchase_Analysis.ipynb` and
committed for review.

| File | Content |
|---|---|
| `purchase_overview.csv` | buy events, transactions, unique items bought, share of missing prices, date range |
| `purchases_by_month.csv` / `.png` | transactions per month |
| `purchases_by_day.csv` / `.png` | transactions by weekday |
| `purchases_by_hour.csv` / `.png` | transactions by hour (UTC) |
| `top_purchased_items.csv` / `.png` | top 20 items by number of transactions |
| `basket_stats.csv` | items-per-transaction mean/median/max and single-item share |
| `basket_size_distribution.csv` / `.png` | distribution of unique items per transaction (10+) |
| `buy_vs_nobuy.csv` / `.png` | buying vs non-buying session behaviour |
| `buy_rate_by_clicks.csv` / `.png` | purchase rate by click-depth bucket |
| `time_to_buy.csv` | median/mean minutes from first click to first purchase |
| `M4_conclusions.md` | auto-generated summary of the results |

Key values: 1,150,607 buy events · 509,696 transactions · 19,949 items bought ·
5.51% of sessions converted · 2.06 items/transaction · 50.9% single-item transactions.

Note: `top_purchased_items.csv` keeps `item_id` as a string to avoid Excel/pandas
truncation of the 9-digit identifiers.

Regenerate with the M4 notebook (run M1 first, or let M4 fall back to the raw files).
