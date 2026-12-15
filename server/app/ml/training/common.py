from pathlib import Path

import matplotlib.pyplot as plt
from sklearn.metrics import accuracy_score, classification_report, confusion_matrix, f1_score, precision_score, recall_score

BASE = Path(__file__).parents[1]
MODELS = BASE / "models"
REPORTS = BASE / "reports"
ARTIFACTS = BASE / "artifacts"


def ensure_dirs():
    for path in (MODELS, REPORTS, ARTIFACTS):
        path.mkdir(parents=True, exist_ok=True)


def save_metrics(report_path, dataset, records, excluded, features, target, algorithm, y_test, predictions, details):
    labels = sorted(set(y_test) | set(predictions))
    matrix = confusion_matrix(y_test, predictions, labels=labels)
    plt.figure(figsize=(9, 7))
    plt.imshow(matrix, cmap="Blues")
    plt.colorbar()
    plt.xticks(range(len(labels)), labels, rotation=45, ha="right")
    plt.yticks(range(len(labels)), labels)
    plt.xlabel("Predicted")
    plt.ylabel("Actual")
    plt.title(f"{dataset} confusion matrix")
    for i in range(len(labels)):
        for j in range(len(labels)):
            plt.text(j, i, matrix[i, j], ha="center", va="center")
    artifact = ARTIFACTS / f"{dataset.lower()}_confusion_matrix.png"
    plt.tight_layout()
    plt.savefig(artifact, dpi=150)
    plt.close()
    metrics = [f"Dataset: {dataset}", f"Records used: {records:,}", f"Excluded records: {excluded:,}", f"Input features: {features}", f"Target: {target}", f"Algorithm: {algorithm}", "", f"Accuracy: {accuracy_score(y_test, predictions):.6f}", f"Precision (macro): {precision_score(y_test, predictions, average='macro', zero_division=0):.6f}", f"Recall (macro): {recall_score(y_test, predictions, average='macro', zero_division=0):.6f}", f"F1 (macro): {f1_score(y_test, predictions, average='macro', zero_division=0):.6f}", f"F1 (weighted): {f1_score(y_test, predictions, average='weighted', zero_division=0):.6f}", "", "Classification report:", classification_report(y_test, predictions, zero_division=0), "", details, f"Confusion matrix: {artifact}"]
    report_path.write_text("\n".join(metrics), encoding="utf-8")
    return artifact
