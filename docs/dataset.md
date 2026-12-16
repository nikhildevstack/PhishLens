# Dataset

## Source

PhishLens uses the PhiUSIIL Phishing URL Dataset, available
from the [UCI Machine Learning Repository](https://archive.ics.uci.edu/dataset/967/phiusiil+phishing+url+dataset).

The original dataset is stored locally under `data/raw/phiusiil/`
and is excluded from version control.

The SHA-256 checksum of the downloaded ZIP archive is recorded below.

```text
0a639fd03aea6308c5b1c10c92aa23c2ce1505447a9137271865cd0badc9a59a
```

## Dataset overview

The original dataset contains 235,795 records and 56 columns.

PhishLens uses two columns from the dataset.

| Column | Description |
|---|---|
| URL | The original URL |
| label | The classification assigned to the URL |

The remaining columns are excluded from model training. Some
require access to webpage content, which is unavailable during
offline classification. URL features are calculated independently.

## Class distribution

| Label | Classification | Records | Percentage |
|---|---|---:|---:|
| 0 | Phishing | 100,945 | 42.81% |
| 1 | Legitimate | 134,850 | 57.19% |

## Data quality

| Check | Result |
|---|---:|
| Missing values | 0 |
| Duplicate rows | 0 |
| Unique URLs | 235,370 |
| Distinct URLs appearing more than once | 425 |
| URLs with conflicting labels | 0 |
| URLs with surrounding whitespace | 0 |
| Empty URLs | 0 |
| URL length mismatches | 187,151 |

Each repeated URL appears twice. All occurrences of the same
URL have consistent labels.



## URL length

| Statistic | Characters |
|---|---:|
| Minimum | 14 |
| Maximum | 6,097 |
| Mean | 35.37 |
| Median | 28 |

Eight records exceed the  input limit of 2,048 characters.

## URL schemes

| Scheme | Records |
|---|---:|
| HTTP | 51,749 |
| HTTPS | 184,046 |
| Other | 0 |

## Preprocessing Plan

- Retain the URL and label columns.
- Remove duplicate URLs.
- Exclude URLs exceeding 2,048 characters.
- Preserve the original dataset.
- Calculate features directly from each URL.

The initial model will be trained without class resampling.

## Reproducing the analysis

Run the following command from the repository root with the
virtual environment activated.

```bash
python scripts/stats_dataset.py
```

The inspection script reads the original CSV file and reports
aggregate statistics without modifying the dataset.
