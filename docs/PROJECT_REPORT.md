# Project Report — Yoochoose Clickstream Analytics

## 1. Problem

An online retailer generates a very large volume of click and purchase events. The goal
is to turn those raw logs into an understandable picture of traffic, product interest and
purchasing behaviour, quantify how often browsing becomes buying, and build a simple
baseline that ranks sessions by purchase probability. The results can guide
merchandising, campaign timing and conversion improvements.

## 2. Dataset

The project uses the **YOOCHOOSE dataset** released for the **ACM RecSys Challenge 2015**
(YOOCHOOSE GmbH; CC BY-NC-ND 4.0). It covers six months of activity (April–September
2014) of a European online retailer.

* `yoochoose-clicks.dat`: 33,003,876 cleaned click events, 9,249,729 sessions, 52,739
  items. Columns: session ID, timestamp, item ID, category context.
* `yoochoose-buys.dat`: 1,150,607 cleaned purchase events in 509,696 transactions.
  Columns: session ID, timestamp, item ID, price, quantity.
* Price and quantity are recorded as 0 (unknown) in 53% of purchase rows, so revenue is
  deliberately not reported.

Source: <https://recsys.acm.org/recsys15/challenge/>; public mirror
[Zenodo](https://doi.org/10.5281/zenodo.7412233) (used by the notebook) and
[Kaggle](https://www.kaggle.com/datasets/chadgostopp/recsys-challenge-2015). The raw files
are not committed to Git because of their size; see `Data/README.md`.

## 3. Architecture

```
Data/*.dat
   │  src/pipeline.py: clean → integrate → aggregate → evaluate → model
   ▼
results/*.csv  ──►  Members/Member_06_Interactive_Dashboard/dashboard/app.py (Streamlit + Plotly, read-only)
       ▲
       ├── Project_Analysis.ipynb (Google Colab: end-to-end canonical run)
       └── Members/Member_01..05 notebooks (per-stage academic workspaces)
```

The work is organised into six member folders under `Members/`, each with its own
notebook, README and `outputs/` reports. All notebooks reuse the single shared
implementation in `src/pipeline.py`; no cleaning or analysis logic is duplicated.

* **`src/pipeline.py`** implements the complete PySpark pipeline: cleaning, the
  de-duplicated click/purchase join, Spark SQL aggregations, purchase behaviour,
  correlation, weak-item detection, the logistic-regression model and CSV export.
* **`Project_Analysis.ipynb`** is the reproducible Colab notebook. It installs
  Java/PySpark, downloads the dataset (with upload fallback), imports the pipeline, runs
  it top-to-bottom and produces the dashboard inputs. It never starts Streamlit.
* **`Members/Member_01..05`** notebooks each cover one stage (preprocessing, Spark
  integration, clickstream EDA, purchase behaviour, evaluation + ML) and write their
  stage reports to their own `outputs/` folders.
* **`Members/Member_06_Interactive_Dashboard/dashboard/app.py`** is a single-page dashboard that reads the saved CSVs only. It has
  no Spark dependency and does not recompute any metric.

## 4. Methodology

1. **Preprocessing.** Explicit schemas, duplicate/null/invalid-value audit, timestamp
   parsing, removal of invalid rows. Zero prices/quantities are kept because 0 means
   “not recorded”.
2. **Integration and Spark SQL.** Purchases are de-duplicated per `(session_id, item_id)`
   before a left join with clicks; the joined table adds a `bought` flag. Spark SQL
   computes category performance and an independent session-conversion cross-check.
3. **Clickstream EDA.** Traffic by day and hour, top items, session length and duration
   distributions.
4. **Purchase analysis.** Transactions by month/hour, basket size, buying vs non-buying
   sessions, purchase rate by click depth, time-to-buy.
5. **Evaluation.** Session and clicked-item conversion, Pearson/Spearman correlation
   between views and purchases, and detection of high-traffic / low-conversion items
   using a Wilson 95% upper bound against the category baseline.
6. **Machine learning.** A logistic regression predicts session conversion from four
   behavioural features (total clicks, unique items clicked, unique categories clicked,
   session duration). Training uses a deterministic one-million-session sample and balanced
   class weights because purchases are rare; the data is split 80/20 and the model is
   evaluated with AUC-ROC, accuracy, precision, recall and F1 for the purchase class, next
   to the majority-class baseline.
7. **Visualisation.** Streamlit + Plotly: KPI cards, five charts, filters (date range,
   hours, top-N, category), findings and model metrics.

### Spark usage

Spark is used for cleaning and the data-quality audit, the buy/click join, all Spark SQL
aggregations, session feature construction, the statistical layer
(`pyspark.ml.stat.Correlation`) and the ML model (`VectorAssembler` +
`LogisticRegression`). The notebook runs one Spark session for the whole analysis.

## 5. Results

**Traffic**

* 33,003,876 cleaned clicks, 9,249,729 sessions, 52,739 items.
* Mean 3.57 clicks/session, median 2; median session duration 2.13 min.
* Traffic peaks in the late afternoon/evening (UTC); the item catalogue is long-tailed.

**Purchases**

* 1,150,607 buy events, 509,696 transactions, 19,949 distinct items purchased.
* Session conversion: **5.51%**.
* Basket: mean 2.06 unique items, median 1; 50.9% single-item transactions.
* Buying sessions: 6.5 clicks and 7.9 min median duration, vs 3.4 clicks and 2.0 min for
  non-buying sessions.
* Purchase rate grows with engagement: 1.8% (1 click) → 3.1% (2) → 5.7% (3–5) → 12.2%
  (6–10) → 21.7% (11–20) → 28.3% (21+).
* Median time from first click to first purchase: 14.4 minutes.
* Busiest purchase month: August 2014; busiest hour: 18:00 UTC.

**Evaluation and model**

* Item views and purchases are positively correlated (Pearson 0.843, Spearman 0.744) but
  far from perfectly correlated.
* Several high-traffic items convert below their category baseline at the Wilson upper
  bound; the candidates are in `results/weak_items.csv`.
* The logistic-regression baseline reaches **AUC = 0.738** on a held-out 20% split, versus
  a majority-class accuracy baseline of 0.946. Balanced class weights give recall 0.52,
  precision 0.14 and F1 0.22; test accuracy (0.80) is below the trivial baseline by design,
  because the model is trained to find buyers rather than to predict “no purchase” for
  every session. Precision, recall and F1 refer to the purchase class (label = 1).

## 6. Evaluation

Evaluation combines:

* consistency checks between independent implementations (DataFrame vs Spark SQL
  conversion rate),
* comparison with known dataset totals,
* descriptive statistics with percentiles rather than means alone for skewed quantities,
* a held-out test split for the ML baseline (AUC-ROC, accuracy, precision, recall, F1,
  majority baseline).

The pipeline was executed on the full dataset; the resulting CSVs are committed and are
exactly what the dashboard displays. The Colab notebook was validated locally on a sample;
it was not executed inside the actual Colab runtime.

## 7. Conclusion

The dataset shows a high-traffic, long-tail e-commerce catalogue with short browsing
sessions and a low but strongly engagement-dependent conversion rate. Users who click more
and stay longer are substantially more likely to buy; the first minutes of a session are
decisive (median 14.4 min to first purchase). Merchandising and recommendation effort
should therefore focus on the head of the item distribution and on early-session
interventions, especially during the late-afternoon peak and the August high season. A
simple session-level model already ranks buyers above non-buyers well above chance, which
makes it a useful baseline for a future recommender or a production conversion model.

## 8. Limitations

* Revenue is a lower bound: 53% of purchase rows lack price/quantity, so the project
  reports counts, rates and basket sizes instead.
* Sessions are anonymous; there is no persistent customer identifier, so cross-session
  behaviour cannot be analysed.
* The ML model is a simple, sampled baseline on session aggregates; it has no customer
  history, no cross-validation and no causal interpretation.
* Correlation is not causation: deeper sessions are associated with, but do not cause,
  purchases.
* The raw data exceeds GitHub's file limits and is distributed via the official source.
* The Colab-only path (automatic Zenodo download, Colab secret clone) was validated
  statically and locally in its non-Colab branch, not in the live Colab runtime.

## 9. References

1. Ben-Shimon, D., Friedmann, M., Tsikinovsky, A., Hörle, J., Rokach, L., Shapira, B.
   (2015). *RecSys Challenge 2015 and the YOOCHOOSE Dataset.* RecSys ’15.
   <https://doi.org/10.1145/2792838.2798723>
2. ACM RecSys Challenge 2015. <https://recsys.acm.org/recsys15/challenge/>
3. Yoochoose dataset mirror (Zenodo). <https://doi.org/10.5281/zenodo.7412233>
4. Yoochoose dataset mirror (Kaggle).
   <https://www.kaggle.com/datasets/chadgostopp/recsys-challenge-2015>
5. Apache Spark documentation. <https://spark.apache.org/docs/latest/>
