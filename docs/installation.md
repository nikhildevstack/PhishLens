# Installation and local verification

## 1. Supported environment

Ubuntu 24.04 LTS is the declared first target platform.
The project has broad dependency ranges in its packaging metadata. 

## 2. Create the environment

From the repository root:

```bash
python -m venv .venv
source .venv/bin/activate
python -m pip install --upgrade pip
python -m pip install -e ".[dev]"
```

The development environment used Python 3.14.10 on Arch Linux.

## 3. Install the model artefacts

The source repository does not contain the model or threshold files. Use the [training procedure](training.md) to create the following pair, or supply a trusted pair you already have.

```text
models/ensemble.joblib
models/threshold.json
```

The threshold file contains a SHA-256 hash of the model. Keep the files paired. Replacing the model without regenerating the threshold must result in a no-assessment error.

Do not load model files from untrusted sources. Joblib/pickle loading can execute code.

## 4. Run the CLI

```bash
python -m phishlens
```

Optional explicit paths:

```bash
python -m phishlens \
    --model models/ensemble.joblib \
    --threshold models/threshold.json
```

The prompt hides the URL text. Enter one URL at a time. Press Enter on an empty prompt to exit.

The CLI reports one of:
- `Potential phishing`
- `No phishing indicators detected`
- `Unable to determine risk reliably`

The CLI prints one result per assessment. A negative prediction cannot establish that a site is safe.

## 5. Run automated checks

```bash
ruff check src tests scripts
ruff format --check src tests scripts
python -m pytest -q
```

The suite contains 254 tests. The integration tests train a small fixture or substitute a test model, so they can run without the December weights.

## 6. Verify the benchmark


```bash
python scripts/prepare_benchmark.py data/processed/benchmark
```

Expected successful output:

```text
All nine partition hashes match.
```

This command verifies the files; it does not download source data.

## 7. Training and evaluation commands

Training:

```bash
python scripts/train_model.py data/processed/benchmark
```

Threshold selection using validation data:

```bash
python scripts/select_threshold.py data/processed/benchmark
```

Fixed-threshold evaluation:

```bash
python scripts/evaluate_model.py data/processed/benchmark \
    --threshold models/threshold.json
```

Use the explicit threshold argument. The historical batch-based evaluation policy is not equivalent to the single-URL CLI policy.

## 8. Troubleshooting

| Symptom | Meaning / action |
|---|---|
| Model or threshold cannot be loaded | Confirm both files exist and are readable. |
| Threshold does not match model | The threshold belongs to a different model. Restore the matching pair or regenerate the threshold using validation data. |
| Invalid or unsupported URL | The input failed screening. No prediction was made. |
| Hidden input unavailable | Use a terminal that supports hidden input. The CLI fails closed if hidden input cannot be provided. |
| Prediction cannot be completed | The application reports no assessment; do not interpret the error as a classification. |
| scikit-learn version warning | The model may have been trained with a different version. Use the exact pinned training environment or retrain and re-evaluate. |

