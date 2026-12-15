#!/usr/bin/env python
"""
Simple database viewer - No dependencies required
Run: python view_database_simple.py
"""

import sqlite3
import json

conn = sqlite3.connect('mentora.db')
cursor = conn.cursor()

def print_header(title):
    print("\n" + "="*100)
    print(f"  {title}".center(100))
    print("="*100)

def print_row_separator():
    print("-"*100)

# Title
print("\n")
print("╔" + "═"*98 + "╗")
print("║" + "MENTORA AI - DATABASE VIEWER".center(98) + "║")
print("╚" + "═"*98 + "╝")

# 1. ALL TABLES
print_header("1. ALL TABLES IN DATABASE")
cursor.execute("SELECT name FROM sqlite_master WHERE type='table' ORDER BY name;")
tables = cursor.fetchall()
print(f"\nTotal Tables: {len(tables)}\n")
for i, table in enumerate(tables, 1):
    cursor.execute(f"SELECT COUNT(*) FROM {table[0]}")
    count = cursor.fetchone()[0]
    print(f"  {i}. {table[0]:<30} ({count} records)")

# 2. USERS
print_header("2. USERS TABLE")
cursor.execute("SELECT id, full_name, email, student_id FROM users")
users = cursor.fetchall()
print(f"\nTotal Users: {len(users)}\n")
for user in users:
    print(f"  ID:          {user[0]}")
    print(f"  Name:        {user[1]}")
    print(f"  Email:       {user[2]}")
    print(f"  Student ID:  {user[3]}")
    print_row_separator()

# 3. STUDENT PROFILES
print_header("3. STUDENT PROFILES")
cursor.execute("""
    SELECT sp.user_id, u.full_name, sp.dream_role, sp.leetcode_username, 
           sp.college_name, sp.degree, sp.branch
    FROM student_profiles sp
    LEFT JOIN users u ON sp.user_id = u.id
""")
profiles = cursor.fetchall()
print(f"\nTotal Profiles: {len(profiles)}\n")
for profile in profiles:
    print(f"  User ID:            {profile[0]}")
    print(f"  Name:               {profile[1]}")
    print(f"  Dream Role:         {profile[2]}")
    print(f"  LeetCode Username:  {profile[3]}")
    print(f"  College:            {profile[4]}")
    print(f"  Degree:             {profile[5]}")
    print(f"  Branch:             {profile[6]}")
    print_row_separator()

# 4. ROADMAPS
print_header("4. CODING ROADMAPS")
cursor.execute("""
    SELECT cr.id, u.full_name, cr.title, cr.total_phases, cr.duration_days, cr.status
    FROM coding_roadmaps cr
    LEFT JOIN users u ON cr.user_id = u.id
""")
roadmaps = cursor.fetchall()
print(f"\nTotal Roadmaps: {len(roadmaps)}\n")
for roadmap in roadmaps:
    print(f"  Roadmap ID:    {roadmap[0]}")
    print(f"  User:          {roadmap[1]}")
    print(f"  Title:         {roadmap[2]}")
    print(f"  Phases:        {roadmap[3]}")
    print(f"  Duration:      {roadmap[4]} days")
    print(f"  Status:        {roadmap[5]}")
    print_row_separator()

# 5. ROADMAP PHASES
print_header("5. ROADMAP PHASES")
cursor.execute("""
    SELECT roadmap_id, phase_number, title, duration_days, weekly_hours, topics, target_problems
    FROM roadmap_phases
    ORDER BY roadmap_id, phase_number
""")
phases = cursor.fetchall()
print(f"\nTotal Phases: {len(phases)}\n")
for phase in phases:
    print(f"  Roadmap ID:      {phase[0]}")
    print(f"  Phase Number:    {phase[1]}")
    print(f"  Title:           {phase[2]}")
    print(f"  Duration:        {phase[3]} days")
    print(f"  Hours/Week:      {phase[4]}")
    print(f"  Topics:          {phase[5]}")
    print(f"  Target Problems: {phase[6]}")
    print_row_separator()

# SUMMARY
print_header("SUMMARY")
cursor.execute("SELECT COUNT(*) FROM users")
user_count = cursor.fetchone()[0]

cursor.execute("SELECT COUNT(*) FROM student_profiles")
profile_count = cursor.fetchone()[0]

cursor.execute("SELECT COUNT(*) FROM coding_roadmaps")
roadmap_count = cursor.fetchone()[0]

cursor.execute("SELECT COUNT(*) FROM roadmap_phases")
phase_count = cursor.fetchone()[0]

print(f"\n  Total Users:         {user_count}")
print(f"  Total Profiles:      {profile_count}")
print(f"  Total Roadmaps:      {roadmap_count}")
print(f"  Total Phases:        {phase_count}")

print("\n" + "="*100)
print("\n✅ Database view completed!\n")

conn.close()
