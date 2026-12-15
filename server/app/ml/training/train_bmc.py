from pathlib import Path
from time import perf_counter

import joblib
import pandas as pd
from sklearn.compose import ColumnTransformer
from sklearn.ensemble import RandomForestClassifier
from sklearn.impute import SimpleImputer
from sklearn.metrics import accuracy_score, classification_report, confusion_matrix, f1_score, precision_score, recall_score
from sklearn.model_selection import train_test_split
from sklearn.pipeline import Pipeline
from sklearn.preprocessing import OneHotEncoder

from .common import ARTIFACTS, MODELS, REPORTS, ensure_dirs

INPUT = Path(__file__).parents[1] / "dataset/processed/bmc_mapped.csv"
TARGET = "standardized_category"
DROP = {"complaint_id", "complaint_date", "complaint_category", "standardized_category", "mapping_status", "complaint_status", "department_assigned", "resolution_days", "num_reassignments", "work_quality_rating", "site_inspected", "defect_liability_claim", "estimated_cost_inr", "citizen_satisfied"}


def main() -> None:
    ensure_dirs()
    started = perf_counter()
    df = pd.read_csv(INPUT, low_memory=False)
    before = len(df)
    df = df.loc[(df["mapping_status"] == "mapped") & df[TARGET].notna()].copy()
    excluded = before - len(df)
    features = [column for column in df.columns if column not in DROP]
    x = df[features]
    y = df[TARGET]
    categorical = list(x.select_dtypes(exclude="number").columns)
    numeric = list(x.select_dtypes(include="number").columns)
    preprocessing = ColumnTransformer([
        ("categorical", Pipeline([("impute", SimpleImputer(strategy="most_frequent")), ("encode", OneHotEncoder(handle_unknown="ignore", min_frequency=20, max_categories=100))]), categorical),
        ("numeric", SimpleImputer(strategy="median"), numeric),
    ])
    classifier = RandomForestClassifier(n_estimators=50, max_depth=20, min_samples_leaf=5, max_features="sqrt", n_jobs=-1, random_state=42, class_weight="balanced")
    pipeline = Pipeline([("preprocessor", preprocessing), ("classifier", classifier)])
    x_train, x_test, y_train, y_test = train_test_split(x, y, test_size=0.2, random_state=42, stratify=y)
    pipeline.fit(x_train, y_train)
    predictions = pipeline.predict(x_test)
    temporary = MODELS / "bmc_structured_classifier.joblib.tmp"
    final = MODELS / "bmc_structured_classifier.joblib"
    joblib.dump({"pipeline": pipeline, "target": TARGET, "features": features}, temporary, compress=3)
    loaded = joblib.load(temporary)
    loaded_prediction = loaded["pipeline"].predict(x_test.iloc[:1])
    if len(loaded_prediction) != 1:
        raise RuntimeError("Serialized BMC model failed sample prediction verification")
    temporary.replace(final)
    elapsed = perf_counter() - started
    labels = sorted(set(y_test) | set(predictions))
    matrix = confusion_matrix(y_test, predictions, labels=labels)
    import matplotlib.pyplot as plt
    plt.figure(figsize=(9, 7)); plt.imshow(matrix, cmap="Blues"); plt.colorbar(); plt.xticks(range(len(labels)), labels, rotation=45, ha="right"); plt.yticks(range(len(labels)), labels); plt.xlabel("Predicted"); plt.ylabel("Actual"); plt.title("BMC confusion matrix")
    for i in range(len(labels)):
        for j in range(len(labels)): plt.text(j, i, matrix[i, j], ha="center", va="center")
    confusion = ARTIFACTS / "bmc_confusion_matrix.png"; plt.tight_layout(); plt.savefig(confusion, dpi=150); plt.close()
    report = [f"Dataset: BMC", f"Records used: {len(df):,}", f"Excluded records: {excluded:,}", f"Training records: {len(x_train):,}", f"Testing records: {len(x_test):,}", f"Input features: {', '.join(features)}", f"Encoded feature count: {pipeline.named_steps['preprocessor'].transform(x_train.iloc[:1]).shape[1]:,}", f"Target: {TARGET}", "Algorithm: OneHotEncoder + optimized Random Forest", f"Training duration seconds: {elapsed:.2f}", f"Accuracy: {accuracy_score(y_test, predictions):.6f}", f"Precision (macro): {precision_score(y_test, predictions, average='macro', zero_division=0):.6f}", f"Recall (macro): {recall_score(y_test, predictions, average='macro', zero_division=0):.6f}", f"F1 (macro): {f1_score(y_test, predictions, average='macro', zero_division=0):.6f}", f"F1 (weighted): {f1_score(y_test, predictions, average='weighted', zero_division=0):.6f}", "", "Classification report:", classification_report(y_test, predictions, zero_division=0), "", "Configuration: n_estimators=50, max_depth=20, min_samples_leaf=5, max_features=sqrt, min_frequency=20, max_categories=100, n_jobs=-1, random_state=42", "Target-derived and post-resolution fields were excluded.", f"Model artifact: {final}", f"Confusion matrix: {confusion}", "Serialized model reload and sample prediction: succeeded"]
    (REPORTS / "bmc_training_report.txt").write_text("\n".join(report), encoding="utf-8")


if __name__ == "__main__":
    main()
