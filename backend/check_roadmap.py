#!/usr/bin/env python
import sqlite3

conn = sqlite3.connect('mentora.db')
cursor = conn.cursor()

# Get the latest user
cursor.execute("SELECT id, email, full_name, student_id FROM users ORDER BY created_at DESC LIMIT 1")
user = cursor.fetchone()

if user:
    user_id, email, name, student_id = user
    print(f"User: {name} ({email}) - {student_id}")
    print(f"User ID: {user_id}")
    
    # Check student profile
    cursor.execute("SELECT dream_role, leetcode_username FROM student_profiles WHERE user_id = ?", (user_id,))
    profile = cursor.fetchone()
    if profile:
        dream_role, leetcode_username = profile
        print(f"Dream Role: {dream_role}")
        print(f"LeetCode: {leetcode_username}")
    
    # Check roadmap
    cursor.execute("SELECT id, title, total_phases, duration_days FROM coding_roadmaps WHERE user_id = ?", (user_id,))
    roadmap = cursor.fetchone()
    if roadmap:
        roadmap_id, title, phases, duration = roadmap
        print(f"\n✅ Roadmap Found!")
        print(f"Title: {title}")
        print(f"Phases: {phases}")
        print(f"Duration: {duration} days")
        
        # Check phases
        cursor.execute("SELECT phase_number, title FROM roadmap_phases WHERE roadmap_id = ? ORDER BY phase_number", (roadmap_id,))
        phases = cursor.fetchall()
        print(f"\nPhases:")
        for phase_num, phase_title in phases:
            print(f"  Phase {phase_num}: {phase_title}")
    else:
        print("\n❌ No roadmap found for this user!")
else:
    print("No users found!")

conn.close()
