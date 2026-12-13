# Project Report — Yoochoose Clickstream Analytics

## 1. Problem

An online retailer generates a very large volume of click and purchase events. The goal
is to turn those raw logs into an understandable picture of traffic, product interest and
purchasing behaviour, and to quantify how often browsing becomes buying. The results can
guide merchandising, campaign timing and conversion improvements.

## 2. Dataset

The project uses the **YOOCHOOSE dataset** released for the **ACM RecSys Challenge 2015**
(YOOCHOOSE GmbH; CC BY-NC-ND 4.0). It covers six months of activity (April–September
2014) of a European online retailer.

* `yoochoose-clicks.dat`: 33,003,944 clicks, 9,249,729 sessions, 52,739 items.
  Columns: session ID, timestamp, item ID, category context.
* `yoochoose-buys.dat`: ~1.15 million purchase events. Columns: session ID, timestamp,
  item ID, price, quantity.
* About 53% of purchase rows have price and quantity recorded as 0 (unknown), so revenue
  is treated as a lower bound.

Source: <https://recsys.acm.org/recsys15/challenge/>; mirror
<https://www.kaggle.com/datasets/chadgostopp/recsys-challenge-2015>. The raw files are
not committed to Git because of their size; see `Data/README.md`.

## 3. Methodology

The pipeline is split across five members and runs in the order M1 → M2 → M3 → M4 → M5.

1. **Preprocessing (M1, PySpark).** Explicit schemas, duplicate/null/invalid-value audit,
   timestamp parsing, removal of invalid rows, and Parquet export of cleaned clicks and
   purchases. Zero prices/quantities are kept because 0 means “not recorded”.
2. **Integration and Spark SQL (M2, PySpark).** Purchases are aggregated per
   `(session_id, item_id)` before a left join with clicks; the joined table adds
   `quantity_bought`, `revenue` and `is_purchased`. Spark SQL computes category
   performance, top revenue items and session conversion. Per-session analytics and the
   category summary are written to Parquet.
3. **Clickstream EDA (M3, pandas streaming).** A chunked pass over the 1.5 GB click file
   produces daily/monthly traffic, top items, session-length and duration distributions,
   and weekday/hour profiles, exported as CSV.
4. **Purchase analysis (M4, PySpark + Spark SQL).** Transaction definition = all buy
   events in one session. The analysis covers transactions by month/day/hour, top
   purchased items, basket size, buying vs non-buying session behaviour, purchase rate by
   click depth, time-to-buy, and an auto-generated conclusions file.
5. **Evaluation (M5, PySpark).** Click statistics, session and clicked-item conversion,
   Pearson/Spearman correlation between views and purchases, detection of high-traffic /
   low-conversion items using a Wilson 95% upper bound against the category baseline,
   revenue KPIs, weekly conversion, and an independent Spark SQL cross-check of the
   conversion rate.

### Spark usage

Spark is used for the data-quality audit and cleaning (M1), the buy/click join and all
Spark SQL aggregations (M2, M4), and the statistical/evaluation layer including
`pyspark.ml.stat.Correlation` and validation queries (M5). M3 intentionally uses a
streamed pandas pass for a single-file scan; Spark coverage is provided by the other four
stages.

## 4. Results

**Traffic (M3)**

* 33,003,944 clicks, 9,249,729 sessions, 52,739 items.
* Mean 3.57 clicks/session, median 2; median session duration 2.13 min.
* Traffic peaks around 18:00–19:00 UTC; the item catalog is long-tailed.
* Daily volume varies across the six months (see `m3_outputs/daily_clicks.csv`).

**Purchases (M4)**

* 1,150,607 buy events, 509,696 transactions, 19,949 distinct items purchased.
* Session conversion: **5.51%**.
* Basket: mean 2.06 unique items, median 1; 50.9% single-item transactions.
* Buying sessions: 6.5 clicks and 7.9 min median duration, vs 3.4 clicks and 2.0 min for
  non-buying sessions.
* Purchase rate grows with engagement: 1.8% (1 click) → 3.1% (2) → 5.7% (3–5) → 12.2%
  (6–10) → 21.7% (11–20) → 28.3% (21+).
* Median time from first click to first purchase: 14.4 minutes.
* Busiest purchase month: August 2014; busiest day: Sunday; busiest hour: 18:00 UTC.

**Integration / evaluation (M2, M5)**

* Category-level conversion and session analytics are available in
  `processed/category_summary.parquet` and `processed/session_analytics.parquet`.
* M5 validates the conversion computation with an independent Spark SQL join (the script
  asserts equality) and reports click/purchase correlation plus weak-item candidates under
  `results/` after execution.

## 5. Evaluation

This project is an analytics study, not a predictive-modelling task, so no train/test
model metrics are claimed. Evaluation consists of:

* consistency checks between independent implementations (Spark DataFrame vs Spark SQL
  conversion rate in M5),
* internal sanity checks (valid ranges, purchased pairs with no click),
* comparison of the computed totals with the dataset's published totals,
* descriptive statistics with percentiles rather than means alone for skewed quantities.

## 6. Conclusion

The dataset shows a high-traffic, long-tail e-commerce catalogue with short browsing
sessions and a low but strongly engagement-dependent conversion rate. Users who click
more and stay longer are substantially more likely to buy; the first minutes of a session
are decisive (median 14.4 min to first purchase). Merchandising and recommendation effort
should therefore focus on the head of the item distribution and on early-session
interventions, especially during the late-afternoon peak and the August high season.

## 7. Limitations

* Revenue is a lower bound: 53% of purchase rows lack price/quantity.
* Sessions are anonymous; there is no persistent customer identifier, so cross-session
  behaviour cannot be analysed.
* No predictive model or dashboard is included in the current deliverables.
* The raw data exceeds GitHub's file limits and is distributed via the official source.

## 8. References

1. Ben-Shimon, D., Friedmann, M., Tsikinovsky, A., Hörle, J., Rokach, L., Shapira, B.
   (2015). *RecSys Challenge 2015 and the YOOCHOOSE Dataset.* RecSys ’15.
   <https://doi.org/10.1145/2792838.2798723>
2. ACM RecSys Challenge 2015. <https://recsys.acm.org/recsys15/challenge/>
3. Yoochoose dataset mirror. <https://www.kaggle.com/datasets/chadgostopp/recsys-challenge-2015>
4. Apache Spark documentation. <https://spark.apache.org/docs/latest/>
