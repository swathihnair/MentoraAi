import sys, os, logging
logging.disable(logging.CRITICAL)
sys.path.insert(0, os.path.dirname(__file__))
import app.db.base

from app.db.session import SessionLocal
from app.services.rag_service import retrieve_relevant_chunks

db = SessionLocal()
user_id = "d813ffba-4c34-40db-b748-48d65dc36d89"

chunks = retrieve_relevant_chunks("Best First Search algorithm", db, user_id, top_k=3)
for chunk, score in chunks:
    print(f"\n--- chunk#{chunk.chunk_index} score={score:.3f} ---")
    print(chunk.content[:500])
    print("...")

db.close()
