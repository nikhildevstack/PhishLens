from dataclasses import dataclass

import numpy as np
import pandas as pd
from scipy.sparse import csr_matrix, hstack
from sklearn.feature_extraction.text import HashingVectorizer, TfidfTransformer
from sklearn.neural_network import MLPClassifier
from sklearn.pipeline import Pipeline, make_pipeline
from sklearn.preprocessing import StandardScaler
from sklearn.svm import LinearSVC
from xgboost import XGBClassifier

from phishlens.features.url_statistics import feature_matrix

RANDOM_SEED = 42
BATCH_SIZE = 10_000


@dataclass
class ClassifierPair:
    text: Pipeline
    tree: XGBClassifier

    @classmethod
    def fit(cls, urls: list[str], labels: np.ndarray) -> "ClassifierPair":
        text = make_pipeline(
            HashingVectorizer(
                analyzer="char",
                ngram_range=(2, 5),
                n_features=2**21,
                alternate_sign=False,
                norm=None,
                dtype=np.float32,
            ),
            TfidfTransformer(sublinear_tf=True),
            LinearSVC(C=8, dual=True, max_iter=800, random_state=RANDOM_SEED),
        ).fit(urls, labels)
        tree = XGBClassifier(
            n_estimators=350,
            learning_rate=0.12,
            max_depth=10,
            n_jobs=3,
            tree_method="hist",
            random_state=RANDOM_SEED,
        ).fit(feature_matrix(urls), labels)
        return cls(text, tree)

    def margin(self, urls: list[str], features: np.ndarray) -> np.ndarray:
        return self.text.decision_function(urls) + 0.15 * self.tree.predict(
            features, output_margin=True
        )


def neural_vectors(urls: list[str], scaled: np.ndarray) -> csr_matrix:
    characters = HashingVectorizer(
        analyzer="char",
        ngram_range=(2, 4),
        n_features=8192,
        dtype=np.float32,
        lowercase=False,
    ).transform(urls)
    return hstack(
        [characters, np.clip(scaled, -4, 4) * 0.08],
        format="csr",
        dtype=np.float32,
    )


@dataclass
class NeuralClassifier:
    scaler: StandardScaler
    network: MLPClassifier

    @classmethod
    def fit(cls, urls: list[str], labels: np.ndarray) -> "NeuralClassifier":
        scaler = StandardScaler()
        scaled = scaler.fit_transform(feature_matrix(urls))
        network = MLPClassifier(
            hidden_layer_sizes=(64, 24),
            batch_size=1024,
            learning_rate_init=0.004,
            random_state=RANDOM_SEED,
            max_iter=12,
        ).fit(neural_vectors(urls, scaled), labels)
        return cls(scaler, network)

    def margin(self, urls: list[str], features: np.ndarray) -> np.ndarray:
        vectors = neural_vectors(urls, self.scaler.transform(features))
        probabilities = np.clip(
            self.network.predict_proba(vectors)[:, 1], 1e-6, 1 - 1e-6
        )
        return np.clip(np.log(probabilities / (1 - probabilities)), -10, 10)


@dataclass
class PhishingEnsemble:
    original: ClassifierPair
    expanded: ClassifierPair
    specialist: ClassifierPair
    neural: NeuralClassifier

    def component_scores(self, urls: list[str]) -> np.ndarray:
        """Return the previous ensemble, specialist and scaled neural margins."""
        if not urls:
            raise ValueError("No URLs supplied")
        batches = []
        for offset in range(0, len(urls), BATCH_SIZE):
            batch = urls[offset : offset + BATCH_SIZE]
            features = feature_matrix(batch)
            previous = (
                0.5
                * (
                    self.original.margin(batch, features)
                    + self.expanded.margin(batch, features)
                )
                + 0.05
            )
            batches.append(
                np.column_stack(
                    (
                        previous,
                        self.specialist.margin(batch, features),
                        0.24 * self.neural.margin(batch, features),
                    )
                )
            )
        return np.vstack(batches)


def fit_pair(df: pd.DataFrame) -> ClassifierPair:
    # The estimators use positive margins for phishing. CSV label 0 is phishing.
    return ClassifierPair.fit(df["URL"].tolist(), df["label"].eq(0).to_numpy())


def fit_ensemble(
    original: pd.DataFrame,
    expanded: pd.DataFrame,
    specialist: pd.DataFrame,
    feed: pd.DataFrame,
) -> PhishingEnsemble:
    original_pair = fit_pair(original)
    expanded_pair = fit_pair(expanded)
    specialist_pair = fit_pair(specialist)
    neural_data = pd.concat([expanded, feed], ignore_index=True)
    neural = NeuralClassifier.fit(
        neural_data["URL"].tolist(), neural_data["label"].eq(0).to_numpy()
    )
    return PhishingEnsemble(original_pair, expanded_pair, specialist_pair, neural)


def combine_scores(scores: np.ndarray) -> np.ndarray:
    """Combine classifier margins with the weights selected on validation data."""
    return 0.8 * scores[:, 0] + 0.1 * scores[:, 1] + 0.1 * scores[:, 2] + 0.08
