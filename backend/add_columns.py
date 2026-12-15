import sqlite3

conn = sqlite3.connect('mentora.db')
cursor = conn.cursor()

try:
    cursor.execute('ALTER TABLE student_profiles ADD COLUMN dream_role TEXT DEFAULT "software-engineer"')
    print("Added dream_role column")
except Exception as e:
    print(f"dream_role: {e}")

try:
    cursor.execute('ALTER TABLE student_profiles ADD COLUMN leetcode_username TEXT')
    print("Added leetcode_username column")
except Exception as e:
    print(f"leetcode_username: {e}")

conn.commit()
conn.close()
print("Done!")
