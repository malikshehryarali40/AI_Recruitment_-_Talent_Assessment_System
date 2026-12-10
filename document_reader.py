from pathlib import Path
from pypdf import PdfReader
from docx import Document


def read_pdf(file_path):
    """Extract text from a PDF file."""

    reader = PdfReader(file_path)
    text = ""

    for page in reader.pages:
        text += page.extract_text() or ""

    return text


def read_docx(file_path):
    """Extract text from a DOCX file."""

    document = Document(file_path)

    text = "\n".join(
        paragraph.text for paragraph in document.paragraphs
    )

    return text


def read_document(file_path):
    """Read supported PDF or DOCX documents."""

    file_path = Path(file_path)

    if file_path.suffix.lower() == ".pdf":
        return read_pdf(file_path)

    elif file_path.suffix.lower() == ".docx":
        return read_docx(file_path)

    else:
        raise ValueError("Unsupported file format. Use PDF or DOCX.")