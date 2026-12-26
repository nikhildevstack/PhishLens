# PhishLens

PhishLens checks a URL for signs of phishing without opening it. The command-line
application analyses the address locally, using patterns in the text and the
structure of the hostname, path and query. It makes no DNS lookups or web
requests during classification.

## Try it locally

The repository includes the source code and tests. The trained model and
benchmark data are separate. You can run the test suite without either.

From the repository root on Linux, create a virtual environment. The December
training run used Python 3.14.10 on Arch Linux.

```bash
python -m venv .venv
source .venv/bin/activate
python -m pip install -c requirements-model.txt -e ".[dev]"
python -m pytest -q
```

To check an address, place a trusted, matching pair of files at
`models/ensemble.joblib` and `models/threshold.json`. If you have the source
datasets, you can [train the model locally](#train-and-evaluate).
Only load model files you trust. Loading a joblib file can execute code.

```bash
python -m phishlens
```

Paste a complete HTTP or HTTPS URL, such as `https://example.org`, at the
hidden prompt. Press Enter to submit it, or Enter on an empty line to quit.

| Terminal output | Meaning |
| --- | --- |
| Potential phishing | The model flagged patterns associated with phishing. |
| No phishing indicators detected | The model did not flag the address. The site may still be harmful. |
| Unable to determine risk reliably | The score was too close to the decision boundary to classify the URL. |

An unsupported URL receives an input error before prediction. The filter
excludes addresses longer than 2,048 characters, non-ASCII text, non-empty
fragments and some sensitive query parameters. See [input screening](docs/architecture.md).

## How the classifier works



The December benchmark draws from several sources and separates training
and evaluation URLs by registrable domain. Three pairs of classifiers combine
character sequences with 119 structural features. Each pair uses a linear
support vector machine and XGBoost. A neural network supplies an additional
score. A fixed threshold selected on the validation set lets the ensemble
defer uncertain cases when checking one URL at a time.

## Results

The 20 December 2026 evaluation used the same fixed threshold as the CLI.
Coverage measures how often the model gave a definite answer. Accuracy
measures how often those answers were correct.

| Test set | URLs | Coverage | Accuracy on answered URLs | False alarms | Missed phishing URLs | Deferred |
| --- | ---: | ---: | ---: | ---: | ---: | ---: |
| Internal | 29,781 | 99.43% | 97.18% | 395 | 439 | 170 |
| External | 139,650 | 98.94% | 95.52% | 2,622 | 3,565 | 1,480 |

Of the 66,347 phishing URLs in the external test, PhishLens flagged 62,100
(93.60%), missed 3,565 and deferred 682. These sets were examined during
development. Their class balance and collection methods limit how well the
results describe everyday browsing. See the [evaluation report](docs/evaluation.md)
and [model card](docs/model-card.md).

## Train and evaluate

The [benchmark guide](docs/benchmark.md) lists the seven input files.
Place the exact snapshots in `data/raw/benchmark/`. The builder checks their
SHA-256 hashes. A current feed download may differ from the December snapshot
and fail verification. Keep raw URLs and generated files outside Git.

For a fresh build, use a new output directory and ensure the model and
threshold files do not already exist.

```bash
export OMP_NUM_THREADS=3
export OPENBLAS_NUM_THREADS=1
python scripts/prepare_benchmark.py data/processed/benchmark --sources data/raw/benchmark
python scripts/train_model.py data/processed/benchmark
python scripts/select_threshold.py data/processed/benchmark
python scripts/evaluate_model.py data/processed/benchmark --threshold models/threshold.json
```

If the benchmark already exists, skip the build step and verify its nine files
with `python scripts/prepare_benchmark.py data/processed/benchmark`.
Keep the explicit `--threshold` option when evaluating the CLI. Omitting it
selects a different decision rule that depends on the batch.

## Documentation

- [Installation and troubleshooting](docs/installation.md)
- [Training procedure](docs/training.md) and [model manifest](docs/model-manifest.json)
- [Dataset sources and attribution](docs/sources.md)
- [Software requirements specification](docs/PhishLens_SRS_v0.2.pdf)

