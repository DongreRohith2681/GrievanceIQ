from pathlib import Path
import pandas as pd

BASE = Path(__file__).parent / "dataset" / "processed"
INPUT = BASE / "nyc_processed.csv"
INPUT_RAW = BASE / "../311_Service_Requests_from_2010_to_Present.csv"

def preprocess_nyc_corrected():
    # Read original CSV to access Complaint Type, Descriptor, Location Type, and Incident Address / Street Name / Remarks if available
    source_columns = ["Unique Key", "Complaint Type", "Descriptor", "Location Type", "Incident Address", "Street Name"]
    frame = pd.read_csv(INPUT_RAW, usecols=source_columns, low_memory=False)
    
    # Clean text columns
    for col in ["Complaint Type", "Descriptor", "Location Type", "Incident Address", "Street Name"]:
        frame[col] = frame[col].fillna("").astype(str).str.lower().str.replace(r"\s+", " ", regex=True).str.strip()
        
    frame = frame.drop_duplicates(subset="Unique Key", keep="first").reset_index(drop=True)
    frame = frame[frame["Complaint Type"].ne("")].copy()
    
    # Build a richer text feature by combining Descriptor, Location Type, Incident Address, and Street Name
    frame["text"] = (
        frame["Descriptor"].fillna("") + " " +
        frame["Location Type"].fillna("") + " " +
        frame["Incident Address"].fillna("") + " " +
        frame["Street Name"].fillna("")
    ).str.replace(r"\s+", " ", regex=True).str.strip().replace("", "unknown")
    
    # Save back to nyc_processed.csv
    out_df = frame[["text", "Complaint Type"]]
    out_df.to_csv(INPUT, index=False)
    print("Preprocessed corrected NYC dataset with enhanced text features.")

if __name__ == "__main__":
    preprocess_nyc_corrected()
