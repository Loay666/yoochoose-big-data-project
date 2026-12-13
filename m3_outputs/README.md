# M3 outputs — clickstream EDA

Small CSV exports written by `M3_Clickstream_EDA/M3_Clickstream_EDA.ipynb`. They are
committed because they are tiny and let reviewers inspect the results without re-running
the 1.5 GB scan.

| File | Content |
|---|---|
| `session_kpis.csv` | total clicks, unique sessions, unique items, mean/median clicks and duration |
| `daily_clicks.csv` | clicks per calendar day (`date` index, `clicks`) |
| `clicks_by_weekday.csv` | clicks aggregated by weekday |
| `clicks_by_hour.csv` | clicks aggregated by hour of day (UTC). The index column is named `timestamp` because the source Series index kept that name; it contains the hour 0–23. |
| `top_items.csv` | top 15 items by clicks |

Key values: 33,003,944 clicks · 9,249,729 sessions · 52,739 items · 3.57 clicks/session
(median 2) · median duration 2.13 min.

Regenerate with the M3 notebook. The notebook uses a chunked pandas reader over the raw
click file; Spark usage in the project is concentrated in M1, M2, M4 and M5.
