#!/usr/bin/env python
import sqlite3

conn = sqlite3.connect('mentora.db')
cursor = conn.cursor()

# Check users table columns
print("Users table columns:")
cursor.execute("PRAGMA table_info(users)")
columns = cursor.fetchall()
for col in columns:
    print(f"  {col[1]}: {col[2]}")

# Check if student_id exists
cursor.execute("SELECT sql FROM sqlite_master WHERE type='table' AND name='users'")
schema = cursor.fetchone()
if schema:
    if 'student_id' in schema[0]:
        print("\n✅ student_id column EXISTS in users table!")
    else:
        print("\n❌ student_id column MISSING from users table!")

conn.close()
