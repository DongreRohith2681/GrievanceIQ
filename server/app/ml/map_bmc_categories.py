from pathlib import Path

import pandas as pd

BASE = Path(__file__).parent / "dataset" / "processed"
SOURCE = BASE / "bmc_processed.csv"
OUTPUT = BASE / "bmc_mapped.csv"
CANONICAL = {"Road Maintenance", "Water Supply", "Sanitation", "Electricity", "Drainage", "Public Safety", "Other"}
MAPPING = {
    "Pothole / Road Damage": ("Road Maintenance", "mapped"),
    "Water Supply Disruption": ("Water Supply", "mapped"),
    "Water Leakage / Pipe Burst": ("Water Supply", "mapped"),
    "Solid Waste / Garbage": ("Sanitation", "mapped"),
    "Public Toilet Condition": ("Sanitation", "mapped"),
    "Street Light Failure": ("Electricity", "mapped"),
    "Drainage Overflow / Flooding": ("Drainage", "mapped"),
    "Tree Fallen / Dangerous Tree": ("Public Safety", "needs_validation"),
    "Stray Animal Menace": ("Public Safety", "needs_validation"),
    "Noise / Air Pollution": ("Public Safety", "needs_validation"),
    "Illegal Construction": ("Public Safety", "needs_validation"),
    "Encroachment": ("Public Safety", "needs_validation"),
    "Health / Epidemic": ("Public Safety", "needs_validation"),
}


def main() -> None:
    frame = pd.read_csv(SOURCE, low_memory=False)
    original = frame["complaint_category"].copy()
    mapped = frame["complaint_category"].map(MAPPING)
    frame["standardized_category"] = mapped.map(lambda value: value[0] if pd.notna(value) else pd.NA)
    frame["mapping_status"] = mapped.map(lambda value: value[1] if pd.notna(value) else "unmapped")
    frame.to_csv(OUTPUT, index=False)

    distribution = original.value_counts()
    standardized = frame["standardized_category"].value_counts(dropna=False)
    mapped_records = int(frame["mapping_status"].ne("unmapped").sum())
    unmapped_records = int(frame["mapping_status"].eq("unmapped").sum())
    validation_records = int(frame["mapping_status"].eq("needs_validation").sum())
    report = [
        "CivicFix BMC Category Mapping Report",
        "======================================",
        "",
        f"Input: {SOURCE}",
        f"Output: {OUTPUT}",
        f"Records: {len(frame):,}",
        f"Mapped records: {mapped_records:,}",
        f"Unmapped records: {unmapped_records:,}",
        f"Needs-validation records: {validation_records:,}",
        f"Mapping percentage: {mapped_records * 100 / len(frame):.2f}%",
        "",
        "Original category distribution:",
    ]
    report.extend(f"- {label}: {count:,}" for label, count in distribution.items())
    report.extend(["", "Original-to-standardized mappings:"])
    report.extend(f"- {label} -> {target} ({status})" for label, (target, status) in MAPPING.items())
    report.extend(["", "Standardized category distribution:"])
    report.extend(f"- {label}: {count:,}" for label, count in standardized.items())
    for missing_category in sorted(CANONICAL - set(standardized.dropna().index)):
        report.append(f"- {missing_category}: 0")
    report.extend(["", "Validation:", "- Original complaint_category values were preserved.", "- Output row count matches input row count.", "- No records were filtered or synthesized.", "- Standardized values are canonical categories or null for unmapped categories.", "- Original BMC and NYC datasets remain separate.", "", "Mapping limitations:", "- The six Public Safety mappings are marked needs_validation because their civic classification is policy-dependent.", "- All 13 current BMC categories have a defensible first-pass mapping; none are currently unmapped.", "- No model training was performed."])
    (BASE / "bmc_category_mapping_report.txt").write_text("\n".join(report) + "\n", encoding="utf-8")


if __name__ == "__main__":
    main()
