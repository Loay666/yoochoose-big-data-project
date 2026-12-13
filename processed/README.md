# Processed Parquet outputs (not committed)

This folder is written by the PySpark pipeline and is the integration point between the
members.

| File | Written by | Content | Size (bytes) |
|---|---|---|---:|
| `clicks_clean.parquet` | M1 | cleaned clicks (`session_id`, `timestamp`, `item_id`, `category`) | 475,974,544 |
| `buys_clean.parquet` | M1 | cleaned purchases (`session_id`, `timestamp`, `item_id`, `price`, `quantity`) | 18,838,434 |
| `session_analytics.parquet` | M2 | one row per session: clicks, unique items/categories, start/end, duration, converted flag | 231,361,832 |
| `category_summary.parquet` | M2 | category-level clicks, sessions, conversions, click conversion rate | 7,347 |

SHA-256 checksums (current local copies):

```
clicks_clean.parquet     6C5A21AD383C0E51C161DEC6380E0BBC48F8C046ACA622EFB7F945A4DD215EB7
buys_clean.parquet       3F2F02002A6102BE0E4209E9FF28FAB5C63983298EF00D634F7FC389BF56F740
session_analytics.parquet E1B756AA24C5099A2090F17FEABEE4AB696BAD7758F42524202085761505287B
category_summary.parquet 7B8079600034675AD8404E97F24C90C610FC306396D555BD1D010E4E1356E7D4
```

These files are **excluded from Git** because three of them exceed GitHub's 100 MB
per-file limit. They are regenerated deterministically by the notebooks:

```bash
jupyter nbconvert --to notebook --execute --inplace M1_Data_Preprocessing/M1_Data_Preprocessing.ipynb
jupyter nbconvert --to notebook --execute --inplace M2_Spark_Processing/M2_Spark_Processing_Integration-v2.ipynb
```

M2 and M4 can fall back to the raw files if `*_clean.parquet` is missing, but running
M1 first is the documented path.
