"""Text-only reading with bounded document size; no OCR or external links."""
from pathlib import Path
from pypdf import PdfReader
from docx import Document

MAX_PAGES = 150
MAX_CHARS = 120_000


def _bounded_join(parts):
    output = []
    length = 0
    for part in parts:
        length += len(part)
        if length > MAX_CHARS:
            raise ValueError("Document text exceeds the supported size.")
        output.append(part)
    return "\n".join(output)


def read_pdf(file_path):
    reader = PdfReader(file_path)
    if reader.is_encrypted or len(reader.pages) > MAX_PAGES:
        raise ValueError("Encrypted or overly long PDF is not supported.")
    return _bounded_join(page.extract_text() or "" for page in reader.pages)


def read_docx(file_path):
    document = Document(file_path)
    def parts():
        for paragraph in document.paragraphs:
            yield paragraph.text
        for table in document.tables:
            for row in table.rows:
                yield " | ".join(cell.text for cell in row.cells)
    return _bounded_join(parts())


def read_document(file_path):
    file_path = Path(file_path)
    if file_path.suffix.lower() == ".pdf":
        return read_pdf(file_path)
    if file_path.suffix.lower() == ".docx":
        return read_docx(file_path)
    raise ValueError("Unsupported file format. Use PDF or DOCX.")
