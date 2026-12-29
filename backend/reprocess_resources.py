"""
Run this script to re-process all stuck/empty resources.
Usage:  py -3.14 reprocess_resources.py
"""
import sys, os
sys.path.insert(0, os.path.dirname(__file__))

# Must import all models before using relationships
import app.db.base  # noqa: registers all models

from app.db.session import SessionLocal
from app.models.learning_resource import LearningResource, DocumentChunk
from app.services.document_processor import extract_text, split_into_chunks, parse_page_number
from app.services.rag_service import embed_chunks

db = SessionLocal()

resources = db.query(LearningResource).all()
print(f"Found {len(resources)} resource(s) to process.\n")

for resource in resources:
    print(f"[{resource.processing_status.upper()}] {resource.title}")

    # Check file exists
    if not resource.file_path or not os.path.exists(resource.file_path):
        print(f"  ✗ File not found: {resource.file_path}")
        continue

    # Check if already has chunks
    existing = db.query(DocumentChunk).filter(
        DocumentChunk.resource_id == resource.id
    ).count()
    if existing > 0 and resource.processing_status == "completed":
        print(f"  ✓ Already has {existing} chunks — skipping")
        continue

    try:
        # Clear any partial chunks
        db.query(DocumentChunk).filter(
            DocumentChunk.resource_id == resource.id
        ).delete()
        db.commit()

        resource.processing_status = "processing"
        db.commit()

        # Extract text
        text = extract_text(resource.file_path, resource.resource_type)
        resource.content = text
        print(f"  Extracted {len(text):,} characters")

        # Split into chunks
        chunks_text = split_into_chunks(text)
        print(f"  Split into {len(chunks_text)} chunks")

        # Create chunk objects
        chunk_objs = []
        for idx, chunk_text in enumerate(chunks_text):
            chunk = DocumentChunk(
                resource_id=resource.id,
                chunk_index=idx,
                content=chunk_text,
                page_number=parse_page_number(chunk_text),
            )
            db.add(chunk)
            chunk_objs.append(chunk)
        db.flush()

        # Embed
        embed_chunks(chunk_objs)
        embedded_count = sum(1 for c in chunk_objs if c.embedding_json)
        print(f"  Embedded: {embedded_count}/{len(chunk_objs)} chunks")
        if embedded_count == 0:
            print("  ⚠ No embeddings — keyword search will be used (works without API key)")

        resource.processing_status = "completed"
        resource.error_message = None
        db.commit()
        print(f"  DONE!\n")

    except Exception as e:
        print(f"  ERROR: {e}\n")
        resource.processing_status = "failed"
        resource.error_message = str(e)
        db.commit()

db.close()
print("All resources processed.")
print("\nRAG search will now use keyword matching (no API key needed).")
print("Add GROQ_API_KEY to .env for AI-generated answers on top of the results.")
