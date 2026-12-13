# Member 1 — Data Understanding & Preprocessing

## Scope

Understand the YOOCHOOSE dataset (source, files, schema), inspect raw data quality
(missing values, invalid identifiers, duplicates), apply the shared cleaning rules
from `src/pipeline.py`, and produce a before/after quality report.

## Files

| Path | Purpose |
|---|---|
| `Member_01_Data_Understanding_Preprocessing.ipynb` | Inspection, audit and cleaning notebook |
| `outputs/data_quality_report.csv` | Before/after row counts, duplicates and nulls |

## Methods

PySpark CSV reads with explicit schemas, `dropDuplicates`, timestamp parsing,
null/invalid-key filtering, category normalisation. All cleaning is delegated to
`pipeline.clean_clicks` / `pipeline.clean_buys` — no re-implementation.

## Inputs / dependencies

* Raw `Data/yoochoose-clicks.dat`, `Data/yoochoose-buys.dat` (download instructions
  in `Data/README.md`; auto-downloaded from Zenodo in Colab).
* Depends on: nothing. Output feeds Members 2–5 (each re-runs the same cleaning).

## Run

**Colab:** open the notebook → Runtime → Run all. Optionally set `SAMPLE_ROWS`
for a quick test.

**Local:**

```bash
pip install -r requirements.txt
# place the .dat files under Data/ (see Data/README.md)
SampleRows equivalent: SAMPLE_ROWS=200000 jupyter notebook Members/Member_01_Data_Understanding_Preprocessing/Member_01_Data_Understanding_Preprocessing.ipynb
```

Env vars: `SAMPLE_ROWS`, `RESULTS_DIR`, `OUTPUTS_DIR`, `SPARK_DRIVER_MEMORY`,
`USE_LOCAL_DATA`, `SKIP_INSTALL`, `GITHUB_TOKEN` (only if the repo is private).
