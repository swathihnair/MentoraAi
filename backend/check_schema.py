import sqlite3

conn = sqlite3.connect('mentora.db')
cursor = conn.cursor()
cursor.execute("PRAGMA table_info(student_profiles)")
cols = cursor.fetchall()
print("StudentProfile columns:")
for col in cols:
    print(f"  {col[1]}")
