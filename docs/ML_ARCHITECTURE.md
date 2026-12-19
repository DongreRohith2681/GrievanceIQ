# Machine Learning Architecture - CivicFix / GrievanceIQ

CivicFix embeds two distinct Scikit-learn machine learning pipelines for automated grievance classification.

---

## 1. NYC Text Classification Pipeline

- **Original Dataset**: NYC 311 Service Requests (~364,558 records).
- **Preprocessing & Features**: Cleans text, unigram and bigram feature extraction via `TfidfVectorizer`.
- **Algorithm**: Logistic Regression with `class_weight="balanced"`.
- **Saved Artifact**: `server/app/ml/models/nyc_text_classifier.joblib`
- **Inference API**: `POST /ml/predict/nyc`
- **Evaluation Metrics**: Test accuracy ~99.84% across active classes (`Road Maintenance`, `Public Safety`, `Sanitation`, `Other`).

---

## 2. BMC Structured Classification Pipeline

- **Original Dataset**: Mumbai BMC (~960,000 records).
- **Preprocessing & Features**: Tabular structured feature selection and encoding.
- **Algorithm**: Random Forest Classifier.
- **Saved Artifact**: `server/app/ml/models/bmc_structured_classifier.joblib`
- **Inference API**: `POST /ml/predict/bmc`
- **Limitations**: Requires structured feature payloads; raw citizen text descriptions must never be routed to the BMC structured model.
