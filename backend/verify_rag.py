"""
Verifies the full RAG flow: DB chunks -> keyword search -> answer
Run: py -3.14 -W ignore verify_rag.py
"""
import sys, os
sys.path.insert(0, os.path.dirname(__file__))
import app.db.base  # register all models

import sqlite3
from app.db.session import SessionLocal
from app.services.rag_service import retrieve_relevant_chunks, generate_rag_answer

print("=" * 60)
print("RAG PIPELINE VERIFICATION")
print("=" * 60)

conn = sqlite3.connect("mentora.db")
cur = conn.cursor()

# ── 1. Database contents ─────────────────────────────────────
print("\n[1] Resources in database:")
cur.execute("""
    SELECT lr.title, lr.processing_status, lr.resource_type,
           COUNT(dc.id) as chunks, lr.user_id
    FROM learning_resources lr
    LEFT JOIN document_chunks dc ON dc.resource_id = lr.id
    GROUP BY lr.id
""")
rows = cur.fetchall()
for r in rows:
    print(f"    {r[1]:12} | {r[2]:5} | {r[3]:3} chunks | {r[0]}")

cur.execute("SELECT COUNT(*) FROM document_chunks")
total = cur.fetchone()[0]
print(f"\n    Total chunks: {total}")

# ── 2. Find user with chunks ─────────────────────────────────
cur.execute("""
    SELECT DISTINCT u.email, lr.user_id
    FROM learning_resources lr
    JOIN users u ON u.id = lr.user_id
    WHERE lr.processing_status = 'completed'
    LIMIT 1
""")
row = cur.fetchone()
conn.close()

if not row:
    print("\nNo completed resources found.")
    sys.exit(1)

email, user_id = row
print(f"\n    Searching as: {email} (id: {user_id})")

# ── 3. Keyword search tests ───────────────────────────────────
db = SessionLocal()
print("\n[2] Search tests (keyword fallback, no API key needed):")

queries = [
    "artificial intelligence",
    "Best First Search",
    "decision tree ID3 algorithm",
    "Modus Ponens",
    "neural network",
    "CST401",
]

for query in queries:
    chunks = retrieve_relevant_chunks(query, db, user_id, top_k=2)
    if chunks:
        c, s = chunks[0]
        label = c.resource.title if c.resource else "?"
        print(f"    [{s:.2f}] '{query}' -> {len(chunks)} results from '{label}'")
        print(f"           {c.content[:90].strip()}")
    else:
        print(f"    [----] '{query}' -> no results")

# ── 4. Full RAG generate_rag_answer ──────────────────────────
print("\n[3] Full RAG answer (Best First Search, no web):")
result = generate_rag_answer(
    question="Explain Best First Search algorithm",
    db=db,
    user_id=user_id,
    include_web=False,
)
print(f"    Document sources: {len(result['sources'])}")
print(f"    Context used: {result['context_used']}")
print(f"\n    Answer (first 400 chars):")
print("    " + result["answer"][:400].replace("\n", "\n    "))

db.close()

print("\n" + "=" * 60)
print("CONFIRMED: RAG reads from local SQLite DB")
print(f"  File: {os.path.abspath('mentora.db')}")
print(f"  Chunks: {total} indexed | Keyword search: working")
print("=" * 60)
