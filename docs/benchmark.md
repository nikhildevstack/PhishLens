# Benchmark preparation

The benchmark used for the ensemble can be rebuilt from the
original snapshots. The  command verifies the input and output
SHA-256 hashes. It does not download datasets or visit their URLs.

## Inputs

Place the exact source files in `data/raw/benchmark/`.

| File | Source |
|---|---|
| `train-phresh.csv` | PhreshPhish training extract |
| `test-phresh.csv` | PhreshPhish test extract |
| `stealthphisher.zip` | StealthPhisher Phishing Attack Dataset archive |
| `phishing-url.zip` | Kaitholikkal and Arthi archive, including both CSVs |
| `3jdd.csv` | Wangchuk dataset |
| `phiusiil_cleaned.csv` | Cleaned PhiUSIIL snapshot |
| `verified_online.csv` | Original December phishing feed snapshot |

The archive names above are local filenames. Renaming the original archive
does not change its contents. The source hashes are in
`src/phishlens/data/reference.py`.

Source records are attributed to their respective publishers. See the
[dataset analysis](dataset.md) for the PhiUSIIL baseline .
Additional sources:

- PhreshPhish: https://huggingface.co/datasets/phreshphish/phreshphish
- Jha et al., StealthPhisher: https://doi.org/10.17632/m2479kmybx.2
- Kaitholikkal and Arthi: https://doi.org/10.17632/vfszbj9b36.1
- Wangchuk: https://doi.org/10.17632/3jddhy2f6s.1

## Rebuild

From the repository root, with the development environment active:

```bash
python scripts/prepare_benchmark.py data/processed/benchmark-rebuilt \
    --sources data/raw/benchmark
```

The command refuses an existing output directory. It creates a temporary
pool and checks the generated files before publishing the output. The
existing benchmark and model are not modified.

To verify an existing benchmark without rebuilding it:

```bash
python scripts/prepare_benchmark.py data/processed/benchmark
```

The reference build used Python 3.12, pandas 2.2.3, scikit-learn 1.8.0
and tldextract 5.4.0. Library version differences may affect ordering.
A hash mismatch means the build is not an exact reproduction.

## Partition construction

The source files are checked for unsupported and potentially sensitive
URL strings. Comparison keys are used to remove conflicting labels and
repeated URLs. The original URL text is preserved for training.

PhreshPhish test domains are reserved before development sampling.
The original 200,000-row sample is balanced by class and grouped by
registrable domain, including private suffixes. Category quotas target
a mixture of hosts, paths, query strings and HTTP URLs. Unfilled
quotas are filled from the remaining eligible records of the same class.

The expanded training set adds eligible PhreshPhish training records
without admitting held-out domains or repeated comparison keys.
The additional feed is screened and divided by verification month.
Each feed partition contains at most one URL per domain.

| File | Records |
|---|---:|
| train.csv | 140,177 |
| train_sources.csv | 140,177 |
| enriched.csv | 277,757 |
| extra.csv | 3,492 |
| validation.csv | 30,042 |
| tune.csv | 838 |
| test.csv | 29,781 |
| external.csv | 139,650 |
| fresh.csv | 1,450 |

The original training records are also included in the expanded data.
The two are not independent partitions. The domain-overlap check
compares the expanded data against all evaluation and feed partitions.

