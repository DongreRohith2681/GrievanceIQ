from pathlib import Path
import joblib
import pandas as pd
from sklearn.feature_extraction.text import TfidfVectorizer
from sklearn.linear_model import LogisticRegression
from sklearn.model_selection import train_test_split
from .common import MODELS, REPORTS, ensure_dirs, save_metrics

INPUT = Path(__file__).parents[1] / "dataset/processed/nyc_mapped.csv"

def main():
    ensure_dirs(); df = pd.read_csv(INPUT, usecols=["text", "standardized_category"])
    before = len(df); df["text"] = df["text"].fillna("").astype(str).str.lower().str.replace(r"\s+", " ", regex=True).str.strip(); df = df[df.standardized_category.notna() & df.standardized_category.ne("")]
    x_train, x_test, y_train, y_test = train_test_split(df.text, df.standardized_category, test_size=.2, random_state=42, stratify=df.standardized_category)
    vectorizer = TfidfVectorizer(ngram_range=(1,2), min_df=2, max_df=.95, max_features=50000); train_x=vectorizer.fit_transform(x_train); test_x=vectorizer.transform(x_test)
    model=LogisticRegression(max_iter=1000, class_weight="balanced", random_state=42); model.fit(train_x,y_train); pred=model.predict(test_x)
    artifact=MODELS/"nyc_text_classifier.joblib"; joblib.dump({"vectorizer":vectorizer,"model":model,"target":"standardized_category"},artifact)
    save_metrics(REPORTS/"nyc_training_report.txt","NYC",len(df),before-len(df),"text","standardized_category","TF-IDF + Logistic Regression",y_test,pred,f"TF-IDF matrix: {train_x.shape}; class_weight=balanced; artifact: {artifact}")

if __name__ == "__main__": main()
