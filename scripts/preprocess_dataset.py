from pathlib import Path

from phishlens.data.preprocessing import clean_dataset, load_dataset

INPUT_PATH = Path("data/raw/phiusiil/PhiUSIIL_Phishing_URL_Dataset.csv")
OUTPUT_PATH = Path("data/processed/phiusiil_cleaned.csv")


def main() -> None:
    """Clean the original dataset and save the processed records."""
    df = load_dataset(INPUT_PATH)
    cleaned = clean_dataset(df)

    if cleaned.empty:
        raise ValueError("No records remain after preprocessing.")

    OUTPUT_PATH.parent.mkdir(parents=True, exist_ok=True)

    cleaned.to_csv(OUTPUT_PATH, index=False, encoding="utf-8")

    print("Original records:", len(df))
    print("Cleaned records:", len(cleaned))
    print("Removed records:", len(df) - len(cleaned))
    print("Output file:", OUTPUT_PATH)


if __name__ == "__main__":
    main()
