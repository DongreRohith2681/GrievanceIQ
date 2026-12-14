from pathlib import Path

import pandas as pd


DATASET_PATH = Path(__file__).parent / "dataset" / "311_Service_Requests_from_2010_to_Present.csv"
OUTPUT_DIR = Path(__file__).parent / "dataset" / "processed"
OUTPUT_DATASET_PATH = OUTPUT_DIR / "nyc_processed.csv"
REPORT_PATH = OUTPUT_DIR / "preprocessing_report.txt"
REQUIRED_COLUMNS = ["Complaint Type", "Descriptor", "Location Type"]
DEDUPLICATION_COLUMN = "Unique Key"


def clean_text(series: pd.Series) -> pd.Series:
    return series.fillna("").astype("string").str.lower().str.replace(r"\s+", " ", regex=True).str.strip()


def preprocess() -> None:
    OUTPUT_DIR.mkdir(parents=True, exist_ok=True)
    source_columns = [DEDUPLICATION_COLUMN, *REQUIRED_COLUMNS]
    frame = pd.read_csv(DATASET_PATH, usecols=source_columns, low_memory=False)
    before = len(frame)
    missing_before = frame[REQUIRED_COLUMNS].isna().sum()
    duplicate_count = int(frame.duplicated(subset=DEDUPLICATION_COLUMN).sum())
    empty_label_count = int(frame["Complaint Type"].isna().sum())

    for column in REQUIRED_COLUMNS:
        frame[column] = clean_text(frame[column])

    frame = frame.drop_duplicates(subset=DEDUPLICATION_COLUMN, keep="first").reset_index(drop=True)
    frame = frame[frame["Complaint Type"].ne("")].copy()
    frame["text"] = (frame["Descriptor"].fillna("") + " " + frame["Location Type"].fillna("")).str.replace(r"\s+", " ", regex=True).str.strip().replace("", "unknown")
    frame = frame[["text", "Complaint Type"]]
    frame.to_csv(OUTPUT_DATASET_PATH, index=False)

    distribution = frame["Complaint Type"].value_counts()
    report = [
        "CivicFix / GrievanceIQ",
        "NYC Dataset Preprocessing Report",
        "================================",
        "",
        f"Source: {DATASET_PATH}",
        f"Output: {OUTPUT_DATASET_PATH}",
        "Original CSV modified: No",
        "Model training performed: No",
        "Synthetic data generated: No",
        "",
        "Preprocessing steps:",
        "- Read only Complaint Type, Descriptor, and Location Type with Pandas.",
        "- Filled missing text values with empty strings.",
        "- Converted selected text columns to lowercase.",
        "- Normalized repeated whitespace and stripped surrounding whitespace.",
        "- Removed duplicate records across the three selected source columns.",
        "- Removed rows with an empty Complaint Type because a target label is required.",
        "- Created text by concatenating cleaned Descriptor and Location Type.",
        "- Preserved cleaned original Complaint Type labels without CivicFix remapping.",
        "",
        "Summary:",
        f"Total records before preprocessing: {before:,}",
        f"Total records after preprocessing: {len(frame):,}",
        f"Duplicate records removed by {DEDUPLICATION_COLUMN}: {duplicate_count:,}",
        f"Unique Complaint Type categories: {distribution.size:,}",
        "",
        "Missing values before cleaning:",
    ]
    report.extend(f"- {column}: {count:,}" for column, count in missing_before.items())
    report.append(f"- Empty Complaint Type rows removed: {empty_label_count:,}")
    report.extend(["", "Category distribution:"])
    report.extend(f"- {label}: {count:,}" for label, count in distribution.items())
    report.extend(["", "Output columns:", "- text", "- Complaint Type", "", "No TF-IDF or Logistic Regression model was trained."])
    REPORT_PATH.write_text("\n".join(report) + "\n", encoding="utf-8")


if __name__ == "__main__":
    preprocess()
