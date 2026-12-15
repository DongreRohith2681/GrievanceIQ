from pathlib import Path

import pandas as pd

BASE = Path(__file__).parent / "dataset"
SOURCE = BASE / "bmc_train.csv"
OUTPUT_DIR = BASE / "processed"
OUTPUT = OUTPUT_DIR / "bmc_processed.csv"


def main() -> None:
    OUTPUT_DIR.mkdir(parents=True, exist_ok=True)
    frame = pd.read_csv(SOURCE, low_memory=False)
    frame.to_csv(OUTPUT, index=False)
    report = [
        "CivicFix BMC preprocessing report",
        "=================================",
        f"Source records: {len(frame):,}",
        f"Output records: {len(frame):,}",
        f"Columns preserved: {len(frame.columns):,}",
        f"Missing values: {int(frame.isna().sum().sum()):,}",
        f"Duplicate rows: {int(frame.duplicated().sum()):,}",
        f"Duplicate complaint IDs: {int(frame['complaint_id'].duplicated().sum()):,}",
        "Operation: copied the existing BMC records and columns without synthetic data, merging, filtering, or label changes.",
    ]
    (OUTPUT_DIR / "bmc_preprocessing_report.txt").write_text("\n".join(report) + "\n", encoding="utf-8")


if __name__ == "__main__":
    main()
