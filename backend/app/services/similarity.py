"""NLP text normalization and TF-IDF + Cosine Similarity matching engine."""

import math
import re
from collections import Counter
from datetime import datetime, timezone
from typing import Any

from app.config import DEFAULT_HIGH_RISK_THRESHOLD, DEFAULT_REVIEW_THRESHOLD

try:
    from sklearn.feature_extraction.text import TfidfVectorizer
    from sklearn.metrics.pairwise import cosine_similarity

    _HAS_SKLEARN = True
except ImportError:  # pragma: no cover - fallback when scipy/sklearn is unavailable
    _HAS_SKLEARN = False

ENGLISH_STOPWORDS = frozenset(
    {
        "a", "about", "above", "after", "again", "against", "all", "am", "an", "and",
        "any", "are", "as", "at", "be", "because", "been", "before", "being", "below",
        "between", "both", "but", "by", "can", "did", "do", "does", "doing", "down",
        "during", "each", "few", "for", "from", "further", "had", "has", "have",
        "having", "he", "her", "here", "hers", "herself", "him", "himself", "his",
        "how", "i", "if", "in", "into", "is", "it", "its", "itself", "just", "me",
        "more", "most", "my", "myself", "no", "nor", "not", "now", "of", "off", "on",
        "once", "only", "or", "other", "our", "ours", "ourselves", "out", "over",
        "own", "same", "she", "should", "so", "some", "such", "than", "that", "the",
        "their", "theirs", "them", "themselves", "then", "there", "these", "they",
        "this", "those", "through", "to", "too", "under", "until", "up", "very",
        "was", "we", "were", "what", "when", "where", "which", "while", "who",
        "whom", "why", "will", "with", "you", "your", "yours", "yourself",
    }
)


def normalize_text(text: str) -> str:
    """Normalize CV text for TF-IDF vectorization."""
    lowered = text.lower()
    cleaned = re.sub(r"[^a-z0-9\s]", " ", lowered)
    collapsed = re.sub(r"\s+", " ", cleaned).strip()
    return collapsed


def _normalize_phone_digits(phone: str | None) -> str:
    if not phone:
        return ""
    digits = re.sub(r"\D", "", phone)
    return digits[-9:] if len(digits) >= 9 else digits


def _tokenize_ngrams(text: str) -> list[str]:
    """Extract unigrams and bigrams after English stopword removal."""
    tokens = [
        tok
        for tok in re.findall(r"\b[a-z0-9]{2,}\b", text.lower())
        if tok not in ENGLISH_STOPWORDS
    ]
    bigrams = [f"{tokens[i]} {tokens[i + 1]}" for i in range(len(tokens) - 1)]
    return tokens + bigrams


def _compute_tfidf_cosine_matrix(corpus: list[str]) -> list[list[float]]:
    """Compute pairwise TF-IDF cosine similarity matrix (0.0 to 1.0)."""
    if _HAS_SKLEARN:
        vectorizer = TfidfVectorizer(
            stop_words="english",
            ngram_range=(1, 2),
            sublinear_tf=True,
        )
        tfidf_matrix = vectorizer.fit_transform(corpus)
        return cosine_similarity(tfidf_matrix).tolist()

    n_docs = len(corpus)
    doc_term_counts = [Counter(_tokenize_ngrams(doc)) for doc in corpus]
    df: Counter[str] = Counter()
    for counts in doc_term_counts:
        for term in counts:
            df[term] += 1

    idf = {term: math.log((1.0 + n_docs) / (1.0 + freq)) + 1.0 for term, freq in df.items()}

    vectors: list[dict[str, float]] = []
    for counts in doc_term_counts:
        weighted = {
            term: (1.0 + math.log(tf)) * idf[term]
            for term, tf in counts.items()
            if tf > 0
        }
        norm = math.sqrt(sum(v * v for v in weighted.values())) or 1.0
        vectors.append({term: val / norm for term, val in weighted.items()})

    matrix = [[0.0] * n_docs for _ in range(n_docs)]
    for i in range(n_docs):
        matrix[i][i] = 1.0
        for j in range(i + 1, n_docs):
            va, vb = vectors[i], vectors[j]
            if len(va) > len(vb):
                va, vb = vb, va
            dot = sum(val * vb.get(term, 0.0) for term, val in va.items())
            matrix[i][j] = dot
            matrix[j][i] = dot
    return matrix


def compute_pairwise_similarities(
    cvs: list[dict[str, Any]],
    review_threshold: float = DEFAULT_REVIEW_THRESHOLD,
    high_risk_threshold: float = DEFAULT_HIGH_RISK_THRESHOLD,
) -> list[dict[str, Any]]:
    """Compute pairwise TF-IDF cosine similarity and duplicate signals across CVs."""
    if len(cvs) < 2:
        return []

    corpus = [cv["normalized_text"] or normalize_text(cv["raw_text"]) for cv in cvs]
    sim_matrix = _compute_tfidf_cosine_matrix(corpus)

    analyzed_at = datetime.now(timezone.utc).isoformat()
    pairs: list[dict[str, Any]] = []

    for i in range(len(cvs)):
        for j in range(i + 1, len(cvs)):
            cv_a = cvs[i]
            cv_b = cvs[j]
            raw_score = float(sim_matrix[i][j]) * 100.0
            score = round(min(max(raw_score, 0.0), 100.0), 2)

            reasons: list[str] = []
            same_hash = cv_a["file_hash"] == cv_b["file_hash"]
            if same_hash:
                score = 100.0
                reasons.append("Identical file content (SHA-256 match)")

            same_email = bool(
                cv_a.get("email") and cv_b.get("email") and cv_a["email"].lower() == cv_b["email"].lower()
            )
            if same_email:
                reasons.append(f"Matching email ({cv_a['email']})")

            phone_a = _normalize_phone_digits(cv_a.get("phone"))
            phone_b = _normalize_phone_digits(cv_b.get("phone"))
            same_phone = bool(phone_a and phone_b and phone_a == phone_b)
            if same_phone:
                reasons.append("Matching phone number")

            skills_a = set(cv_a.get("skills") or [])
            skills_b = set(cv_b.get("skills") or [])
            shared_skills = sorted(skills_a & skills_b)
            if len(shared_skills) >= 3:
                reasons.append(f"{len(shared_skills)} shared skills ({', '.join(shared_skills[:5])})")

            if score >= high_risk_threshold and not same_hash:
                reasons.append(f"Very high TF-IDF text similarity ({score:.1f}%)")
            elif score >= review_threshold and not same_hash:
                reasons.append(f"Moderate-to-high TF-IDF similarity ({score:.1f}%)")

            if same_hash or score >= high_risk_threshold or (same_email and same_phone):
                risk_level = "high"
            elif score >= review_threshold or same_email or same_phone:
                risk_level = "medium"
            else:
                risk_level = "low"

            is_flagged = risk_level in ("high", "medium")

            pairs.append(
                {
                    "cv_a_id": cv_a["id"],
                    "cv_b_id": cv_b["id"],
                    "similarity_score": score,
                    "risk_level": risk_level,
                    "is_flagged": is_flagged,
                    "match_reasons": reasons,
                    "analyzed_at": analyzed_at,
                }
            )

    pairs.sort(key=lambda p: p["similarity_score"], reverse=True)
    return pairs
