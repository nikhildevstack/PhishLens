from pathlib import Path

from phishlens.data.preprocessing import load_dataset
from phishlens.modeling.baseline import evaluate_baseline

TRAINING_DATA = Path("data/processed/splits/train.csv")


def main() -> None:
    results = evaluate_baseline(load_dataset(TRAINING_DATA))

    print("Training set (phishing is positive)")
    print(f"True positives:  {results['true_positives']:,}")
    print(f"True negatives:  {results['true_negatives']:,}")
    print(f"False positives: {results['false_positives']:,}")
    print(f"False negatives: {results['false_negatives']:,}")

    precision = results["precision"]
    print(f"Accuracy: {results['accuracy']:.4%}")
    print(f"Precision: {precision:.4%}" if precision is not None else "Precision: N/A")
    print(f"Recall: {results['recall']:.4%}")
    print(f"F1-score: {results['f1']:.4%}")
    print(f"False positive rate: {results['false_positive_rate']:.4%}")
    print(f"False negative rate: {results['false_negative_rate']:.4%}")


if __name__ == "__main__":
    main()
