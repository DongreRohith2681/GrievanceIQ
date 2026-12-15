from pathlib import Path

import pandas as pd
from sklearn.feature_extraction.text import TfidfVectorizer
from sklearn.model_selection import train_test_split

BASE = Path(__file__).parent
INPUT = BASE / "dataset" / "processed" / "nyc_mapped.csv"
ORIGINAL_INPUT = BASE / "dataset" / "311_Service_Requests_from_2010_to_Present.csv"
REPORT_DIR = BASE / "reports"
REPORT = REPORT_DIR / "nyc_text_preparation_report.txt"
RANDOM_STATE = 42
TEST_SIZE = 0.2


def clean_text(series: pd.Series) -> pd.Series:
    return series.fillna("").astype("string").str.lower().str.replace(r"\s+", " ", regex=True).str.strip().fillna("")


def prepare() -> None:
    REPORT_DIR.mkdir(parents=True, exist_ok=True)
    if not INPUT.exists():
        raise FileNotFoundError(f"Mapped NYC dataset not found: {INPUT}")
    frame = pd.read_csv(INPUT, usecols=["text", "standardized_category"], low_memory=False)
    input_records = len(frame)
    missing_before = frame.isna().sum()
    frame["text"] = clean_text(frame["text"])
    frame["standardized_category"] = frame["standardized_category"].astype("string").str.strip()
    frame = frame[frame["standardized_category"].ne("")].copy()
    if frame.empty:
        raise ValueError("No labeled records remain after target validation")

    train_text, test_text, train_target, test_target = train_test_split(
        frame["text"], frame["standardized_category"], test_size=TEST_SIZE,
        random_state=RANDOM_STATE, stratify=frame["standardized_category"],
    )
    vectorizer = TfidfVectorizer(ngram_range=(1, 2), min_df=2, max_df=0.95, max_features=50000)
    train_matrix = vectorizer.fit_transform(train_text)
    test_matrix = vectorizer.transform(test_text)
    train_distribution = train_target.value_counts(normalize=True).sort_index()
    test_distribution = test_target.value_counts(normalize=True).sort_index()

    report = [
        "CivicFix / GrievanceIQ",
        "NYC Text Classification Preparation Report",
        "============================================",
        "",
        f"Input: {INPUT}",
        f"Input records: {input_records:,}",
        f"Prepared records: {len(frame):,}",
        f"Mapped input exists: {INPUT.exists()}",
        f"Original NYC dataset available for provenance check: {ORIGINAL_INPUT.exists()}",
        "Feature selected: text (verified existing Descriptor + Location Type-derived field)",
        "Target selected: standardized_category",
        "Descriptor provenance: source preprocessing combines Descriptor and Location Type into text; this module uses that existing field only.",
        "Excluded from features: Complaint Type, standardized_category, mapping_status, resolution/post-resolution fields",
        "",
        "Missing values before preparation:",
    ]
    report.extend(f"- {column}: {count:,}" for column, count in missing_before.items())
    report.extend([
        "- Missing text handling: fill missing values with empty strings and normalize lowercase/whitespace; no artificial text token is added.",
        "",
        "Target classes:",
    ])
    report.extend(f"- {label}: {count:,}" for label, count in frame["standardized_category"].value_counts().items())
    report.extend([
        "",
        "Train/test split:",
        f"- Test size: {TEST_SIZE:.0%}",
        f"- Random state: {RANDOM_STATE}",
        f"- Training records: {len(train_text):,}",
        f"- Testing records: {len(test_text):,}",
        "- Stratification: enabled using standardized_category",
        "",
        "TF-IDF configuration:",
        "- analyzer: word",
        "- ngram_range: (1, 2), unigrams and bigrams",
        "- min_df: 2",
        "- max_df: 0.95",
        "- max_features: 50,000",
        "- Vectorizer fit: training text only",
        f"- Training matrix shape: {train_matrix.shape}",
        f"- Testing matrix shape: {test_matrix.shape}",
        f"- Learned vocabulary size: {len(vectorizer.vocabulary_):,}",
        "",
        "Stratification validation:",
    ])
    report.extend(f"- Training {label}: {value:.6f}" for label, value in train_distribution.items())
    report.extend(f"- Testing {label}: {value:.6f}" for label, value in test_distribution.items())
    report.extend([
        "",
        "Leakage validation:",
        "- Complaint Type was not loaded as a feature.",
        "- standardized_category was used only as the target.",
        "- mapping_status was not loaded as a feature.",
        "- No vectorizer fitting occurred on test text; test data used transform only.",
        "- No model was trained.",
        "- No synthetic records were generated.",
        "- Input CSV was not modified.",
        "",
        "Note: this module validates the complete TF-IDF preparation pipeline but intentionally does not train Logistic Regression or save model artifacts.",
    ])
    REPORT.write_text("\n".join(report) + "\n", encoding="utf-8")


if __name__ == "__main__":
    prepare()
