# Integration Notes — audit and consolidation record

This document records the state of the original member deliverables, how they were
consolidated, what was intentionally left untouched, and the known limitations. It is
the audit trail for the repository organisation.

---

## 1. Original inventory

| Member | Original file(s) | Outputs present in the archive |
|---|---|---|
| M1 | `M1_Data_Preprocessing.ipynb` | `processed/clicks_clean.parquet`, `processed/buys_clean.parquet` |
| M2 | `M2_Spark_Processing_Integration-v2.ipynb` | `processed/session_analytics.parquet`, `processed/category_summary.parquet` |
| M3 | `M3_Clickstream_EDA.ipynb` | `m3_outputs/` (5 CSV files) |
| M4 | `M4_Purchase_Analysis.ipynb` | `m4_outputs/` (12 CSV, 7 PNG, 1 Markdown) |
| M5 | `member5_analysis.py` | none (script only; `results/` generated on run) |

Raw data: `Data/yoochoose-clicks.dat/yoochoose-clicks.dat`,
`Data/yoochoose-buys.dat/yoochoose-buys.dat`.

All files from both provided archives were extracted and preserved.

---

## 2. Dependency and path map

All paths inside notebooks are relative to the **repository root**:

| Producer | Consumes | Shared path |
|---|---|---|
| M1 | raw `Data/*.dat` | `processed/*_clean.parquet` |
| M2 | M1 parquet (fallback: raw `Data/*.dat`) | `processed/session_analytics.parquet`, `processed/category_summary.parquet` |
| M3 | raw clicks | `m3_outputs/*.csv` |
| M4 | M1 parquet (fallback: raw `Data/*.dat`) | `m4_outputs/*.csv`, `*.png`, `M4_conclusions.md` |
| M5 | raw clicks + buys (CLI arguments) | `results/*/` |

No member reads `m3_outputs/` or `m4_outputs/` programmatically; those are terminal
reporting artefacts. M2/M4 depend on M1 only, and both have a raw-data fallback.

---

## 3. Changes made during consolidation

These are the **only** modifications to the member material:

1. **Moved** each member's files into `M1_Data_Preprocessing/` … `M5_Analysis_Evaluation/`.
   Original file names were preserved.
2. **Inserted one code cell** at the top of each of the four notebooks (M1–M4):

   ```python
   root = Path.cwd()
   while root != root.parent and not (root / "requirements.txt").is_file():
       root = root.parent
   os.chdir(root)
   ```

   Reason: Jupyter starts a kernel in the notebook's own folder. The notebooks use
   `Data/`, `processed/`, `m3_outputs/`, `m4_outputs/` relative to the repository root,
   so without this the directory split would break every path. The cell only changes the
   working directory; it does not touch data or logic.
3. **Updated the layout tree** in M1's introductory Markdown cell so it shows the new
   member folders instead of the old flat layout.
4. **Added** `README.md`, `requirements.txt`, `.gitignore`, per-member READMEs,
   `Data/README.md`, `processed/README.md`, `m3_outputs/README.md`,
   `m4_outputs/README.md`, this document and `docs/PROJECT_REPORT.md`.

**No original code cell was modified.** A verification script compared every code cell
in the original and reorganised notebooks; all were byte-identical, with the sole
addition being the path-setup cell. M5's `member5_analysis.py` is byte-identical to the
provided file.

---

## 4. Duplication and overlap audit

The following overlaps exist. They were **not deleted**, because each copy is part of a
different member's self-contained deliverable and removing it would change that member's
notebook. They are documented instead.

| Duplication / overlap | Where | Assessment |
|---|---|---|
| `save_parquet()` helper (repartition to one file) | M1, M2 | Identical logic. Kept: notebooks are self-contained. |
| `load()` with raw-data fallback + schemas | M2, M4 | Nearly identical. Kept for the same reason; M4 additionally caches. |
| Schema definitions | M1, M2, M4, M5 | Expected duplication across independent scripts. |
| Click statistics (totals, sessions, clicks/hour, top items) | M3 (pandas) and M5 (Spark) | Overlapping metrics with independent implementations; M5 also covers conversion/correlation. This is a cross-check rather than a redundant pipeline. |
| Session conversion | M2 (Spark SQL query), M4 (buy vs no-buy), M5 (pair-level + SQL assertion) | Different granularity and purpose. |
| Top items by clicks | M3 (pandas) and M5 `top_items` (Spark) | Same metric, different engines; kept as independent verification. |
| Top purchased items | M2 (revenue ranking) and M4 (transaction ranking) | Different ranking criteria; complementary. |
| Spark session setup / winutils block | M1, M2, M4 | Small boilerplate; kept. |

There are **no conflicting datasets or contradictory results** between members. The
conversion-rate figures are consistent at ~5.5%.

### Row-count context

