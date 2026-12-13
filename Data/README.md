# Raw dataset (not committed)

This folder holds the original YOOCHOOSE files used by the project. They are excluded
from Git because they total about 1.5 GB; download them from the public source below.

Either layout is accepted by `src/pipeline.py`:

```
Data/yoochoose-clicks.dat/yoochoose-clicks.dat
Data/yoochoose-buys.dat/yoochoose-buys.dat
```

or the flat layout:

```
Data/yoochoose-clicks.dat
Data/yoochoose-buys.dat
```

## Source and attribution

* Dataset created by **YOOCHOOSE GmbH** for the **ACM RecSys Challenge 2015**.
* Challenge page: <https://recsys.acm.org/recsys15/challenge/>
* Public mirror: <https://doi.org/10.5281/zenodo.7412233>
  (also on <https://www.kaggle.com/datasets/chadgostopp/recsys-challenge-2015>)
* Reference: Ben-Shimon et al., *RecSys Challenge 2015 and the YOOCHOOSE Dataset*,
  RecSys 2015, <https://doi.org/10.1145/2792838.2798723>.
* Licence: **CC BY-NC-ND 4.0** — non-commercial academic use only. Session and item
  identifiers and prices were modified by the provider.

## Files and checksums (SHA-256)

| File | Size (bytes) | SHA-256 |
|---|---:|---|
| `yoochoose-clicks.dat` | 1,486,798,186 | `0DEAF041A4F60955928FE8430E525A1DBF38E9013C7482420973E4AA492FA762` |
| `yoochoose-buys.dat` | 55,583,744 | `0C5C0F5084DA2FF703C15D7D72298136E4243806ADC3E29ECCFA920CE3E24E23` |

Verify a download with `Get-FileHash <file> -Algorithm SHA256` (Windows) or
`sha256sum <file>` (Linux/macOS).

## Schema

**yoochoose-clicks.dat** — no header, comma-separated:

| Column | Type | Notes |
|---|---|---|
| `session_id` | long | click session |
| `timestamp` | ISO-8601 string | `YYYY-MM-DDThh:mm:ss.SSSZ`, UTC |
| `item_id` | long | clicked item |
| `category` | string | `S` = special offer, `0` = missing, `1`–`12` = category, 8–10 digits = brand |

**yoochoose-buys.dat** — no header, comma-separated:

| Column | Type | Notes |
|---|---|---|
| `session_id` | long | purchase session |
| `timestamp` | ISO-8601 string | UTC |
| `item_id` | long | purchased item |
| `price` | double | 0 = not recorded (not free) |
| `quantity` | long | 0 = not recorded |

`price`/`quantity` are 0 in 53% of purchase rows. Those rows are kept, but revenue is
therefore not reported.

## Restore the files

1. Download `yoochoose-clicks.dat` and `yoochoose-buys.dat` from the mirror above.
2. Place them in `Data/` using either layout shown at the top of this file.
3. Run the pipeline from the repository root:

```bash
python -m src.pipeline --results-dir results
```

The notebook (`Project_Analysis.ipynb`) downloads the same files automatically in Colab.
