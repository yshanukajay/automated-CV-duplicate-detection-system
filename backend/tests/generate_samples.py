"""Generate synthetic sample PDF and DOCX CVs for testing and demos."""

import html
import zipfile
from pathlib import Path
from reportlab.lib.pagesizes import LETTER
from reportlab.pdfgen import canvas

try:
    from docx import Document
except ImportError:
    Document = None


def write_pdf(path: Path, lines: list[str]) -> None:
    c = canvas.Canvas(str(path), pagesize=LETTER)
    y = 750
    for line in lines:
        c.drawString(50, y, line)
        y -= 18
        if y < 50:
            c.showPage()
            y = 750
    c.save()


def write_docx(path: Path, lines: list[str]) -> None:
    if Document is not None:
        doc = Document()
        for line in lines:
            doc.add_paragraph(line)
        doc.save(str(path))
        return

    paragraphs_xml = "".join(
        f"<w:p><w:r><w:t>{html.escape(line)}</w:t></w:r></w:p>" for line in lines
    )
    document_xml = (
        '<?xml version="1.0" encoding="UTF-8" standalone="yes"?>'
        '<w:document xmlns:w="http://schemas.openxmlformats.org/wordprocessingml/2006/main">'
        f"<w:body>{paragraphs_xml}</w:body></w:document>"
    )
    content_types = (
        '<?xml version="1.0" encoding="UTF-8" standalone="yes"?>'
        '<Types xmlns="http://schemas.openxmlformats.org/package/2006/content-types">'
        '<Default Extension="rels" ContentType="application/vnd.openxmlformats-package.relationships+xml"/>'
        '<Default Extension="xml" ContentType="application/xml"/>'
        '<Override PartName="/word/document.xml" '
        'ContentType="application/vnd.openxmlformats-officedocument.wordprocessingml.document.main+xml"/>'
        "</Types>"
    )
    rels_xml = (
        '<?xml version="1.0" encoding="UTF-8" standalone="yes"?>'
        '<Relationships xmlns="http://schemas.openxmlformats.org/package/2006/relationships">'
        '<Relationship Id="rId1" '
        'Type="http://schemas.openxmlformats.org/officeDocument/2006/relationships/officeDocument" '
        'Target="word/document.xml"/>'
        "</Relationships>"
    )
    with zipfile.ZipFile(path, "w", zipfile.ZIP_DEFLATED) as zf:
        zf.writestr("[Content_Types].xml", content_types)
        zf.writestr("_rels/.rels", rels_xml)
        zf.writestr("word/document.xml", document_xml)


def generate_all(output_dir: Path) -> None:
    output_dir.mkdir(parents=True, exist_ok=True)

    john_original = [
        "John Doe",
        "Email: john.doe@example.com | Phone: +1-555-234-5678",
        "LinkedIn: https://linkedin.com/in/johndoe-dev",
        "SUMMARY",
        "Senior Python Backend Engineer with 6 years of experience building scalable REST APIs",
        "with FastAPI, Django, PostgreSQL, Docker, and AWS.",
        "EXPERIENCE",
        "Lead Backend Developer at TechCorp (2021 - 2025)",
        "- Designed microservices using Python, FastAPI, Redis, and Kubernetes.",
        "- Built automated NLP pipelines using scikit-learn and pandas.",
        "SKILLS",
        "Python, FastAPI, Django, SQL, PostgreSQL, Docker, Kubernetes, AWS, Git, NLP, scikit-learn",
    ]

    john_updated = [
        "John Doe",
        "Contact: john.doe@example.com | Tel: +1 (555) 234-5678",
        "GitHub: https://github.com/johndoe",
        "PROFILE",
        "Experienced Python Backend Engineer with 6+ years building high-throughput REST APIs",
        "using FastAPI, Django, PostgreSQL, Docker, and AWS cloud infrastructure.",
        "WORK HISTORY",
        "Lead Backend Developer, TechCorp (2021 - Present)",
        "- Architected microservices in Python, FastAPI, Redis, and Kubernetes.",
        "- Implemented NLP text matching workflows with scikit-learn and pandas.",
        "TECHNICAL SKILLS",
        "Python, FastAPI, Django, SQL, PostgreSQL, Docker, Kubernetes, AWS, Git, NLP, scikit-learn, CI/CD",
    ]

    jane_ml = [
        "Jane Smith",
        "jane.smith@mlstudio.io | +1-555-987-6543",
        "SUMMARY",
        "Machine Learning Engineer specializing in deep learning, computer vision, and PyTorch.",
        "EXPERIENCE",
        "ML Engineer at VisionAI (2020 - 2025)",
        "- Trained object detection models with PyTorch and TensorFlow.",
        "- Deployed inference pipelines on GCP.",
        "SKILLS",
        "Python, PyTorch, TensorFlow, Machine Learning, Deep Learning, GCP, Docker, SQL",
    ]

    michael_frontend = [
        "Michael Chen",
        "michael.chen@webcraft.dev | +1-555-444-3322",
        "SUMMARY",
        "Frontend UI/UX Developer focused on accessible React, TypeScript, and CSS design systems.",
        "EXPERIENCE",
        "Frontend Engineer at PixelWorks (2022 - 2025)",
        "- Built responsive dashboards in React, TypeScript, Next.js, and Tailwind CSS.",
        "- Integrated GraphQL and REST APIs for enterprise analytics.",
        "SKILLS",
        "JavaScript, TypeScript, React, Next.js, HTML, CSS, Tailwind, GraphQL, Git",
    ]

    write_pdf(output_dir / "john_doe_original.pdf", john_original)
    write_pdf(output_dir / "john_doe_copy.pdf", john_original)
    write_docx(output_dir / "john_doe_updated.docx", john_updated)
    write_pdf(output_dir / "jane_smith_ml.pdf", jane_ml)
    write_docx(output_dir / "michael_chen_frontend.docx", michael_frontend)


if __name__ == "__main__":
    root = Path(__file__).resolve().parents[2]
    generate_all(root / "sample_cvs")
    print("Sample CVs generated.")
