from pathlib import Path
import pandas as pd

BASE = Path(__file__).parent / "dataset" / "processed"
CANONICAL = {
    "Road Maintenance",
    "Water Supply",
    "Sanitation",
    "Electricity",
    "Drainage",
    "Public Safety",
    "Other",
}

# Refined mapping from NYC Complaint Types to CivicFix 7 Standardized Categories
NYC_MAP = {
    # Public Safety
    "Noise - Street/Sidewalk": ("Public Safety", "mapped"),
    "Noise - Commercial": ("Public Safety", "mapped"),
    "Noise - Vehicle": ("Public Safety", "mapped"),
    "Noise - Park": ("Public Safety", "mapped"),
    "Noise - House of Worship": ("Public Safety", "mapped"),
    "Animal Abuse": ("Public Safety", "mapped"),
    "Animal in a Park": ("Public Safety", "mapped"),
    "Drinking": ("Public Safety", "mapped"),
    "Homeless Encampment": ("Public Safety", "mapped"),
    "Panhandling": ("Public Safety", "mapped"),
    "Disorderly Youth": ("Public Safety", "mapped"),
    "Illegal Fireworks": ("Public Safety", "mapped"),
    "Urinating in Public": ("Public Safety", "mapped"),
    
    # Road Maintenance
    "Traffic": ("Road Maintenance", "mapped"),
    "Bike/Roller/Skate Chronic": ("Road Maintenance", "mapped"),
    "Blocked Driveway": ("Road Maintenance", "mapped"),
    "Illegal Parking": ("Road Maintenance", "mapped"),
    "Derelict Vehicle": ("Road Maintenance", "mapped"),

    # Sanitation
    "Graffiti": ("Sanitation", "mapped"),
    "Vending": ("Sanitation", "mapped"),

    # Other / Miscellaneous
    "Posting Advertisement": ("Other", "mapped"),
    "Agency Issues": ("Other", "mapped"),
    "Squeegee": ("Other", "mapped"),
    "Ferry Complaint": ("Other", "mapped"),
}

BMC_MAP = {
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

def detect_category_column(frame: pd.DataFrame, dataset_name: str) -> str:
    candidates = ["Complaint Type", "complaint_category", "complaint_type", "category"]
    matches = [column for column in candidates if column in frame.columns]
    if len(matches) != 1:
        raise ValueError(f"Could not uniquely identify category column for {dataset_name}: {matches}")
    return matches[0]

def map_dataset(filename: str, mapping: dict[str, tuple[str, str]], output_name: str):
    source = BASE / filename
    if not source.exists():
        return None
    frame = pd.read_csv(source)
    category_column = detect_category_column(frame, filename)
    original_categories = frame[category_column].copy()
    normalized_mapping = {str(key).strip().casefold(): value for key, value in mapping.items()}
    mapped = frame[category_column].map(lambda value: normalized_mapping.get(str(value).strip().casefold()))
    frame["standardized_category"] = mapped.map(lambda value: value[0] if pd.notna(value) else "Other")
    frame["mapping_status"] = mapped.map(lambda value: value[1] if pd.notna(value) else "unmapped")
    frame.to_csv(BASE / output_name, index=False)
    return {
        "name": filename,
        "frame": frame,
        "category_column": category_column,
        "original_categories": original_categories,
        "mapping": mapping,
        "mapped_records": int(frame["mapping_status"].ne("unmapped").sum()),
        "unmapped_records": int(frame["mapping_status"].eq("unmapped").sum()),
        "validation_records": int(frame["mapping_status"].eq("needs_validation").sum()),
    }

def main():
    results = [
        map_dataset("nyc_processed.csv", NYC_MAP, "nyc_mapped.csv"),
        map_dataset("bmc_processed.csv", BMC_MAP, "bmc_mapped.csv"),
    ]
    report = [
        "CivicFix Category Standardization Report (Corrected)",
        "=====================================================",
        "",
        "Mapped NYC complaint types into expanded CivicFix canonical categories.",
        "",
    ]
    for result in results:
        if result is None:
            continue
        frame = result["frame"]
        report.extend([f"Dataset: {result['name']}", f"Category column: {result['category_column']}", f"Records: {len(frame):,}", f"Mapped records: {result['mapped_records']:,}", f"Unmapped records: {result['unmapped_records']:,}", f"Successfully mapped percentage: {(result['mapped_records'] + result['unmapped_records']) * 100 / len(frame):.2f}%", "Original category distribution:"])
        report.extend(f"- {label}: {count:,}" for label, count in result["original_categories"].value_counts().items())
        report.append("Standardized distribution:")
        report.extend(f"- {label}: {count:,}" for label, count in frame["standardized_category"].value_counts(dropna=False).items())
        report.append("")
    (BASE / "category_mapping_report.txt").write_text("\n".join(report) + "\n", encoding="utf-8")

if __name__ == "__main__":
    main()
