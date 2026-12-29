"""Unit tests for candidate info parser and TF-IDF similarity engine."""

from app.services.parser import parse_candidate_info
from app.services.similarity import compute_pairwise_similarities, normalize_text


def test_parse_candidate_info_extracts_fields():
    text = """
    Alice Johnson
    alice.johnson@example.com | +1 555-321-7890
    https://linkedin.com/in/alicejohnson
    Skills: Python, FastAPI, React, SQL, Docker
    """
    info = parse_candidate_info(text, "alice_cv.pdf")
    assert info["candidate_name"] == "Alice Johnson"
    assert info["email"] == "alice.johnson@example.com"
    assert info["phone"] == "+1 555-321-7890"
    assert "https://linkedin.com/in/alicejohnson" in info["links"]
    assert set(["python", "fastapi", "react", "sql", "docker"]).issubset(set(info["skills"]))
    assert info["word_count"] > 5


def test_similarity_flags_duplicates_and_separates_unique():
    cv_a_text = (
        "John Doe python fastapi postgresql docker kubernetes aws rest api "
        "machine learning scikit-learn backend engineer 6 years experience"
    )
    cv_b_text = (
        "John Doe python fastapi postgresql docker kubernetes aws rest api "
        "machine learning scikit-learn backend developer 6 years experience"
    )
    cv_c_text = (
        "Michael Chen react typescript next.js tailwind css graphql frontend "
        "ui ux designer responsive web applications"
    )

    cvs = [
        {
            "id": 1,
            "file_hash": "hash_a",
            "raw_text": cv_a_text,
            "normalized_text": normalize_text(cv_a_text),
            "email": "john@example.com",
            "phone": "555-111-2222",
            "skills": ["python", "fastapi", "docker", "aws"],
        },
        {
            "id": 2,
            "file_hash": "hash_b",
            "raw_text": cv_b_text,
            "normalized_text": normalize_text(cv_b_text),
            "email": "john@example.com",
            "phone": "555-111-2222",
            "skills": ["python", "fastapi", "docker", "aws"],
        },
        {
            "id": 3,
            "file_hash": "hash_c",
            "raw_text": cv_c_text,
            "normalized_text": normalize_text(cv_c_text),
            "email": "michael@example.com",
            "phone": "555-999-0000",
            "skills": ["react", "typescript", "css"],
        },
    ]

    pairs = compute_pairwise_similarities(cvs, review_threshold=65.0, high_risk_threshold=85.0)
    assert len(pairs) == 3

    top_pair = pairs[0]
    assert {top_pair["cv_a_id"], top_pair["cv_b_id"]} == {1, 2}
    assert top_pair["similarity_score"] >= 75.0
    assert top_pair["risk_level"] == "high"
    assert top_pair["is_flagged"] is True

    lowest_pair = pairs[-1]
    assert lowest_pair["similarity_score"] < 30.0
    assert lowest_pair["is_flagged"] is False
