"""Candidate metadata and skill extraction from CV text."""

import re
from pathlib import Path
from typing import Optional

EMAIL_REGEX = re.compile(r"[a-zA-Z0-9._%+-]+@[a-zA-Z0-9.-]+\.[a-zA-Z]{2,}")
PHONE_REGEX = re.compile(
    r"(?<!\d)(?:\+?\d{1,3}[\s.-]?)?(?:\(?\d{2,4}\)?[\s.-]?)?\d{3,4}[\s.-]?\d{3,4}(?!\d)"
)
URL_REGEX = re.compile(
    r"https?://[^\s,;)\]>]+|(?:www\.)?(?:linkedin\.com/in|github\.com)/[^\s,;)\]>]+",
    re.IGNORECASE,
)

HEADER_NOISE = {
    "curriculum vitae",
    "resume",
    "cv",
    "profile",
    "personal details",
    "contact",
    "contact information",
    "summary",
}

KNOWN_SKILLS = [
    "python", "java", "javascript", "typescript", "c++", "c#", "go", "rust", "php", "ruby",
    "sql", "postgresql", "mysql", "mongodb", "redis", "sqlite",
    "react", "angular", "vue", "next.js", "node.js", "express", "fastapi", "django", "flask",
    "spring boot", "html", "css", "tailwind",
    "machine learning", "deep learning", "nlp", "natural language processing", "scikit-learn",
    "tensorflow", "pytorch", "pandas", "numpy", "data science", "data analysis",
    "aws", "azure", "gcp", "docker", "kubernetes", "ci/cd", "git", "linux",
    "rest api", "graphql", "microservices", "agile", "scrum", "project management",
    "excel", "power bi", "tableau", "communication", "leadership",
]


def extract_email(text: str) -> Optional[str]:
    match = EMAIL_REGEX.search(text)
    return match.group(0).lower() if match else None


def extract_phone(text: str) -> Optional[str]:
    for match in PHONE_REGEX.finditer(text):
        digits = re.sub(r"\D", "", match.group(0))
        # Filter out short numbers or year ranges (e.g. 2020-2024)
        if 7 <= len(digits) <= 15:
            return match.group(0).strip()
    return None


def extract_links(text: str) -> list[str]:
    matches = URL_REGEX.findall(text)
    cleaned = []
    seen = set()
    for url in matches:
        normalized = url.rstrip(".").lower()
        if normalized not in seen:
            seen.add(normalized)
            cleaned.append(url.rstrip("."))
    return cleaned


def extract_candidate_name(raw_text: str, filename: str = "") -> Optional[str]:
    """Heuristically extract candidate name from the top lines of the CV."""
    lines = [line.strip() for line in raw_text.splitlines() if line.strip()]
    for line in lines[:8]:
        lower = line.lower()
        if lower in HEADER_NOISE:
            continue
        if EMAIL_REGEX.search(line) or URL_REGEX.search(line):
            continue
        if any(char.isdigit() for char in line):
            continue
        # Remove common prefixes like "Name:"
        cleaned = re.sub(r"^(name\s*:\s*)", "", line, flags=re.IGNORECASE).strip()
        words = cleaned.split()
        if 2 <= len(words) <= 4 and all(len(w) >= 2 for w in words):
            return cleaned.title() if cleaned.isupper() or cleaned.islower() else cleaned

    if filename:
        stem = Path(filename).stem
        stem = re.sub(r"[_-]+", " ", stem)
        stem = re.sub(r"\b(cv|resume|final|updated|v\d+)\b", "", stem, flags=re.IGNORECASE).strip()
        if stem:
            return stem.title()
    return None


def extract_skills(text: str) -> list[str]:
    lower_text = text.lower()
    found: list[str] = []
    for skill in KNOWN_SKILLS:
        pattern = r"(?<!\w)" + re.escape(skill) + r"(?!\w)"
        if re.search(pattern, lower_text):
            found.append(skill)
    return found


def parse_candidate_info(raw_text: str, filename: str = "") -> dict:
    """Parse structured candidate metadata from raw CV text."""
    words = re.findall(r"\b\w+\b", raw_text)
    return {
        "candidate_name": extract_candidate_name(raw_text, filename),
        "email": extract_email(raw_text),
        "phone": extract_phone(raw_text),
        "links": extract_links(raw_text),
        "skills": extract_skills(raw_text),
        "word_count": len(words),
    }
