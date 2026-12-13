# M3 — Clickstream Exploratory Data Analysis

**File:** `M3_Clickstream_EDA.ipynb`
**Owner:** Member 3

## Role

Exploratory analysis of the 33 million click events: traffic volume over time, product
popularity, session behaviour and weekday/hour activity patterns.

## Input

```
Data/yoochoose-clicks.dat/yoochoose-clicks.dat
```

## Processing

The notebook streams the 1.5 GB CSV with `pandas.read_csv(..., chunksize=2_000_000)` and
accumulates:

* clicks per item, per hour, per day (with per-chunk session aggregation merged afterwards),
* session length and duration from the per-chunk min/max timestamps,
* monthly totals, weekday totals.

Matplotlib/Seaborn charts are produced inline.

## Outputs

```
m3_outputs/session_kpis.csv
m3_outputs/daily_clicks.csv
m3_outputs/clicks_by_weekday.csv
m3_outputs/clicks_by_hour.csv
m3_outputs/top_items.csv
```

The CSVs are committed (they are small). See `m3_outputs/README.md`.

## Key findings

* 33,003,944 clicks from 9,249,729 sessions over 52,739 items.
* Mean 3.57 clicks/session, median 2; median session duration 2.13 minutes.
* Long-tailed catalog: the top 15 items account for a small fraction of all clicks.
* Traffic peaks in the late afternoon/evening (UTC); daily volume is uneven across
  April–September 2014.

## Run

Open the notebook and run all cells. The path-setup cell switches to the repository root.

## Notes

* This stage uses pandas rather than Spark because it only needs a single streaming pass
  over one file. Spark processing is covered by M1, M2, M4 and M5; the overall project
  therefore still meets the Spark requirement.
* Existing embedded outputs in the `.ipynb` come from the original author's run.
