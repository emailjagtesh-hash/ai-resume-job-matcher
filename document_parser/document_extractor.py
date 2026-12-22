from pathlib import Path
from pypdf import PdfReader
from docx import Document
def extract_text(file_path)->str:
    path=Path(file_path)
    if not path.exists():
        raise FileNotFoundError(f"File Not Found:{file_path}")
    extension=path.suffix.lower()
    if extension==".pdf":
        reader=PdfReader(path)
        pages=[page.extract_text() or "" for page in reader.pages]
        return "\n".join(pages).strip()
    elif extension==".docx":
        doc=Document(path)
        paragraphs=[p.text for p in doc.paragraphs if p.text.strip()]
        return "\n".join(paragraphs).strip()
    elif extension==".txt":
        return path.read_text(encoding="utf-8").strip()
    else:
        raise ValueError(f"Unsupported File Type:{extension}. Use .pdf, .docx or .txt")

