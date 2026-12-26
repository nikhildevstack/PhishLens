# Benchmark construction and verification

## 1. Purpose

The benchmark builder reconstructs or verifies the December PhishLens benchmark from fixed source snapshots. It does not download datasets or visit their URLs. It verifies source and output SHA-256 hashes.

## 2. Required source files

Place the exact snapshots in `data/raw/benchmark/`:

| File | Source |
|---|---|
| `train-phresh.csv` | PhreshPhish training extract |
| `test-phresh.csv` | PhreshPhish test extract |
| `stealthphisher.zip` | StealthPhisher V2 archive |
| `phishing-url.zip` | Kaitholikkal and Arthi archive containing both CSVs |
| `3jdd.csv` | Wangchuk dataset |
| `phiusiil_cleaned.csv` | Cleaned PhiUSIIL snapshot |
| `verified_online.csv` | Original December verified-phishing feed snapshot |

The exact input SHA-256 values are held in `src/phishlens/data/reference.py`. Renaming an archive does not change its contents, but the required local filenames must match the builder configuration.

## 3. Rebuild

From the repository root, with the project environment active:

```bash
python scripts/prepare_benchmark.py data/processed/benchmark-rebuilt \
    --sources data/raw/benchmark
```

The command:
1. refuses to overwrite an existing output directory;
2. verifies all source hashes;
3. builds an intermediate screened pool in a temporary directory;
4. removes conflicting normalised URL keys;
5. constructs domain-grouped partitions;
6. verifies all generated partition hashes;
7. moves the completed output into the requested directory only after verification succeeds.

Use a new output directory for a rebuild. Do not replace the reference benchmark in place.

## 4. Verify an existing benchmark

```bash
python scripts/prepare_benchmark.py data/processed/benchmark
```

The recorded tool prints `All nine partition hashes match.` when the nine files in the reference hash map match.

## 5. Partition sizes

| File | Rows |
|---|---:|
| `train.csv` | 140,177 |
| `train_sources.csv` | 140,177 |
| `enriched.csv` | 277,757 |
| `extra.csv` | 3,492 |
| `validation.csv` | 30,042 |
| `tune.csv` | 838 |
| `test.csv` | 29,781 |
| `external.csv` | 139,650 |
| `fresh.csv` | 1,450 |

The original `train.csv` rows are also included in `enriched.csv`; the two files are not independent partitions.

## 6. Partition method

- Seed: `42`.
- The original development sample contains 200,000 URLs, balanced by class before the grouped split.
- PhreshPhish test domains are reserved before development sampling.
- Development sampling is grouped by registrable domain, including private suffixes.
- The training split is 70% of the 200,000-row development sample; the remaining 30% is split equally into validation and internal test.
- The expanded training set adds eligible PhreshPhish training records while excluding held-out domains and duplicate comparison keys.
- The verified-phishing feed is screened and divided by verification period into `extra`, `tune` and `fresh`.
- Each feed partition contains at most one URL per domain.
- The seven checked partitions (`enriched`, `validation`, `test`, `external`, `extra`, `tune`, `fresh`) are required to have disjoint registrable-domain groups.

## 7. Reproducibility environment note

See the [training environment](training.md#6-dependency-and-model-compatibility). Compare all nine partition hashes before comparing model results.

