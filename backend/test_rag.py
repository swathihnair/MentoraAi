import sys, os
sys.path.insert(0, os.path.dirname(__file__))
import app.db.base  # register all models

from app.db.session import SessionLocal
from app.services.rag_service import retrieve_relevant_chunks, generate_rag_answer

db = SessionLocal()
user_id = "d813ffba-4c34-40db-b748-48d65dc36d89"

# Test 1: keyword retrieval
print("=== Test: Keyword Retrieval ===")
chunks = retrieve_relevant_chunks("Best First Search algorithm", db, user_id)
print(f"Found {len(chunks)} chunks")
for chunk, score in chunks[:3]:
    label = chunk.resource.title if chunk.resource else "?"
    print(f"  [{score:.2f}] {label} chunk#{chunk.chunk_index}: {chunk.content[:100]}")

# Test 2: full RAG answer (no API key — shows excerpts)
print("\n=== Test: Full RAG Answer ===")
result = generate_rag_answer("What is Best First Search?", db, user_id, include_web=False)
print("Answer preview:", result["answer"][:300])
print("Sources:", len(result["sources"]))

db.close()
