from pathlib import Path

import pandas as pd


def main():

    # Load dataset
    dataset_path = Path("data/raw/phiusiil/PhiUSIIL_Phishing_URL_Dataset.csv")

    df = pd.read_csv(
        dataset_path,
        encoding="utf-8-sig",
        low_memory=False,
    )

    print("Dimensions:", df.shape)

    for column in df.columns:
        print(column)

    print(df.dtypes.to_string())

    missing = df.isna().sum()

    if missing.any():
        print(missing[missing > 0].to_string())
    else:
        print("No missing values found.")

    print("Duplicate rows:", df.duplicated().sum())
    print("Duplicate URLs:", df["URL"].duplicated().sum())

    print(df["label"].value_counts(dropna=False).sort_index())

    memory = df.memory_usage(deep=True).sum() / (1024**2)
    print(f"{memory:.2f} MiB")

    # Number of unique URLs
    unique_urls = df["URL"].nunique()
    print("Number of unique URLs:", unique_urls)

    # Count occurrences of each URL
    url_counts = df["URL"].value_counts()

    # Filter URLs appearing more than once
    duplicate_urls = url_counts[url_counts > 1]

    print("Distinct URLs appearing more than once:", len(duplicate_urls))

    # Maximum occurrences of a single URL
    print("Maximum occurrences of a single URL:", url_counts.max())

    # Identify URLs associated with multiple labels
    conflicting_labels = df.groupby("URL")["label"].nunique()

    # Keep only URLs with more than one distinct label
    conflicting_labels = conflicting_labels[conflicting_labels > 1]

    print("Distinct URLs associated with conflicting labels:", len(conflicting_labels))

    # Calculate the length of every URL
    url_lengths = df["URL"].str.len()

    print("Minimum URL length:", url_lengths.min())
    print("Maximum URL length:", url_lengths.max())
    print("Mean URL length:", url_lengths.mean())
    print("Median URL length:", url_lengths.median())

    # Count URLs exceeding 2048 characters
    long_urls = (url_lengths > 2048).sum()

    print("URLs exceeding 2048 characters:", long_urls)

    # Calculate class counts
    class_counts = df["label"].value_counts()

    # Calculate class percentages
    class_percentages = df["label"].value_counts(normalize=True) * 100

    # Combine counts and percentages into a DataFrame
    class_distribution = pd.DataFrame(
        {"Count": class_counts, "Percentage": class_percentages}
    )

    print(class_distribution)

    calculated_lengths = df["URL"].str.len()

    length_mismatches = (calculated_lengths != df["URLLength"]).sum()

    print("URL length mismatches:", length_mismatches)

    whitespace_urls = (df["URL"] != df["URL"].str.strip()).sum()

    print("URLs with leading or trailing whitespace:", whitespace_urls)

    empty_urls = (df["URL"].str.strip() == "").sum()

    print("URLs empty after stripping whitespace:", empty_urls)

    http_urls = (df["URL"].str.lower().str.startswith("http://")).sum()

    print("URLs beginning with HTTP:", http_urls)

    https_urls = (df["URL"].str.lower().str.startswith("https://")).sum()

    print("URLs beginning with HTTPS:", https_urls)

    neither_scheme = (
        ~df["URL"].str.lower().str.startswith(("http://", "https://"))
    ).sum()

    print("URLs beginning with neither scheme:", neither_scheme)


if __name__ == "__main__":
    main()
