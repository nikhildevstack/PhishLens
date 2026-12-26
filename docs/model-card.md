# Model card — PhishLens December 2026 ensemble

## Model identity

| Field | Value |
|---|---|
| Name | PhishLens |
| Model type | Ensemble of URL-only text and structural classifiers |
| Model artefact | `models/ensemble.joblib` |
| Decision policy | Fixed validation-selected threshold in `models/threshold.json` |
| Model version | December 2026 research model; release version not yet tagged |


## Intended use

The model is intended to provide an initial, local indication of whether a URL's text resembles phishing URLs in the training data. It is suitable for research demonstrations, experimentation and portfolio evaluation.

It is not intended to:
- verify that a website is safe;
- replace browser, email or endpoint protection;
- automatically block URLs;

- identify malicious page content, redirects, DNS behaviour or hosting infrastructure;
- classify email, SMS, QR codes, screenshots or website HTML.

## Inputs and outputs

**Input:** one HTTP or HTTPS URL string.

**Features:** character n-grams and URL-derived structural features. The structural feature matrix contains 119 features.

**Outputs:**

- `Potential phishing`
- `No phishing indicators detected`
- `Unable to determine risk reliably`



## Architecture

The serialized ensemble contains three classifier pairs and one neural classifier. Each pair combines a character n-gram TF-IDF LinearSVC with an XGBoost model over URL statistics. The neural classifier uses hashed character n-grams and scaled URL statistics. The component margins are combined using weights selected during development.

See [Architecture](architecture.md) and [Training](training.md).

## Training data

The benchmark uses URL-only extracts from:
- PhiUSIIL;
- PhreshPhish;
- StealthPhisher;
- the Kaitholikkal and Arthi dataset;
- Wangchuk;
- a dated verified-phishing feed snapshot.

The benchmark is artificially sampled and balanced in its core development data. The external set is source-held-out PhreshPhish data. The fresh December sample contains phishing examples only.


## Performance summary

| Partition | Coverage | Answered accuracy | Overall phishing recall | False-positive rate across all legitimate URLs |
|---|---:|---:|---:|---:|
| Validation | 99.45% | 97.25% | 96.50% | 2.49% |
| Internal test | 99.43% | 97.18% | 96.50% | 2.67% |
| External test | 98.94% | 95.52% | 93.60% | 3.58% |
| Fresh phishing-only sample | 98.69% | 95.53% | 94.28% | Not measurable |

The fresh sample has no legitimate URLs and cannot estimate a false-positive rate. The internal and external partitions have been examined during development and should not be represented as untouched holdouts.

Full counts and definitions are in [Evaluation](evaluation.md).



## Ethical and privacy considerations

Submitted URLs may contain credentials, tokens, personal identifiers or session material. The application screens some sensitive-looking inputs and uses a hidden prompt, but screening cannot guarantee that all private information is absent. Users should not submit URLs containing personal or secret information.

Raw datasets and source-row metadata must remain private and outside Git. Do not visit URLs from the datasets.


## Model maintenance

A future model release should record:
- model SHA-256;
- exact Python and dependency versions;
- feature schema and feature order;
- source and partition hashes;
- training seed and hyperparameters;
- threshold value and model hash;
- evaluation metrics, coverage and abstentions;
- known limitations and data provenance.
