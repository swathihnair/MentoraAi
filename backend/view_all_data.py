#!/usr/bin/env python
"""
View all database contents in a nice formatted way
Run: python view_all_data.py
"""

import sqlite3
from tabulate import tabulate

def print_section(title):
    print("\n" + "="*100)
    print(f"  {title}".ljust(100, "="))
    print("="*100 + "\n")

def view_users():
    cursor.execute("""
        SELECT 
            id as 'User ID',
            full_name as 'Name',
            email as 'Email',
            student_id as 'Student ID'
        FROM users
    """)
    rows = cursor.fetchall()
    if rows:
        print(tabulate(rows, headers=['User ID', 'Name', 'Email', 'Student ID'], tablefmt='grid'))
    else:
        print("No users found")

def view_profiles():
    cursor.execute("""
        SELECT 
            sp.user_id as 'User ID',
            u.full_name as 'Name',
            sp.dream_role as 'Dream Role',
            sp.leetcode_username as 'LeetCode Username',
            sp.college_name as 'College',
            sp.degree as 'Degree'
        FROM student_profiles sp
        LEFT JOIN users u ON sp.user_id = u.id
    """)
    rows = cursor.fetchall()
    if rows:
        print(tabulate(rows, headers=['User ID', 'Name', 'Dream Role', 'LeetCode', 'College', 'Degree'], tablefmt='grid'))
    else:
        print("No profiles found")

def view_roadmaps():
    cursor.execute("""
        SELECT 
            cr.id as 'Roadmap ID',
            u.full_name as 'User Name',
            cr.title as 'Title',
            cr.total_phases as 'Phases',
            cr.duration_days as 'Days',
            cr.status as 'Status'
        FROM coding_roadmaps cr
        LEFT JOIN users u ON cr.user_id = u.id
    """)
    rows = cursor.fetchall()
    if rows:
        print(tabulate(rows, headers=['Roadmap ID', 'User Name', 'Title', 'Phases', 'Days', 'Status'], tablefmt='grid'))
    else:
        print("No roadmaps found")

def view_phases():
    cursor.execute("""
        SELECT 
            rp.roadmap_id as 'Roadmap ID',
            rp.phase_number as 'Phase #',
            rp.title as 'Phase Title',
            rp.duration_days as 'Days',
            rp.weekly_hours as 'Hours/Week',
            rp.topics as 'Topics',
            rp.target_problems as 'Problems'
        FROM roadmap_phases rp
        ORDER BY rp.roadmap_id, rp.phase_number
    """)
    rows = cursor.fetchall()
    if rows:
        print(tabulate(rows, headers=['Roadmap ID', 'Phase #', 'Phase Title', 'Days', 'Hours/Week', 'Topics', 'Problems'], tablefmt='grid'))
    else:
        print("No phases found")

def view_tables():
    cursor.execute("SELECT name FROM sqlite_master WHERE type='table' ORDER BY name;")
    tables = cursor.fetchall()
    print(f"Total tables: {len(tables)}\n")
    for table in tables:
        print(f"  • {table[0]}")

def main():
    print("\n")
    print("╔" + "═"*98 + "╗")
    print("║" + "  MENTORA AI - DATABASE VIEWER".center(98) + "║")
    print("╚" + "═"*98 + "╝")
    
    print_section("1. DATABASE TABLES")
    view_tables()
    
    print_section("2. USERS")
    view_users()
    
    print_section("3. STUDENT PROFILES")
    view_profiles()
    
    print_section("4. CODING ROADMAPS")
    view_roadmaps()
    
    print_section("5. ROADMAP PHASES")
    view_phases()
    
    print_section("SUMMARY")
    
    # Count records
    cursor.execute("SELECT COUNT(*) FROM users")
    user_count = cursor.fetchone()[0]
    
    cursor.execute("SELECT COUNT(*) FROM student_profiles")
    profile_count = cursor.fetchone()[0]
    
    cursor.execute("SELECT COUNT(*) FROM coding_roadmaps")
    roadmap_count = cursor.fetchone()[0]
    
    cursor.execute("SELECT COUNT(*) FROM roadmap_phases")
    phase_count = cursor.fetchone()[0]
    
    print(f"Total Users: {user_count}")
    print(f"Total Profiles: {profile_count}")
    print(f"Total Roadmaps: {roadmap_count}")
    print(f"Total Phases: {phase_count}")
    
    print("\n" + "="*100 + "\n")

if __name__ == "__main__":
    try:
        conn = sqlite3.connect('mentora.db')
        cursor = conn.cursor()
        
        main()
        
        conn.close()
        print("✅ Database viewer completed successfully!\n")
    except Exception as e:
        print(f"❌ Error: {e}")
        print("\nMake sure you have tabulate installed:")
        print("  pip install tabulate")
