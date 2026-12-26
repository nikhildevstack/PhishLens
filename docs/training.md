# Model training

## 1. Training inputs

The training workflow consumes the prepared benchmark directory. `training_partitions()` loads:
- `train.csv` as the original training set;
- `enriched.csv` as the expanded training set;
- `extra.csv` as additional phishing-only feed data;
- `train_sources.csv` as row-aligned provenance metadata.

The specialist subset is assembled from the PhreshPhish rows in the original training set, the additions in the expanded training set, and the additional feed. The neural model is trained on the expanded training data plus the additional feed.

`validation.csv` is used to select the fixed decision threshold. `test.csv`, `external.csv`, `tune.csv` and `fresh.csv` are evaluation/diagnostic partitions; do not silently merge them into training.

## 2. Train the ensemble

From the repository root:

```bash
python scripts/train_model.py data/processed/benchmark
```

The default output is `models/ensemble.joblib`. The script refuses to overwrite an existing output file. Preserve the existing model before training a new version.

## 3. Ensemble architecture

The `PhishingEnsemble` contains:
- an original classifier pair;
- an expanded classifier pair;
- a specialist classifier pair;
- a neural classifier.

Each classifier pair combines:
- a character-level `HashingVectorizer` with 2–5 character n-grams;
- TF-IDF transformation;
- a `LinearSVC`;
- an XGBoost classifier operating on 119 URL-derived structural features.

The neural classifier uses character n-grams of length 2–4, scaled structural features, and an MLP with hidden layers `(64, 24)`. The recorded training configuration uses random seed `42`, a batch size of `1024`, and a maximum of 12 MLP iterations.

The three component margins are combined using the recorded weights:

```text
combined = 0.8 * previous
         + 0.1 * specialist
         + 0.1 * neural
         + 0.08
```

The output is a model margin. It is not a calibrated probability.

## 4. Select the fixed decision threshold

The fixed threshold is selected from `validation.csv` only:

```bash
python scripts/select_threshold.py data/processed/benchmark
```

The default output is `models/threshold.json`. The script refuses to overwrite an existing threshold file. The JSON stores:
- the selected numeric threshold;
- the SHA-256 hash of `models/ensemble.joblib`.

The application checks that the threshold file belongs to the model being loaded. If the model changes, regenerate the threshold using the new model and validation data.

Do not select or adjust the threshold using the internal test, external test or fresh sample.

## 5. Evaluate with the fixed threshold

Always pass the threshold file explicitly:

```bash
python scripts/evaluate_model.py data/processed/benchmark \
    --threshold models/threshold.json
```

Without `--threshold`, the historical evaluation script can use a batch-based uncertainty policy. That policy depends on the other URLs in the batch and is not the policy used by the single-URL CLI. 

## 6. Dependency and model compatibility

The December training run used Python 3.14.10 on Arch Linux with NumPy 2.5.5,
pandas 3.1.2, scikit-learn 1.10.0, SciPy 1.18.1, joblib 1.6.0,
xgboost-cpu 3.4.1 and tldextract 5.4.0. The shell set
`OMP_NUM_THREADS=3` and `OPENBLAS_NUM_THREADS=1`.

The neural network reached its 12-iteration limit before convergence. The
[evaluation report](evaluation.md) covers that fitted model. Changing the
iteration limit or library versions can change the results. Use the original
versions when loading a saved model. The ranges in `pyproject.toml` allow
other versions.

## 7. Reproducibility record

The release training record should include:
- source dataset names, versions and SHA-256 hashes;
- generated benchmark hashes;
- source label mappings;
- screening and feature-schema versions;
- split method and random seed;
- model hyperparameters;
- Python and dependency versions;
- model SHA-256;
- threshold value and model hash;
- evaluation report reference.


