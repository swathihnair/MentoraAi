import sqlite3
conn = sqlite3.connect('mentora.db')
cur = conn.cursor()
print("=== Resources ===")
cur.execute("SELECT title, processing_status, error_message FROM learning_resources")
for r in cur.fetchall():
    err = f" | {r[2][:50]}" if r[2] else ""
    print(f"  [{r[1]:12}] {r[0]}{err}")

print("\n=== Chunks ===")
cur.execute("SELECT lr.title, COUNT(dc.id) as chunks FROM document_chunks dc JOIN learning_resources lr ON lr.id=dc.resource_id GROUP BY lr.title")
for r in cur.fetchall():
    print(f"  {r[0]}: {r[1]} chunks")

cur.execute("SELECT COUNT(*) FROM document_chunks")
print(f"\n  Total: {cur.fetchone()[0]} chunks")
conn.close()
