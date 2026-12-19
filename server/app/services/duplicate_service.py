import re
from typing import List, Optional
from sqlalchemy.orm import Session
from sklearn.feature_extraction.text import TfidfVectorizer
from sklearn.metrics.pairwise import cosine_similarity

from app.models.complaint import Complaint
from app.services.workflow_service import CATEGORY_DEPT_MAP


def clean_text(text: str) -> str:
    if not text:
        return ""
    text = text.lower()
    text = re.sub(r"[^\w\s]", " ", text)
    return " ".join(text.split())


def find_similar_complaints(
    db: Session,
    description: str,
    title: Optional[str] = None,
    category: Optional[str] = None,
    threshold: float = 0.25,
    limit: int = 5,
) -> List[dict]:
    query_text = clean_text(f"{title or ''} {description}")
    if not query_text or len(query_text.split()) < 2:
        return []

    # Retrieve existing complaints for comparison (up to 400 most recent)
    complaints = db.query(Complaint).order_by(Complaint.created_at.desc()).limit(400).all()
    if not complaints:
        return []

    corpus = []
    candidates = []
    for c in complaints:
        comp_text = clean_text(f"{c.title} {c.description}")
        if comp_text:
            corpus.append(comp_text)
            candidates.append(c)

    if not corpus:
        return []

    try:
        vectorizer = TfidfVectorizer(ngram_range=(1, 2), stop_words="english", min_df=1)
        all_docs = [query_text] + corpus
        tfidf_matrix = vectorizer.fit_transform(all_docs)

        query_vec = tfidf_matrix[0:1]
        corpus_vecs = tfidf_matrix[1:]

        similarities = cosine_similarity(query_vec, corpus_vecs)[0]

        results = []
        for idx, score in enumerate(similarities):
            # Optional boost if same category
            boosted_score = float(score)
            if category and candidates[idx].category.lower() == category.lower():
                boosted_score = min(1.0, boosted_score * 1.15)

            if boosted_score >= threshold:
                c = candidates[idx]
                dept_name = c.assigned_department or CATEGORY_DEPT_MAP.get(c.category, "General Municipal Services")
                # Expose only non-PII authorized civic complaint details
                results.append({
                    "complaint_id": c.complaint_id,
                    "title": c.title,
                    "description": c.description[:200] + ("..." if len(c.description) > 200 else ""),
                    "category": c.category,
                    "department_name": dept_name,
                    "status": c.status,
                    "similarity_score": round(boosted_score, 2),
                    "created_at": c.created_at,
                })

        results.sort(key=lambda x: x["similarity_score"], reverse=True)
        return results[:limit]
    except Exception:
        return []
