# M1 — Data Preprocessing (PySpark)

**File:** `M1_Data_Preprocessing.ipynb`
**Owner:** Member 1

## Role

First stage of the pipeline. Reads the two raw `.dat` files with explicit schemas,
profiles data quality, cleans both datasets and stores them as Parquet for the other
members.

## Inputs

```
Data/yoochoose-clicks.dat/yoochoose-clicks.dat
Data/yoochoose-buys.dat/yoochoose-buys.dat
```

## Processing

1. Explicit `StructType` schemas (all columns read as strings/longs/doubles, no inference).
2. Data-quality audit: row counts, duplicate rows, null counts, `describe()`, negative
   and zero prices/quantities.
3. Cleaning:
   * remove exact duplicate rows,
   * parse `timestamp` from ISO-8601 text to `TimestampType`,
   * drop rows with null `session_id` / `timestamp` / `item_id`,
   * keep only positive `session_id` and `item_id`,
   * for buys: keep non-negative `price` and `quantity`.
4. Zero `price` / `quantity` rows are **kept** — 0 means “not recorded”, not “free”.

## Outputs

```
processed/clicks_clean.parquet
processed/buys_clean.parquet
```

Each is written by `repartition(1)` to a temporary folder and then moved to a single
named `.parquet` file so downstream readers can use a simple file path.

## Run

Open the notebook from Jupyter (or execute it with `nbconvert`) — the path-setup cell
switches to the repository root automatically. M1 must run before M2/M4 for the
documented path; both can fall back to the raw files if these outputs are absent.

## Notes

* On Windows, Spark needs `winutils.exe`/`hadoop.dll` for Parquet output. The notebook
  auto-configures `HADOOP_HOME` if `C:\hadoop\hadoop-3.5.0\bin\winutils.exe` exists;
  otherwise set it manually or run on Linux/macOS.
* Driver memory is set to 4 GB and `master` is `local[*]`.
