import sqlite3
import json
from datetime import datetime
from typing import Optional, Dict, List

DB_NAME = "fitness_copilot.db"

def init_database():
    """Initialize the SQLite database with required tables."""
    conn = sqlite3.connect(DB_NAME)
    cursor = conn.cursor()
    
    # User profiles table
    cursor.execute('''
        CREATE TABLE IF NOT EXISTS user_profiles (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            timestamp TEXT NOT NULL,
            gender TEXT,
            age INTEGER NOT NULL,
            weight REAL NOT NULL,
            height REAL NOT NULL,
            dietary_preference TEXT,
            health_info TEXT,
            target_goal TEXT NOT NULL,
            timeline INTEGER NOT NULL,
            email TEXT
        )
    ''')
    
    # Migration: Add gender column if it doesn't exist (for existing databases)
    try:
        cursor.execute("SELECT gender FROM user_profiles LIMIT 1")
    except sqlite3.OperationalError:
        cursor.execute("ALTER TABLE user_profiles ADD COLUMN gender TEXT DEFAULT 'Other'")
        conn.commit()
    
    # Generated plans table
    cursor.execute('''
        CREATE TABLE IF NOT EXISTS generated_plans (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            user_profile_id INTEGER,
            timestamp TEXT NOT NULL,
            meal_plan TEXT,
            workout_plan TEXT,
            timeline_estimate TEXT,
            goal_validation TEXT,
            equipment_analysis TEXT,
            pantry_analysis TEXT,
            FOREIGN KEY (user_profile_id) REFERENCES user_profiles(id)
        )
    ''')
    
    # Progress tracking table
    cursor.execute('''
        CREATE TABLE IF NOT EXISTS progress_tracking (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            user_profile_id INTEGER,
            week_number INTEGER NOT NULL,
            current_weight REAL,
            notes TEXT,
            timestamp TEXT NOT NULL,
            FOREIGN KEY (user_profile_id) REFERENCES user_profiles(id)
        )
    ''')
    
    conn.commit()
    conn.close()

def save_user_profile(profile: Dict) -> int:
    """Save user profile to database and return the profile ID."""
    conn = sqlite3.connect(DB_NAME)
    cursor = conn.cursor()
    
    cursor.execute('''
        INSERT INTO user_profiles 
        (timestamp, gender, age, weight, height, dietary_preference, health_info, target_goal, timeline, email)
        VALUES (?, ?, ?, ?, ?, ?, ?, ?, ?, ?)
    ''', (
        profile['timestamp'],
        profile.get('gender', 'Other'),
        profile['age'],
        profile['weight'],
        profile['height'],
        profile['dietary_preference'],
        profile['health_info'],
        profile['target_goal'],
        profile['timeline'],
        profile.get('email', '')
    ))
    
    profile_id = cursor.lastrowid
    conn.commit()
    conn.close()
    
    return profile_id if profile_id is not None else 0

def save_generated_plan(profile_id: int, plan_data: Dict) -> int:
    """Save generated plans to database and return the plan ID."""
    conn = sqlite3.connect(DB_NAME)
    cursor = conn.cursor()
    
    cursor.execute('''
        INSERT INTO generated_plans 
        (user_profile_id, timestamp, meal_plan, workout_plan, timeline_estimate, 
         goal_validation, equipment_analysis, pantry_analysis)
        VALUES (?, ?, ?, ?, ?, ?, ?, ?)
    ''', (
        profile_id,
        plan_data['timestamp'],
        plan_data.get('meal_plan', ''),
        plan_data.get('workout_plan', ''),
        plan_data.get('timeline_estimate', ''),
        plan_data.get('goal_validation', ''),
        plan_data.get('equipment_analysis', ''),
        plan_data.get('pantry_analysis', '')
    ))
    
    plan_id = cursor.lastrowid
    conn.commit()
    conn.close()
    
    return plan_id if plan_id is not None else 0

def save_progress(profile_id: int, week_number: int, current_weight: float, notes: str = ""):
    """Save weekly progress data."""
    conn = sqlite3.connect(DB_NAME)
    cursor = conn.cursor()
    
    timestamp = datetime.now().isoformat()
    
    cursor.execute('''
        INSERT INTO progress_tracking 
        (user_profile_id, week_number, current_weight, notes, timestamp)
        VALUES (?, ?, ?, ?, ?)
    ''', (profile_id, week_number, current_weight, notes, timestamp))
    
    conn.commit()
    conn.close()

def get_latest_profile() -> Optional[Dict]:
    """Get the most recent user profile."""
    conn = sqlite3.connect(DB_NAME)
    cursor = conn.cursor()
    
    cursor.execute('''
        SELECT id, timestamp, gender, age, weight, height, dietary_preference, 
               health_info, target_goal, timeline, email
        FROM user_profiles
        ORDER BY id DESC
        LIMIT 1
    ''')
    
    row = cursor.fetchone()
    conn.close()
    
    if row:
        return {
            'id': row[0],
            'timestamp': row[1],
            'gender': row[2],
            'age': row[3],
            'weight': row[4],
            'height': row[5],
            'dietary_preference': row[6],
            'health_info': row[7],
            'target_goal': row[8],
            'timeline': row[9],
            'email': row[10]
        }
    return None

def get_progress_history(profile_id: int) -> List[Dict]:
    """Get all progress entries for a user profile."""
    conn = sqlite3.connect(DB_NAME)
    cursor = conn.cursor()
    
    cursor.execute('''
        SELECT week_number, current_weight, notes, timestamp
        FROM progress_tracking
        WHERE user_profile_id = ?
        ORDER BY week_number ASC
    ''', (profile_id,))
    
    rows = cursor.fetchall()
    conn.close()
    
    return [{
        'week_number': row[0],
        'current_weight': row[1],
        'notes': row[2],
        'timestamp': row[3]
    } for row in rows]

def get_all_profiles() -> List[Dict]:
    """Get all user profiles."""
    conn = sqlite3.connect(DB_NAME)
    cursor = conn.cursor()
    
    cursor.execute('''
        SELECT id, timestamp, gender, age, weight, height, dietary_preference, 
               health_info, target_goal, timeline, email
        FROM user_profiles
        ORDER BY id DESC
    ''')
    
    rows = cursor.fetchall()
    conn.close()
    
    return [{
        'id': row[0],
        'timestamp': row[1],
        'gender': row[2],
        'age': row[3],
        'weight': row[4],
        'height': row[5],
        'dietary_preference': row[6],
        'health_info': row[7],
        'target_goal': row[8],
        'timeline': row[9],
        'email': row[10]
    } for row in rows]
