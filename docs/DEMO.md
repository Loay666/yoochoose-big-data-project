# Demo and presentation outline

A short demonstration of the project. The live demo is the Streamlit dashboard; the
notebook shows reproducibility. The slide outline below can be exported to PowerPoint or
Google Slides.

## 1. Before the demo

```bash
pip install -r requirements.txt
streamlit run Members/Member_06_Interactive_Dashboard/dashboard/app.py
```

Open <http://localhost:8501>. The committed `results/` already contains the real outputs,
so no Spark run is needed for the demo.

## 2. Five-minute live demo

1. **Title and scope (30 s).** Yoochoose clickstream analytics: 33.0 million clicks,
   1.15 million purchases, six months of e-commerce activity.
2. **KPI row (30 s).** Point out sessions, conversion (5.51%), transactions and model AUC.
3. **Traffic charts (1 min).** Use the date and hour filters; note the evening peak and
   the long tail in the top-items chart.
4. **Conversion chart (1 min).** Move the top-N slider and show that buy rate rises from
   1.8% at one click to 28.3% at 21+ clicks.
5. **Category chart (30 s).** Select a category and compare traffic with conversion.
6. **Findings (1 min).** Read the month/hour, buying vs non-buying, basket, correlation
   and weak-item findings.
7. **Model panel (30 s).** Explain AUC 0.738 versus the 0.946 majority baseline, and why
   balanced class weights trade accuracy for recall.
8. **Reproducibility (30 s).** Show `Project_Analysis.ipynb` and one command:
   `python -m src.pipeline --results-dir results`.

## 3. Slide outline

| Slide | Content |
|---|---|
| 1 | Title, dataset, course/project |
| 2 | Problem: traffic, conversion, product performance |
| 3 | Dataset: source, licence, size, schema |
| 4 | Architecture: raw data → PySpark pipeline → CSV → dashboard |
| 5 | Preprocessing and integration (dedup, schemas, join) |
| 6 | EDA: daily traffic, hourly peak, long-tail items |
| 7 | Purchase behaviour: conversion, basket, click depth |
| 8 | Evaluation: correlation and weak items |
| 9 | ML: logistic regression, AUC/recall/F1 and baseline |
| 10 | Dashboard demo and key findings |
| 11 | Limitations and next steps |

## 4. Talking points

* The analysis is descriptive and predictive, **not causal**.
* Prices/quantities are missing in 53% of purchase rows, so the project reports counts,
  rates and basket sizes rather than revenue.
* The item catalogue is long-tailed: a small head receives most traffic.
* Conversion is strongly engagement-dependent; the first minutes of a session matter.
* The model is a simple session-level baseline, not a production classifier or a
  recommender.
* The dashboard only reads saved CSVs and never re-runs Spark.

## 5. If asked to reproduce from scratch

Open `Project_Analysis.ipynb` in Colab and run all cells. The notebook downloads the raw
data from Zenodo, imports the same `src/pipeline.py`, writes `results/` and offers the
results as a ZIP. Locally, place the files under `Data/` and run
`python -m src.pipeline --results-dir results`.
