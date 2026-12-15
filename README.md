# PhishLens

**An offline, URL-only phishing risk classifier.**

PhishLens is a personal machine-learning project that aims to estimate whether a submitted URL has characteristics commonly associated with phishing. The application is designed to analyse the URL as text on the local machine. It will not open the destination website or contact it.



## What it is intended to do

- Accept one HTTP or HTTPS URL as text.
- Extract features from the URL string without visiting the destination.
- Classify the URL using a locally stored machine-learning model.
- Display an cautionary result and explain its limitations.
- Provide a repeatable training and evaluation workflow.

## What it will not do

The first version is  limited. It will not:

- Visit websites or retrieve page content.
- Perform DNS lookups, HTTP requests or redirect checks.
- Query online reputation or blocklist services.
- Scan email messages, SMS messages, QR codes or screenshots.
- Store scan history or user accounts.
- Block websites or claim that a website is safe.

A URL that receives a lower-risk result may still lead to a malicious website.
## Planned approach

The initial workflow is:

1. Obtain a labelled phishing URL dataset and record its source and licence.
2. Validate the labels, remove invalid records and inspect duplicates.
3. Keep the URL text and label. Ignore precomputed features that require website content.
4. Extract URL-only features, such as URL length, hostname structure, digit counts and special-character patterns.
5. Split the data into training, validation and test partitions. Keep URLs from the same registrable domain in one partition.
6. Train a simple baseline and compare it with a small number of candidate classifiers.
7. Select the model using validation data and report final performance on the held-out test data.
8. Save the model and the information needed to reproduce it.

The same feature-extraction code and feature order must be used during training and prediction.

## Dataset

The  candidate is the **[PhiUSIIL Phishing URL Dataset](https://archive.ics.uci.edu/dataset/967/phiusil%2Bphishing%2Burl%2Bdataset)** from the UCI Machine Learning Repository (dataset 967).

The UCI record lists 235,795 examples: 134,850 legitimate URLs and 100,945 phishing URLs. Its original label mapping is:

- `0` = phishing
- `1` = legitimate

The dataset includes both URL-derived and webpage-derived features. PhishLens is intended to use only the original URL text and its label, then calculate its own URL-only features. This keeps the training data consistent with the offline inference requirement.

The dataset is licensed under **CC BY 4.0**. If it is adopted, the project will retain the required attribution:

> Prasad, A. & Chandra, S. (2024). *PhiUSIIL Phishing URL (Website)* [Dataset]. UCI Machine Learning Repository. https://doi.org/10.1016/j.cose.2023.103545.

The raw dataset will not be committed to this public repository. Download it separately and keep it in the local `data/raw/` directory, which is excluded by `.gitignore`. The dataset choice remains subject to inspection and validation before it is treated as final.

## Model evaluation

Accuracy alone is not enough for this problem. The evaluation report is intended to include:

- Confusion matrix
- Precision
- Recall
- F1-score
- False-positive rate

Phishing will be treated as the positive class in the project's reports. The test partition will be kept separate from model selection and threshold tuning. Results will be reported with the dataset version and split method so that they can be interpreted properly.

No accuracy, precision or other performance result is claimed until the model has been trained and evaluated.

## Privacy and safe handling

The intended inference workflow is local and offline:

- Submitted URLs are treated as untrusted text.
- The application must not resolve, open or connect to a submitted URL.
- Submitted URLs must not be transmitted, stored or written to diagnostic logs by default.
- Raw datasets and raw phishing URL lists must stay out of the public repository.
- Test examples should use harmless placeholder URLs wherever possible.

The dataset download and model-training setup may require an internet connection. That is separate from assessing a URL with the finished application.

## Planned project structure

The repository layout may change as the implementation takes shape.

```text
PhishLens/
├── data/
│   ├── raw/             # local source data
│   └── processed/       # generated data
├── docs/                # requirements and project notes
├── models/              # generated model artefacts
├── reports/             # evaluation reports
├── src/                 # application and ML code
├── tests/               # automated tests
├── README.md
└── .gitignore
```



## Running the project

Installation and usage instructions will be added after the interface, dependencies and project structure have been selected. The repository does not yet contain a trained model or a working application.

## Licence

The source-code licence has not yet been selected. The dataset has its own licence and attribution requirements. Those do not automatically determine the licence for this project.
