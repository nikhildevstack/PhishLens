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

## Data preprocessing

The preprocessing script retains the URL and label columns and
validates the dataset before removing duplicate records.

Where a URL occurs more than once, the first occurrence is retained.
URLs exceeding 2,048 characters are excluded to match the application's
input length limit.

The original dataset remains unchanged.

| Metric | Before | After |
|---|---:|---:|
| Total records | 235,795 | 235,362 |
| Phishing records | 100,945 | 100,512 |
| Legitimate records | 134,850 | 134,850 |
| Duplicate URLs | 425 | 0 |
| Missing values | 0 | 0 |
| Maximum URL length | 6,097 | 1,769 |

A total of 433 records were removed, consisting of 425 duplicate
records and eight URLs exceeding the length limit. All removed
records belonged to the phishing class.

The processed dataset is stored locally at
`data/processed/phiusiil_cleaned.csv` and is excluded from version
control.

To reproduce the preprocessing step, run the following command
from the repository root.

```bash
python scripts/preprocess_dataset.py
```

## Dataset splitting

The cleaned dataset was divided into training, validation and
test partitions using scikit-learn's GroupShuffleSplit.

URLs sharing a registered domain were assigned to the same
partition. This reduces the risk of evaluating the model on
domains already encountered during training.

Domain extraction uses the bundled Public Suffix List provided
by tldextract, with private suffixes enabled. IP addresses are
grouped by their canonical address. Where a registered domain
cannot be determined, the hostname is used instead.

The split uses a fixed random seed of 42.

| Partition | Records | Percentage | Domain groups |
|---|---:|---:|---:|
| Training | 166,975 | 70.94% | 138,394 |
| Validation | 33,705 | 14.32% | 29,656 |
| Testing | 34,682 | 14.74% | 29,656 |

### Class distribution

| Partition | Phishing | Legitimate |
|---|---:|---:|
| Training | 72,677 | 94,298 |
| Validation | 13,449 | 20,256 |
| Testing | 14,386 | 20,296 |

The partition sizes differ slightly from the intended
70/15/15 distribution because entire domain groups are
assigned together.

### Partition integrity

All 235,362 records were preserved. No URL or domain group
appeared in more than one partition.

The training partition is used to fit models. The validation
partition is used for model selection and parameter tuning.
The test partition is reserved for final evaluation.

### Reproducing the split

Run the following command from the repository root.

```bash
python scripts/split_dataset.py
```

The generated CSV files are stored in `data/processed/splits/`
and are excluded from version control.

## Reproducing the analysis

Run the following command from the repository root with the
virtual environment activated.

```bash
python scripts/stats_dataset.py
```

The inspection script reads the original CSV file and reports
aggregate statistics without modifying the dataset.
