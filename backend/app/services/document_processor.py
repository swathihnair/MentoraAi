"""
Document processor — extracts text from:
  - PDF  : text-based (pymupdf) + scanned/image pages (Tesseract OCR)
  - DOCX : paragraphs + tables + embedded images (OCR)
  - PPTX : slide text + notes + embedded images (OCR)
  - Images: PNG / JPG / JPEG / BMP / TIFF / WEBP (OCR)
"""
import os
import re
import io
import logging
from typing import List, Optional

logger = logging.getLogger(__name__)

CHUNK_SIZE = 800
CHUNK_OVERLAP = 150

# ---------------------------------------------------------------------------
# Tesseract setup — auto-detect install path on Windows
# ---------------------------------------------------------------------------

def _setup_tesseract():
    """Point pytesseract at the Tesseract binary (Windows paths)."""
    try:
        import pytesseract
        # Check if already works
        pytesseract.get_tesseract_version()
        return True
    except Exception:
        pass

    # Common Windows install paths
    candidates = [
        r"C:\Program Files\Tesseract-OCR\tesseract.exe",
        r"C:\Program Files (x86)\Tesseract-OCR\tesseract.exe",
        r"C:\Users\Karthik\AppData\Local\Tesseract-OCR\tesseract.exe",
        r"C:\tools\tesseract\tesseract.exe",
        r"C:\ProgramData\chocolatey\bin\tesseract.exe",
    ]
    try:
        import pytesseract
        for path in candidates:
            if os.path.exists(path):
                pytesseract.pytesseract.tesseract_cmd = path
                try:
                    pytesseract.get_tesseract_version()
                    logger.info(f"Tesseract found at {path}")
                    return True
                except Exception:
                    continue
    except ImportError:
        pass
    return False


_TESSERACT_AVAILABLE = None   # None = not yet checked


def _ocr_available() -> bool:
    global _TESSERACT_AVAILABLE
    if _TESSERACT_AVAILABLE is None:
        _TESSERACT_AVAILABLE = _setup_tesseract()
    return _TESSERACT_AVAILABLE


def _ocr_image(img) -> str:
    """Run OCR on a PIL Image. Returns extracted text or empty string."""
    if not _ocr_available():
        return ""
    try:
        import pytesseract
        text = pytesseract.image_to_string(img, lang="eng")
        return text.strip()
    except Exception as e:
        logger.warning(f"OCR failed: {e}")
        return ""


def _ocr_image_bytes(img_bytes: bytes) -> str:
    """Run OCR on raw image bytes."""
    try:
        from PIL import Image
        img = Image.open(io.BytesIO(img_bytes))
        return _ocr_image(img)
    except Exception as e:
        logger.warning(f"OCR image bytes failed: {e}")
        return ""


# ---------------------------------------------------------------------------
# PDF extraction
# ---------------------------------------------------------------------------

def extract_text_from_pdf(file_path: str) -> str:
    """
    Extract text from PDF.
    - Text pages: direct extraction via pymupdf (fast, accurate)
    - Image-only pages: render to image → OCR (Tesseract)
    - Mixed: combines both per page
    """
    pages = []
    try:
        import pymupdf

        doc = pymupdf.open(file_path)
        for i, page in enumerate(doc):
            page_num = i + 1

            # 1. Try direct text extraction
            text = page.get_text("text").strip()

            # 2. If page has little/no text, try OCR on rendered image
            if len(text) < 30 and _ocr_available():
                try:
                    # Render page at 2x resolution for better OCR
                    mat = pymupdf.Matrix(2, 2)
                    pix = page.get_pixmap(matrix=mat, colorspace=pymupdf.csRGB)
                    img_bytes = pix.tobytes("png")
                    ocr_text = _ocr_image_bytes(img_bytes)
                    if ocr_text:
                        text = ocr_text
                        logger.info(f"OCR used on page {page_num}")
                except Exception as e:
                    logger.warning(f"Page {page_num} render/OCR failed: {e}")

            if text:
                pages.append(f"[Page {page_num}]\n{text}")

        doc.close()
        if pages:
            return "\n\n".join(pages)

    except ImportError:
        logger.warning("pymupdf not available, falling back to pypdf")
    except Exception as e:
        logger.warning(f"pymupdf extraction failed: {e}")

    # Fallback: pypdf (text only)
    try:
        import pypdf
        reader = pypdf.PdfReader(file_path)
        pages = []
        for i, page in enumerate(reader.pages):
            text = (page.extract_text() or "").strip()
            if text:
                pages.append(f"[Page {i+1}]\n{text}")
        if pages:
            return "\n\n".join(pages)
    except Exception as e:
        logger.warning(f"pypdf failed: {e}")

    raise RuntimeError(
        "Could not extract text from PDF. "
        "If this is a scanned document, Tesseract OCR must be installed: "
        "https://github.com/UB-Mannheim/tesseract/wiki"
    )


# ---------------------------------------------------------------------------
# DOCX extraction
# ---------------------------------------------------------------------------

