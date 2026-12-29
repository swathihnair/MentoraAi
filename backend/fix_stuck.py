import sqlite3
conn = sqlite3.connect('mentora.db')
cur = conn.cursor()
cur.execute(
    "UPDATE learning_resources SET processing_status=?, error_message=? WHERE processing_status=?",
    ("failed", "Scanned/image-only PDF - no text layer. Use a text-based PDF.", "processing")
)
conn.commit()
print("Fixed:", cur.rowcount)
cur.execute("SELECT title, processing_status, error_message FROM learning_resources")
for r in cur.fetchall():
    print(r)
cur.execute("SELECT COUNT(*) FROM document_chunks")
print("Total chunks:", cur.fetchone()[0])
conn.close()
