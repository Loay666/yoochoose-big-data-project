# Google Colab Guide — Run the Whole Project in the Browser

This guide is for students who only have a Google account — **no local Python,
Java or Spark installation is needed**.

## What you need

* A Google account (for Colab).
* A reasonably stable internet connection — the dataset is **~1.5 GB**.
* Patience: the full pipeline processes 33 million clicks; expect roughly
  10–25 minutes per analytical notebook on a free Colab runtime.

## The 30-second version

1. Open any notebook using its **Open in Colab** link (table in `README.md`).
2. Press **Runtime → Run all** (or `Ctrl/Cmd + F9`).
3. Wait for the green check marks. Done.

The notebooks install everything, clone the repository, download the dataset
from Zenodo, run the analysis and save the results automatically.

## Step by step

### 1. Open a notebook in Colab

Use the links in the root `README.md` (section *Member notebooks in Google
Colab*), or go to the GitHub repo, open any `.ipynb` file and click
**Open in Colab** (top of the file view).

Colab may automatically clone the repository for you. If it does not, the
notebook's second cell clones it — you do not need to do anything.

### 2. Run all cells

**Runtime → Run all**. Watch the first cells:

* Cell 1 installs Java + PySpark (Members 1–5) or Streamlit (Member 6).
* Cell 2 locates the repository (clones it if needed).
* Cell 3 downloads the dataset **only if it is not already present** and checks
  its checksums. On a fresh runtime this is the long step.

### 3. Which notebook should I run?

| Goal | Notebook |
|---|---|
| Understand & clean the data | Member 1 |
| See the Spark join / Spark SQL | Member 2 |
| Clickstream charts & stats | Member 3 |
| Purchase & basket analysis | Member 4 |
| Conversion, correlation, ML model, KPIs | Member 5 |
| **Interactive dashboard** | Member 6 |
| Everything at once | `Project_Analysis.ipynb` (master) |

Each notebook is independent: you can run only the one you need. Member 6 is
the fastest — it skips the dataset entirely.

### 4. Member 6 — the dashboard

Member 6 starts Streamlit and prints a **dashboard URL** plus an embedded
preview. Click the link to open the interactive dashboard inside Colab.

Limitations:

* The link dies when the Colab runtime disconnects (idle timeout ~90 min, or
  closing the tab). Re-run the last cell to get a new link.
* For a permanent dashboard, run it locally:
  `streamlit run Members/Member_06_Interactive_Dashboard/dashboard/app.py`.

### 5. Quick test mode

To try a notebook without downloading 1.5 GB, set an environment variable
**before** running the cells. In Colab, add this to the first code cell
(uncomment):

```python
os.environ["SAMPLE_ROWS"] = "200000"   # ~200k rows per file, minutes not tens of minutes
```

`SAMPLE_ROWS` is read by the notebook's data-loading cell — results will be a
demo on a subset, clearly labelled as sample mode.

### 6. If something fails

| Symptom | Fix |
|---|---|
| `Dataset not found` | Re-run **Runtime → Run all**; partial downloads are retried automatically (3 attempts, checksum-verified). |
| Download keeps failing | Use **Runtime → Run all** again, or download the two `.dat` files manually from the Zenodo links in `Data/README.md` and use the upload fallback the notebook offers. |
| Runtime disconnected mid-run | **Runtime → Run all** again — downloaded data is kept for the session; completed cells are fast to re-run. |
| `OutOfMemoryError` / Spark crash | **Runtime → Restart session**, then **Run all**. Reduce load with `SAMPLE_ROWS`. |
| Port 8501 error in Member 6 | Re-run the notebook; a previous Streamlit process may still hold the port — restart the runtime first. |

### 7. Do I need a GPU?

**No.** Spark runs on CPU. Colab's free CPU runtime is sufficient; a GPU would
not speed up this workload.

### 8. Results and reproducibility

* Analytical notebooks write canonical CSVs to `results/` (Members 3–5) and
  member reports to `Members/Member_0X_*/outputs/`.
* On Colab these files live in the temporary VM — download them via the
  notebook's results cell (master notebook produces `yoochoose_results.zip`),
  or re-run locally to persist them.
* The committed `results/` on GitHub already contains the verified full-dataset
  outputs, so Member 6 works immediately after cloning.

## Verification status

* All six notebooks were executed end-to-end **locally** on the full dataset.
* Colab-specific cells (package install, repo clone, Zenodo download, upload
  fallback, Streamlit port proxy) were verified by code inspection and by
  exercising their non-Colab equivalents locally. Actual Colab runtime
  execution has not been performed in the development environment.
