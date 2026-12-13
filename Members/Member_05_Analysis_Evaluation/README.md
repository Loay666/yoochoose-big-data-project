# Member 5 — Project-Specific Analysis & Evaluation

## Scope

Conversion rates, click–purchase correlation (Pearson/Spearman), high-traffic
low-conversion items via the Wilson 95% bound, the canonical KPI table, and the
logistic-regression purchase-prediction model with full evaluation.

## Files

| Path | Purpose |
|---|---|
| `Member_05_Analysis_Evaluation.ipynb` | Evaluation + ML notebook |
| `outputs/validation_report.csv` | Cross-checks and CSV presence checks |

Also writes the canonical shared results `results/click_purchase_correlation.csv`,
`weak_items.csv`, `model_metrics.csv`, `kpis.csv` (and idempotently refreshes the
upstream CSVs).

## Methods

`pipeline.click_purchase_correlation` (`pyspark.ml.stat.Correlation`),
`pipeline.weak_items` (Wilson bound vs category baseline),
`pipeline.train_conversion_model` (balanced class weights, 80/20 split, seed 42,
AUC/accuracy/precision/recall/F1 vs majority baseline), `pipeline.build_kpis`.

## Inputs / dependencies

* Full pipeline path via `src/pipeline.py`.
* Depends on: Members 1–4 outputs. Used by: dashboard, project report.

## Run

**Colab:** open → Runtime → Run all.

**Local:**

```bash
jupyter notebook Members/Member_05_Analysis_Evaluation/Member_05_Analysis_Evaluation.ipynb
```

Same environment variables as Member 1, plus `MODEL_SAMPLE` (default 1,000,000).
