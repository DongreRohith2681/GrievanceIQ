# Machine Learning Documentation - CivicFix / GrievanceIQ

CivicFix integrates two supervised machine learning models trained on municipal grievance datasets.

---

## 1. NYC Text Classification Model

- **Dataset**: NYC 311 Service Requests (~364,558 records).
- **Algorithm**: TF-IDF Vectorization + Logistic Regression.
- **Purpose**: Classifies free-form citizen complaint descriptions into standardized CivicFix categories (`Road Maintenance`, `Public Safety`, `Sanitation`, `Other`).
- **Endpoint**: `POST /ml/predict/nyc`
- **Limitations**:
  - The source training distribution mapped successfully to 4 primary categories. Categories such as `Water Supply`, `Electricity`, and `Drainage` have zero training samples in NYC 311; manual category selection remains available and recommended for those domains.
  - Probability scores (`predict_proba`) represent model confidence, not calibrated real-world probabilities.

---

## 2. BMC Structured Classification Model

- **Dataset**: Mumbai BMC (~960,000 records).
- **Algorithm**: Random Forest Classifier over structured tabular features.
- **Purpose**: Classifies structured civic service requests.
- **Endpoint**: `POST /ml/predict/bmc`
- **Limitations**:
  - Requires structured tabular input features; raw citizen description text must never be passed directly to the BMC model.