The dataset paper and mirrors quote 33,040,175 raw click rows and 1,177,769 raw purchase
rows. M3 reports 33,003,944 clicks and M4 reports 1,150,607 buy events after cleaning
(de-duplication and null/invalid filtering). The differences are expected and are
explained by the cleaning rules; they are not an inconsistency between members.

---

## 5. Data handling in Git

The raw `.dat` files (1.5 GB) and the intermediate Parquet files (up to 476 MB) exceed
GitHub's hard 100 MB per-file limit. They are listed in `.gitignore` and **remain in the
local working copy**; nothing was deleted or discarded. Their sizes and SHA-256 checksums
are recorded in `Data/README.md` and `processed/README.md`, together with the official
download source and regeneration commands. The small result folders (`m3_outputs/`,
`m4_outputs/`) are committed.

This is a hosting limitation, not a scope decision: the repository is fully reproducible
once the public dataset is placed in `Data/`.

---

## 6. Known limitations and open items

1. **No dashboard.** The project contains notebooks, the M5 script and exported CSVs/PNGs.
   No Streamlit/Plotly/other dashboard application exists in the provided material.
2. **No presentation file.** No slides/demo video were provided.
3. **No predictive ML model.** The work is descriptive/analytical (EDA, aggregation,
   conversion statistics, correlation, weak-item detection). Model-training metrics
   (accuracy, AUC, etc.) are therefore not available. M5's "evaluation" is metric
   evaluation and a Spark SQL consistency assertion, not model evaluation.
4. **M5 outputs are not pre-computed.** `results/` is absent until the script is executed
   once with the raw data.
5. **Windows/Hadoop dependency.** M1, M2 and M4 look for `winutils.exe` at
   `C:\hadoop\hadoop-3.5.0\bin\winutils.exe`, a path specific to the original authors'
   machines. Without it, Parquet/CSV writes may fail on Windows. M5 does not configure
   this block at all. On Linux/macOS this is not an issue. Workaround: install
   `winutils.exe`/`hadoop.dll` and set `HADOOP_HOME`, or run the pipeline on Linux/WSL.
6. **Absolute paths inside old notebook outputs** (e.g. `C:\Users\Asus\...`) are historical
   log text embedded in the saved outputs. They do not affect execution.
7. **Spark / dependency versions.** The notebooks were originally run with PySpark 4.3.0
   and Python 3.12. `requirements.txt` uses compatible lower bounds rather than exact
   pins; use Java 17 or 21. PySpark emits a warning when pandas ≥ 3 is installed.
8. **`m3_outputs/clicks_by_hour.csv` column name.** The hour index column is called
   `timestamp` (inherited from the pandas Series index name). Values are hours 0–23.
9. **Dataset licence.** CC BY-NC-ND 4.0 (non-commercial, no derivatives). No code licence
   was provided by the authors; none was invented.
10. **No secrets or credentials** were found in the member files.

---

## 7. Verification performed during consolidation

* Both ZIP archives listed and extracted; file counts/sizes matched the archive entries.
* All four notebooks parse as valid JSON after the path-cell insertion.
* Every original code cell is byte-identical to the original (scripted comparison).
* Notebook cell counts: M1 14 (13 + path cell), M2 13, M3 16, M4 18.
* Raw and processed file SHA-256 checksums recorded; copies match the extracted originals.
* `python -m py_compile` on `member5_analysis.py` — passed.
* `Data/`, `processed/`, `m3_outputs/`, `m4_outputs/` present with the expected files;
  every CSV/PNG in the result folders matches the archived original by SHA-256.
* Output CSV values cross-checked against the dataset's known totals (33,003,944 clicks,
  9,249,729 sessions, 1,150,607 cleaned buy events).
* Path-setup cell executed from a member folder in a clean Python process: it correctly
  switched to the repository root.
* **Spark runtime test** (PySpark 4.3.0, OpenJDK 21, Python 3.11, Windows) on a 300,000-row
  click / 60,000-row buy subset: schema read, de-duplication/null filtering, distinct-pair
  join, Spark SQL aggregation, Parquet write + read-back — all passed.
* **M5 script executed end-to-end** on the same subset with `--min-views 5`: click
  statistics, conversion, Pearson/Spearman correlation, Wilson-bound weak-item detection,
  revenue KPIs, weekly conversion, Spark SQL cross-check assertion and CSV export all
  completed successfully.
* **M3 parsing path** (pandas 3.0.3, `format="ISO8601"` + `tz_localize`) tested on the
  first 100,000 rows — passed.
* The **full 33-million-row pipeline was not re-executed** during consolidation (it needs
  the complete local Spark run and tens of minutes). The committed result files are the
  originals' outputs and are checksum-verified. Therefore the exact full-run timing and
  memory figures are not claimed as measured here.
