# PhishLens architecture

## 1. Overview

PhishLens is a local command-line application. The path accepts a URL as text, screens it, extracts URL-only features, obtains model margins, applies a fixed threshold and prints one cautionary outcome.

No website content is retrieved. The model does not use page HTML, DNS, TLS certificates, redirects or online data.

## 2. Flow

```mermaid
flowchart TD
    A[Hidden terminal URL prompt] --> B[Input screening]
    B -->|Invalid| C[No assessment: input error]
    B -->|Valid| D[URL-only feature extraction]
    D --> E[Ensemble component scores]
    E --> F[Combined model margin]
    G[threshold.json] --> H[Fixed decision policy]
    F --> H
    I[ensemble.joblib] --> E
    H --> J[Three-way result]
    J --> K[CLI output]
```

The model and threshold files are separate. The threshold JSON stores the model's SHA-256 hash, a mismatch must stop assessment.

## 3. Model components

The serialized `PhishingEnsemble` contains four logical components:

1. **Original classifier pair** — a character n-gram text model and a gradient-boosted tree model trained on the original training partition.
2. **Expanded classifier pair** — the same pair architecture trained on the expanded training data.
3. **Specialist classifier pair** — the same pair architecture trained on a PhreshPhish-focused subset plus selected additions.
4. **Neural classifier** — an MLP that consumes hashed character n-grams and scaled URL statistics.

Each classifier pair contains:
- a `HashingVectorizer` using character n-grams of length 2–5;
- a `TfidfTransformer`;
- a `LinearSVC`;
- an XGBoost classifier using URL-derived structural statistics.

The structural feature matrix contains 119 URL-derived features. The neural component uses character n-grams of length 2–4 and scaled structural features. The MLP uses hidden layers `(64, 24)` and a maximum of 12 iterations.

## 4. Score combination and decision

The ensemble returns three component margins. The recorded combination is:

```text
combined = 0.8 * previous
         + 0.1 * specialist
         + 0.1 * neural
         + 0.08
```

The fixed threshold is selected from validation scores only and stored in `models/threshold.json`. The threshold file is tied to the model using SHA-256.

The decision policy returns:
- `0` when the score is on the phishing side and outside the abstention band;
- `1` when the score is on the legitimate side and outside the abstention band;
- `-1` when the score is inside the abstention band or exactly zero.


## 5. Input screening

The screening function rejects unsupported schemes and a number of malformed or sensitive-looking URL forms. It checks ASCII input, the configured maximum length, control/space characters, backslashes, user information, fragments, host syntax and a sensitive-text pattern. It also derives a comparison key and registrable-domain grouping for benchmark construction.



