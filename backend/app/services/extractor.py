"""Text extraction services for PDF and DOCX CV files."""

import xml.etree.ElementTree as ET
import zipfile
from pathlib import Path
from pypdf import PdfReader

try:
    import pdfplumber
except ImportError:  # pragma: no cover - optional layout-heavy PDF fallback
    pdfplumber = None

try:
    from docx import Document
except ImportError:  # pragma: no cover - stdlib XML fallback when python-docx is absent
    Document = None

WORD_NS = "{http://schemas.openxmlformats.org/wordprocessingml/2006/main}"


def extract_text_from_pdf(file_path: Path) -> str:
    """Extract text from a PDF using pypdf, falling back to pdfplumber if available."""
    pages_text: list[str] = []
    reader = PdfReader(str(file_path))
    for page in reader.pages:
        text = page.extract_text() or ""
        if text.strip():
            pages_text.append(text.strip())

    combined = "\n".join(pages_text).strip()
    if len(combined) >= 40 or pdfplumber is None:
        return combined

    plumber_pages: list[str] = []
    with pdfplumber.open(str(file_path)) as pdf:
        for page in pdf.pages:
            text = page.extract_text() or ""
            if text.strip():
                plumber_pages.append(text.strip())

    plumber_combined = "\n".join(plumber_pages).strip()
    return plumber_combined if len(plumber_combined) > len(combined) else combined


def extract_text_from_docx(file_path: Path) -> str:
    """Extract text from paragraphs and tables in a DOCX file."""
    if Document is not None:
        doc = Document(str(file_path))
        parts: list[str] = []

        for para in doc.paragraphs:
            text = para.text.strip()
            if text:
                parts.append(text)

        for table in doc.tables:
            for row in table.rows:
                row_cells = [cell.text.strip() for cell in row.cells if cell.text.strip()]
                if row_cells:
                    parts.append(" | ".join(dict.fromkeys(row_cells)))

        return "\n".join(parts).strip()

    # Stdlib ZIP + XML fallback for DOCX
    with zipfile.ZipFile(file_path, "r") as zf:
        xml_bytes = zf.read("word/document.xml")

    root = ET.fromstring(xml_bytes)
    paragraphs: list[str] = []
    for p in root.iter(f"{WORD_NS}p"):
        texts = [t.text for t in p.iter(f"{WORD_NS}t") if t.text]
        line = "".join(texts).strip()
        if line:
            paragraphs.append(line)
    return "\n".join(paragraphs).strip()


def extract_text(file_path: Path) -> str:
    """Extract raw text from a supported CV file (.pdf or .docx)."""
    suffix = file_path.suffix.lower()
    if suffix == ".pdf":
        text = extract_text_from_pdf(file_path)
    elif suffix == ".docx":
        text = extract_text_from_docx(file_path)
    else:
        raise ValueError(f"Unsupported file extension: {suffix}")

    if not text or not text.strip():
        raise ValueError("No readable text could be extracted from the CV.")

    return text
