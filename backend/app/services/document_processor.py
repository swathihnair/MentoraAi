"""
Document processing: extract text from PDF/DOCX/PPTX, split into chunks.
"""
import os
import re
import logging
from typing import List, Optional

logger = logging.getLogger(__name__)

CHUNK_SIZE = 800
CHUNK_OVERLAP = 150


def extract_text_from_pdf(file_path: str) -> str:
    try:
        import fitz
        doc = fitz.open(file_path)
        pages = []
        for i, page in enumerate(doc):
            text = page.get_text("text")
            if text.strip():
                pages.append(f"[Page {i+1}]\n{text}")
        doc.close()
        return "\n\n".join(pages)
    except ImportError:
        pass
    try:
        import pypdf
        reader = pypdf.PdfReader(file_path)
        pages = []
        for i, page in enumerate(reader.pages):
            text = page.extract_text() or ""
            if text.strip():
                pages.append(f"[Page {i+1}]\n{text}")
        return "\n\n".join(pages)
    except Exception as e:
        raise RuntimeError(f"Could not extract PDF text: {e}")


def extract_text_from_docx(file_path: str) -> str:
    try:
        from docx import Document
        doc = Document(file_path)
        return "\n\n".join(p.text for p in doc.paragraphs if p.text.strip())
    except ImportError:
        raise RuntimeError("python-docx not installed: pip install python-docx")


def extract_text_from_pptx(file_path: str) -> str:
    try:
        from pptx import Presentation
        prs = Presentation(file_path)
        slides = []
        for i, slide in enumerate(prs.slides, 1):
            texts = [shape.text.strip() for shape in slide.shapes if hasattr(shape, "text") and shape.text.strip()]
            if texts:
                slides.append(f"[Slide {i}]\n" + "\n".join(texts))
        return "\n\n".join(slides)
    except ImportError:
        raise RuntimeError("python-pptx not installed: pip install python-pptx")


def extract_text(file_path: str, resource_type: str) -> str:
    rtype = resource_type.lower()
    if rtype == "pdf":
        return extract_text_from_pdf(file_path)
    elif rtype == "docx":
        return extract_text_from_docx(file_path)
    elif rtype == "pptx":
        return extract_text_from_pptx(file_path)
    else:
        with open(file_path, "r", encoding="utf-8", errors="ignore") as f:
            return f.read()


def split_into_chunks(text: str, chunk_size: int = CHUNK_SIZE, overlap: int = CHUNK_OVERLAP) -> List[str]:
    text = re.sub(r'\n{3,}', '\n\n', text)
    text = re.sub(r' {2,}', ' ', text)

    if len(text) <= chunk_size:
        return [text.strip()] if text.strip() else []

    chunks = []
    start = 0
    while start < len(text):
        end = start + chunk_size
        if end >= len(text):
            chunk = text[start:].strip()
            if chunk:
                chunks.append(chunk)
            break

        split_pos = -1
        for punct in ['. ', '! ', '? ', '\n\n', '\n']:
            pos = text.rfind(punct, start + chunk_size // 2, end)
            if pos != -1:
                split_pos = pos + len(punct)
                break

        if split_pos == -1:
            pos = text.rfind(' ', start + chunk_size // 2, end)
            split_pos = pos + 1 if pos != -1 else end

        chunk = text[start:split_pos].strip()
        if chunk:
            chunks.append(chunk)

        start = split_pos - overlap
        if start <= 0 and chunks:
            break

    return chunks


def parse_page_number(chunk: str) -> Optional[int]:
    match = re.search(r'\[(?:Page|Slide) (\d+)\]', chunk)
    return int(match.group(1)) if match else None
