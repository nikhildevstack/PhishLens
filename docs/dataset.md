# Dataset 
## 1. Purpose and scope

PhishLens trains on labelled URL strings and derives its own URL-only features. Some upstream datasets contain page-derived features or HTML; those fields are not model inputs. Only the original URL text and the mapped class label are used by the PhishLens training pipeline.



## 2. Sources used by the benchmark builder

The December benchmark builder records the following source snapshots:

| Local source filename | Source | Label mapping used by PhishLens |
|---|---|---|
| `train-phresh.csv` | PhreshPhish training extract | `phish` → `0`; `benign` → `1` |
| `test-phresh.csv` | PhreshPhish test extract | `phish` → `0`; `benign` → `1` |
| `stealthphisher.zip` | StealthPhisher V2 | `Phishing` → `0`; `Legitimate` → `1` |
| `phishing-url.zip` | Kaitholikkal and Arthi dataset | `phishing` → `0`; `legitimate` → `1`; phishing-only file → `0` |
| `3jdd.csv` | Wangchuk dataset | native `1` → phishing `0`; native `0` → legitimate `1` |
| `phiusiil_cleaned.csv` | Cleaned PhiUSIIL snapshot | native `0` → phishing `0`; native `1` → legitimate `1` |
| `verified_online.csv` | Dated verified-phishing feed snapshot | verified online records → phishing `0` |

The source file hashes are recorded in `src/phishlens/data/reference.py`. The exact local filenames are part of the benchmark preparation contract.

## 3. Label convention

All PhishLens partitions use:

- `0` — phishing (positive class for evaluation);
- `1` — legitimate;
- `-1` — abstention (prediction only; it is not a dataset label).



## 4. Benchmark partitions

The latest recorded benchmark layout contains:

| File | Rows | Role |
|---|---:|---|
| `train.csv` | 140,177 | Original training partition. |
| `train_sources.csv` | 140,177 | Row-aligned source metadata for `train.csv`; not a model input. |
| `enriched.csv` | 277,757 | Expanded training partition; includes the original training rows plus eligible PhreshPhish additions. |
| `extra.csv` | 3,492 | Earlier verified-phishing feed records used as additional training data. |
| `validation.csv` | 30,042 | Development partition; used to select the fixed decision threshold. |
| `tune.csv` | 838 | November 2026 phishing-only sample; diagnostic/tuning data. |
| `test.csv` | 29,781 | Internal test partition. |
| `external.csv` | 139,650 | PhreshPhish external test partition. |
| `fresh.csv` | 1,450 | December 2026 phishing-only sample. |

`train.csv` is contained in `enriched.csv`; those two files are not independent partitions. The benchmark builder checks domain separation across the seven named partitions `enriched`, `validation`, `test`, `external`, `extra`, `tune` and `fresh`.

## 5. Filtering and partition rules

The screening workflow:
- accepts only HTTP and HTTPS schemes;
- rejects non-ASCII inputs and inputs above the configured `MAX_URL_LENGTH`;
- rejects control characters, whitespace and backslashes;
- rejects user information and URL fragments;
- rejects malformed hostnames and hostnames without a recognised registrable domain;
- filters URL strings matching patterns associated with credentials, tokens, sessions, personal identifiers or other sensitive values;
- derives a comparison key to identify equivalent or conflicting URL forms;
- removes records whose normalised comparison key has conflicting labels;
- groups records by registrable domain, including private suffixes.

The original URL text is preserved for model training after screening. The comparison key and source metadata are not model features.

The core development sample is balanced by class and grouped by registrable domain. PhreshPhish test domains are reserved before development sampling. The expanded training partition adds eligible PhreshPhish training records only when their domains and comparison keys are not held out or already present. The verified-phishing feed is divided by verification period; each feed partition contains at most one URL per domain.

## 6. Historical dataset findings

The 19 December dataset audit examined a separate 250,577-row candidate core and found that legitimate examples were concentrated on bare HTTPS homepages, while phishing examples were more common on URLs with paths, queries and HTTP schemes. It also found that a 100,000-row MalCrawler addition reduced false alarms slightly but introduced substantially more missed phishing URLs. The recommendation is keeping the reference core fixed, pausing bulk additions and collecting targeted examples instead.

Those 250,577-row audit figures describe a separate candidate dataset review. They are not the final partition sizes listed in Section 4 and must not be mixed with the December benchmark counts.

The unverified crawl candidates and MalCrawler additions were excluded from the documented benchmark build. The current benchmark is still a research sample, not a representative sample of normal browsing traffic.