def extract_text_from_docx(file_path: str) -> str:
    """
    Extract text from DOCX:
    - All paragraphs
    - Table cells
    - Embedded images (OCR if Tesseract available)
    """
    try:
        from docx import Document
        from docx.oxml.ns import qn

        doc = Document(file_path)
        parts = []

        # Paragraphs
        for para in doc.paragraphs:
            if para.text.strip():
                parts.append(para.text.strip())

        # Tables
        for table in doc.tables:
            for row in table.rows:
                row_text = " | ".join(
                    cell.text.strip() for cell in row.cells if cell.text.strip()
                )
                if row_text:
                    parts.append(row_text)

        # Embedded images via OCR
        if _ocr_available():
            for rel in doc.part.rels.values():
                if "image" in rel.reltype:
                    try:
                        img_bytes = rel.target_part.blob
                        ocr_text = _ocr_image_bytes(img_bytes)
                        if ocr_text and len(ocr_text) > 20:
                            parts.append(f"[Image text]\n{ocr_text}")
                    except Exception:
                        pass

        if not parts:
            raise RuntimeError("No text found in DOCX")
        return "\n\n".join(parts)

    except ImportError:
        raise RuntimeError("python-docx not installed: pip install python-docx")


# ---------------------------------------------------------------------------
# PPTX extraction
# ---------------------------------------------------------------------------

def extract_text_from_pptx(file_path: str) -> str:
    """
    Extract text from PPTX:
    - All text shapes (titles, content, text boxes)
    - Speaker notes
    - Embedded images (OCR if Tesseract available)
    """
    try:
        from pptx import Presentation
        from pptx.util import Inches

        prs = Presentation(file_path)
        slides = []

        for i, slide in enumerate(prs.slides, 1):
            slide_parts = []

            # Text from all shapes
            for shape in slide.shapes:
                # Text frames
                if shape.has_text_frame:
                    for para in shape.text_frame.paragraphs:
                        text = para.text.strip()
                        if text:
                            slide_parts.append(text)

                # Tables inside shapes
                if shape.has_table:
                    for row in shape.table.rows:
                        row_text = " | ".join(
                            cell.text.strip() for cell in row.cells if cell.text.strip()
                        )
                        if row_text:
                            slide_parts.append(row_text)

                # Embedded images — OCR
                if _ocr_available():
                    if shape.shape_type == 13:  # MSO_SHAPE_TYPE.PICTURE
                        try:
                            img_bytes = shape.image.blob
                            ocr_text = _ocr_image_bytes(img_bytes)
                            if ocr_text and len(ocr_text) > 15:
                                slide_parts.append(f"[Image: {ocr_text}]")
                        except Exception:
                            pass

            # Speaker notes
            if slide.has_notes_slide:
                notes_text = slide.notes_slide.notes_text_frame.text.strip()
                if notes_text:
                    slide_parts.append(f"[Notes: {notes_text}]")

            if slide_parts:
                slides.append(f"[Slide {i}]\n" + "\n".join(slide_parts))

        if not slides:
            raise RuntimeError("No text found in PPTX")
        return "\n\n".join(slides)

    except ImportError:
        raise RuntimeError("python-pptx not installed: pip install python-pptx")


# ---------------------------------------------------------------------------
# Image extraction (standalone image files)
# ---------------------------------------------------------------------------

def extract_text_from_image(file_path: str) -> str:
    """Extract searchable text from an image; images without OCR remain viewable."""
    try:
        from PIL import Image
        img = Image.open(file_path)
        # Convert to RGB if needed
        if img.mode not in ("RGB", "L"):
            img = img.convert("RGB")
        if not _ocr_available():
            logger.info("OCR is unavailable; image will be stored as a visual-only resource.")
            return ""
        text = _ocr_image(img)
        if not text:
            logger.info("No readable text detected; image will be stored as a visual-only resource.")
            return ""
        return f"[Image: {os.path.basename(file_path)}]\n{text}"
    except RuntimeError:
        raise
    except Exception as e:
        raise RuntimeError(f"Image OCR failed: {e}")


# ---------------------------------------------------------------------------
# Main dispatcher
# ---------------------------------------------------------------------------

IMAGE_TYPES = {"png", "jpg", "jpeg", "bmp", "tiff", "tif", "webp", "gif"}

def extract_text(file_path: str, resource_type: str) -> str:
    rtype = resource_type.lower().lstrip(".")
    if rtype == "pdf":
        return extract_text_from_pdf(file_path)
    elif rtype == "docx":
        return extract_text_from_docx(file_path)
    elif rtype == "pptx":
        return extract_text_from_pptx(file_path)
    elif rtype in IMAGE_TYPES:
        return extract_text_from_image(file_path)
    else:
        # Plain text fallback
        try:
            with open(file_path, "r", encoding="utf-8", errors="ignore") as f:
                return f.read()
        except Exception as e:
            raise RuntimeError(f"Cannot read file: {e}")


# ---------------------------------------------------------------------------
# Chunking
# ---------------------------------------------------------------------------

def split_into_chunks(
    text: str,
    chunk_size: int = CHUNK_SIZE,
    overlap: int = CHUNK_OVERLAP,
) -> List[str]:
    # Normalize whitespace
    text = re.sub(r'\n{3,}', '\n\n', text)
    text = re.sub(r' {2,}', ' ', text)
    text = text.strip()

    if not text:
        return []

    if len(text) <= chunk_size:
        return [text]

    chunks = []
    start = 0
    while start < len(text):
        end = start + chunk_size
        if end >= len(text):
            chunk = text[start:].strip()
            if chunk:
                chunks.append(chunk)
            break

        # Find a good split point (sentence boundary preferred)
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

        start = max(split_pos - overlap, start + 1)

    return chunks


def parse_page_number(chunk: str) -> Optional[int]:
    match = re.search(r'\[(?:Page|Slide|Image) (\d+)\]', chunk)
    return int(match.group(1)) if match else None
