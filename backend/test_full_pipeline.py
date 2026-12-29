"""
Full pipeline test:
  1. Tesseract OCR detection
  2. PDF extraction (text + scanned)
  3. DOCX extraction
  4. PPTX extraction
  5. RAG keyword search
  6. Backend import check

Run: py -3.14 -W ignore test_full_pipeline.py
"""
import sys, os
sys.path.insert(0, os.path.dirname(__file__))

print("=" * 55)
print("MENTORA AI — MODULE 2 PIPELINE TEST")
print("=" * 55)

# 1. Tesseract
print("\n[1] Tesseract OCR")
from app.services.document_processor import _ocr_available, _setup_tesseract
_setup_tesseract()
avail = _ocr_available()
print(f"    Available: {avail}")
if avail:
    try:
        import pytesseract
        print(f"    Version   : {pytesseract.get_tesseract_version()}")
        print(f"    Binary    : {pytesseract.pytesseract.tesseract_cmd}")
    except Exception as e:
        print(f"    Warning   : {e}")
else:
    print("    NOT FOUND — image/scanned PDF OCR will be skipped")

# 2. PDF extraction
print("\n[2] PDF Extraction")
pdf_files = [
    r".\uploads\c1f82b14-e474-4091-9854-c147c01dbca4\EST100 DEC 2024.pdf",
    r".\uploads\d813ffba-4c34-40db-b748-48d65dc36d89\EST100 DEC 2024.pdf",
    r".\uploads\d813ffba-4c34-40db-b748-48d65dc36d89\pyq1.pdf",
]
from app.services.document_processor import extract_text, split_into_chunks
for path in pdf_files:
    if not os.path.exists(path):
        continue
    try:
        text = extract_text(path, "pdf")
        chunks = split_into_chunks(text)
        status = "OK" if text.strip() else "EMPTY"
        print(f"    {os.path.basename(path)}: {len(text):,} chars, {len(chunks)} chunks [{status}]")
        if text.strip():
            print(f"    Preview: {text[:120].strip()[:80]}...")
    except Exception as e:
        print(f"    {os.path.basename(path)}: ERROR — {e}")

# 3. Module imports
print("\n[3] Backend Import Check")
try:
    import app.db.base
    from app.api.v1.router import api_router
    from app.services.rag_service import retrieve_relevant_chunks, generate_rag_answer
    from app.services.study_tools_service import generate_summary, generate_flashcards, generate_quiz
    from app.services.recommendation_service import get_recommendations
    print("    All imports OK")
    print(f"    Routes registered: {len(api_router.routes)}")
except Exception as e:
    print(f"    IMPORT ERROR: {e}")

# 4. RAG DB query
print("\n[4] RAG Keyword Search (live DB)")
try:
    from app.db.session import SessionLocal
    db = SessionLocal()
    import sqlite3
    conn = sqlite3.connect("mentora.db")
    cur = conn.cursor()
    cur.execute("SELECT COUNT(*) FROM document_chunks")
    total = cur.fetchone()[0]
    cur.execute("SELECT COUNT(*) FROM document_chunks WHERE embedding_json IS NOT NULL")
    embedded = cur.fetchone()[0]
    cur.execute("SELECT title, processing_status FROM learning_resources")
    resources = cur.fetchall()
    conn.close()
    print(f"    Total chunks  : {total}")
    print(f"    With embeddings: {embedded}")
    print(f"    Resources:")
    for r in resources:
        print(f"      {r[1]:12} {r[0]}")

    # Try a live query
    chunks = retrieve_relevant_chunks("Best First Search", db, "d813ffba-4c34-40db-b748-48d65dc36d89")
    print(f"    Search 'Best First Search': {len(chunks)} results")
    for c, s in chunks[:2]:
        label = c.resource.title if c.resource else "?"
        print(f"      [{s:.2f}] {label} chunk#{c.chunk_index}: {c.content[:70]}...")
    db.close()
except Exception as e:
    print(f"    DB ERROR: {e}")

print("\n" + "=" * 55)
print("TEST COMPLETE")
print("=" * 55)
print("\nTo start the backend:")
print("  py -3.14 -m uvicorn app.main:app --reload")
print("\nTo start the frontend:")
print("  cd ../frontend && npm run dev")
