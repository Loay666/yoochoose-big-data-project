# Raw dataset (not committed)

This folder holds the original YOOCHOOSE files used by the pipeline.

```
Data/
├── yoochoose-clicks.dat/yoochoose-clicks.dat
└── yoochoose-buys.dat/yoochoose-buys.dat
```

The nested `*.dat/` directories are intentional: they reproduce the layout used by the
original project (and by the provided archive). The notebooks read exactly these paths.

## Source and attribution

* Dataset created by **YOOCHOOSE GmbH** for the **ACM RecSys Challenge 2015**.
* Challenge page: <https://recsys.acm.org/recsys15/challenge/>
* Public mirror used for reproduction:
  <https://www.kaggle.com/datasets/chadgostopp/recsys-challenge-2015>
  (also archived at <https://doi.org/10.5281/zenodo.7412233>)
* Reference paper: Ben-Shimon et al., *RecSys Challenge 2015 and the YOOCHOOSE Dataset*,
  RecSys 2015, <https://doi.org/10.1145/2792838.2798723>.
* Licence: **CC BY-NC-ND 4.0** — non-commercial academic use only. The dataset is used
  here for university coursework. All session/item identifiers and prices were modified
  by the provider.

## Local files and checksums (SHA-256)

| File | Size (bytes) | SHA-256 |
|---|---:|---|
| `yoochoose-clicks.dat` | 1,486,798,186 | `0DEAF041A4F60955928FE8430E525A1DBF38E9013C7482420973E4AA492FA762` |
| `yoochoose-buys.dat` | 55,583,744 | `0C5C0F5084DA2FF703C15D7D72298136E4243806ADC3E29ECCFA920CE3E24E23` |

These files are **excluded from Git** (`.gitignore`) because they total ~1.5 GB and
GitHub rejects files larger than 100 MB. Nothing was deleted: the files remain in the
local working copy. After downloading them from the source above, verify the checksums
with `Get-FileHash <file> -Algorithm SHA256` (Windows) or `sha256sum <file>`.

## Schema

**yoochoose-clicks.dat** — no header, comma-separated:

| Column | Type | Notes |
|---|---|---|
| `session_id` | long | click session |
| `timestamp` | ISO-8601 string | `YYYY-MM-DDThh:mm:ss.SSSZ`, UTC |
| `item_id` | long | clicked item |
| `category` | string | `S` = special offer, `0` = missing, `1–12` = category, 8–10 digits = brand |

**yoochoose-buys.dat** — no header, comma-separated:

| Column | Type | Notes |
|---|---|---|
| `session_id` | long | purchase session |
| `timestamp` | ISO-8601 string | UTC |
| `item_id` | long | purchased item |
| `price` | double | 0 = not recorded (not free) |
| `quantity` | long | 0 = not recorded |

`price`/`quantity` are 0 in 53% of purchase rows. The pipeline keeps those rows and only
computes revenue when both values are > 0, so revenue is a lower bound.

## How to restore the files

1. Download `yoochoose-clicks.dat` and `yoochoose-buys.dat` from the Kaggle/Zenodo mirror.
2. Create the two folders and move the files into them:

```powershell
New-Item -ItemType Directory -Force Data/yoochoose-clicks.dat, Data/yoochoose-buys.dat
Move-Item <downloads>\yoochoose-clicks.dat Data/yoochoose-clicks.dat/
Move-Item <downloads>\yoochoose-buys.dat  Data/yoochoose-buys.dat/
```

```bash
mkdir -p Data/yoochoose-clicks.dat Data/yoochoose-buys.dat
mv ~/Downloads/yoochoose-clicks.dat Data/yoochoose-clicks.dat/
mv ~/Downloads/yoochoose-buys.dat  Data/yoochoose-buys.dat/
```

3. Run M1 (see the main README) to regenerate `processed/`.
