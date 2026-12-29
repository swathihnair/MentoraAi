import sys, os, logging
logging.disable(logging.CRITICAL)
sys.path.insert(0, os.path.dirname(__file__))
import app.db.base

from app.db.session import SessionLocal
from app.services.rag_service import retrieve_relevant_chunks, generate_rag_answer

db = SessionLocal()
user_id = "d813ffba-4c34-40db-b748-48d65dc36d89"

print("=== BM25 Retrieval ===")
chunks = retrieve_relevant_chunks("Best First Search algorithm", db, user_id)
print(f"Found {len(chunks)} chunks")
for chunk, score in chunks[:3]:
    label = chunk.resource.title if chunk.resource else "?"
    print(f"  [{score:.3f}] {label} chunk#{chunk.chunk_index}: {chunk.content[:80]!r}")

print("\n=== Full RAG Answer ===")
result = generate_rag_answer("What is Best First Search?", db, user_id, include_web=False)
print("context_used:", result["context_used"])
print("sources:", len(result["sources"]))
print("answer:", result["answer"][:300])

db.close()
