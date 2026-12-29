import sys, os, logging
sys.path.insert(0, os.path.dirname(__file__))
logging.disable(logging.CRITICAL)  # suppress SQLAlchemy noise
import app.db.base

import sqlite3
from app.db.session import SessionLocal
from app.services.rag_service import retrieve_relevant_chunks, generate_rag_answer

conn = sqlite3.connect("mentora.db")
cur = conn.cursor()
cur.execute("""
    SELECT DISTINCT u.email, lr.user_id FROM learning_resources lr
    JOIN users u ON u.id = lr.user_id WHERE lr.processing_status='completed' LIMIT 1
""")
row = cur.fetchone()
cur.execute("SELECT COUNT(*) FROM document_chunks")
total = cur.fetchone()[0]
cur.execute("SELECT lr.title, lr.resource_type, lr.processing_status, COUNT(dc.id) FROM learning_resources lr LEFT JOIN document_chunks dc ON dc.resource_id=lr.id GROUP BY lr.id")
resources = cur.fetchall()
conn.close()

email, user_id = row
print(f"User  : {email}")
print(f"Chunks: {total} total in SQLite DB")
print(f"\nResources:")
for r in resources:
    print(f"  [{r[2]:12}] {r[1]:5} | {r[3]} chunks | {r[0]}")

db = SessionLocal()
print("\nSearch results:")
for q in ["artificial intelligence", "Best First Search", "decision tree", "Modus Ponens", "CST401"]:
    chunks = retrieve_relevant_chunks(q, db, user_id, top_k=1)
    if chunks:
        c, s = chunks[0]
        label = c.resource.title if c.resource else "?"
        print(f"  [{s:.2f}] '{q}' -> '{label}' chunk#{c.chunk_index}")
    else:
        print(f"  [----] '{q}' -> no results (not in these documents)")

result = generate_rag_answer("Explain Best First Search", db, user_id, include_web=False)
print(f"\nRAG answer sources: {len(result['sources'])} document passages found")
print(f"Context used: {result['context_used']}")
print(f"\nAnswer preview:")
print(result["answer"][:600])
db.close()
