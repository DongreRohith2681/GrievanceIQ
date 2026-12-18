from pathlib import Path
import joblib
import pandas as pd
from sklearn.feature_extraction.text import TfidfVectorizer
from sklearn.linear_model import LogisticRegression
from sklearn.model_selection import train_test_split
from sklearn.metrics import classification_report, confusion_matrix, accuracy_score, precision_score, recall_score, f1_score
from .common import MODELS, REPORTS, ensure_dirs, save_metrics

INPUT = Path(__file__).parents[1] / "dataset/processed/nyc_mapped.csv"

def main():
    ensure_dirs()
    df = pd.read_csv(INPUT, usecols=["text", "standardized_category"])
    before = len(df)
    df["text"] = df["text"].fillna("").astype(str).str.lower().str.replace(r"\s+", " ", regex=True).str.strip()
    df = df[df.standardized_category.notna() & df.standardized_category.ne("")]
    
    x_train, x_test, y_train, y_test = train_test_split(
        df.text, df.standardized_category, test_size=0.2, random_state=42, stratify=df.standardized_category
    )
    
    vectorizer = TfidfVectorizer(ngram_range=(1, 2), min_df=2, max_df=0.95, max_features=50000)
    train_x = vectorizer.fit_transform(x_train)
    test_x = vectorizer.transform(x_test)
    
    model = LogisticRegression(max_iter=1000, class_weight="balanced", random_state=42)
    model.fit(train_x, y_train)
    pred = model.predict(test_x)
    
    artifact = MODELS / "nyc_text_classifier.joblib"
    backup = MODELS / "nyc_text_classifier.joblib.bak"
    if artifact.exists():
        artifact.replace(backup)
        
    joblib.dump({"vectorizer": vectorizer, "model": model, "target": "standardized_category"}, artifact, compress=3)
    
    # Save correction report
    report_path = REPORTS / "nyc_model_correction_report.txt"
    report_content = [
        "CivicFix NYC Model Correction Report",
        "=====================================",
        "",
        f"Total records: {len(df):,}",
        f"Training records: {len(x_train):,}",
        f"Testing records: {len(x_test):,}",
        f"Classes: {sorted(df['standardized_category'].unique())}",
        f"Accuracy: {accuracy_score(y_test, pred):.6f}",
        f"Precision (macro): {precision_score(y_test, pred, average='macro', zero_division=0):.6f}",
        f"Recall (macro): {recall_score(y_test, pred, average='macro', zero_division=0):.6f}",
        f"F1 (macro): {f1_score(y_test, pred, average='macro', zero_division=0):.6f}",
        f"F1 (weighted): {f1_score(y_test, pred, average='weighted', zero_division=0):.6f}",
        "",
        "Classification Report:",
        classification_report(y_test, pred, zero_division=0),
        "",
        f"Model artifact updated at: {artifact}",
    ]
    report_path.write_text("\n".join(report_content), encoding="utf-8")
    print("Successfully trained and saved corrected NYC model.")

if __name__ == "__main__":
    main()
