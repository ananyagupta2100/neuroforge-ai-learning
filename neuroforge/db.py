"""
NeuroForge Database Layer (SQLite)
Manages persistence for student profiles, quiz records, question responses,
mastery estimates, lesson completion, activity timelines, and streaks.
"""

import sqlite3
import json
import os
from datetime import datetime, date, timedelta
from typing import Dict, List, Optional, Any

DB_FILE = os.path.join(os.path.dirname(os.path.dirname(os.path.abspath(__file__))), "neuroforge.db")

def get_connection(db_path: str = DB_FILE) -> sqlite3.Connection:
    """Create and return a thread-safe connection to the SQLite database."""
    conn = sqlite3.connect(db_path, check_same_thread=False)
    conn.row_factory = sqlite3.Row
    return conn

def init_db(db_path: str = DB_FILE):
    """Initialize database tables and indices if they do not already exist."""
    conn = get_connection(db_path)
    cursor = conn.cursor()

    cursor.executescript("""
    CREATE TABLE IF NOT EXISTS students (
        id TEXT PRIMARY KEY,
        name TEXT NOT NULL,
        learning_goal TEXT,
        knowledge_level TEXT DEFAULT 'Beginner',
        preferred_format TEXT DEFAULT 'Practice',
        topics_of_interest TEXT DEFAULT '[]',
        is_sample INTEGER DEFAULT 0,
        created_at TEXT,
        updated_at TEXT
    );

    CREATE TABLE IF NOT EXISTS quiz_attempts (
        id INTEGER PRIMARY KEY AUTOINCREMENT,
        student_id TEXT NOT NULL,
        quiz_type TEXT NOT NULL,
        total_questions INTEGER NOT NULL,
        correct_answers INTEGER NOT NULL,
        score_percentage REAL NOT NULL,
        topic_breakdown TEXT NOT NULL,
        timestamp TEXT NOT NULL,
        FOREIGN KEY (student_id) REFERENCES students(id)
    );

    CREATE TABLE IF NOT EXISTS question_responses (
        id INTEGER PRIMARY KEY AUTOINCREMENT,
        attempt_id INTEGER NOT NULL,
        student_id TEXT NOT NULL,
        question_id TEXT NOT NULL,
        topic TEXT NOT NULL,
        difficulty TEXT NOT NULL,
        selected_option INTEGER NOT NULL,
        correct_option INTEGER NOT NULL,
        is_correct INTEGER NOT NULL,
        concept_tag TEXT,
        timestamp TEXT NOT NULL,
        FOREIGN KEY (attempt_id) REFERENCES quiz_attempts(id),
        FOREIGN KEY (student_id) REFERENCES students(id)
    );

    CREATE TABLE IF NOT EXISTS topic_mastery (
        student_id TEXT NOT NULL,
        topic TEXT NOT NULL,
        mastery_score REAL NOT NULL DEFAULT 0.0,
        status TEXT NOT NULL DEFAULT 'Not Started',
        questions_attempted INTEGER NOT NULL DEFAULT 0,
        questions_correct INTEGER NOT NULL DEFAULT 0,
        last_assessed TEXT,
        PRIMARY KEY (student_id, topic),
        FOREIGN KEY (student_id) REFERENCES students(id)
    );

    CREATE TABLE IF NOT EXISTS lesson_progress (
        student_id TEXT NOT NULL,
        topic TEXT NOT NULL,
        completed INTEGER NOT NULL DEFAULT 0,
        completed_at TEXT,
        PRIMARY KEY (student_id, topic),
        FOREIGN KEY (student_id) REFERENCES students(id)
    );

    CREATE TABLE IF NOT EXISTS activity_log (
        id INTEGER PRIMARY KEY AUTOINCREMENT,
        student_id TEXT NOT NULL,
        activity_type TEXT NOT NULL,
        details TEXT,
        timestamp TEXT NOT NULL,
        FOREIGN KEY (student_id) REFERENCES students(id)
    );

    CREATE TABLE IF NOT EXISTS chat_history (
        id INTEGER PRIMARY KEY AUTOINCREMENT,
        student_id TEXT NOT NULL,
        role TEXT NOT NULL,
        content TEXT NOT NULL,
        timestamp TEXT NOT NULL,
        FOREIGN KEY (student_id) REFERENCES students(id)
    );

    CREATE INDEX IF NOT EXISTS idx_attempts_student ON quiz_attempts(student_id);
    CREATE INDEX IF NOT EXISTS idx_responses_student ON question_responses(student_id);
    CREATE INDEX IF NOT EXISTS idx_mastery_student ON topic_mastery(student_id);
    CREATE INDEX IF NOT EXISTS idx_activity_student ON activity_log(student_id);
    """)

    conn.commit()
    conn.close()

# -------------------------------------------------------------
# Student Profile CRUD
# -------------------------------------------------------------

def get_student(student_id: str, db_path: str = DB_FILE) -> Optional[Dict[str, Any]]:
    """Retrieve student profile by ID."""
    conn = get_connection(db_path)
    cursor = conn.cursor()
    cursor.execute("SELECT * FROM students WHERE id = ?", (student_id,))
    row = cursor.fetchone()
    conn.close()
    if not row:
        return None
    d = dict(row)
    try:
        d["topics_of_interest"] = json.loads(d["topics_of_interest"])
    except Exception:
        d["topics_of_interest"] = []
    return d

def save_or_update_student(
    student_id: str,
    name: str,
    learning_goal: str = "Master Python Fundamentals",
    knowledge_level: str = "Beginner",
    preferred_format: str = "Practice",
    topics_of_interest: Optional[List[str]] = None,
    is_sample: int = 0,
    db_path: str = DB_FILE
) -> Dict[str, Any]:
    """Create or update a student profile."""
    if topics_of_interest is None:
        topics_of_interest = []

    now_iso = datetime.now().isoformat()
    conn = get_connection(db_path)
    cursor = conn.cursor()

    cursor.execute("SELECT id FROM students WHERE id = ?", (student_id,))
    exists = cursor.fetchone()

    topics_json = json.dumps(topics_of_interest)
    if exists:
        cursor.execute("""
            UPDATE students
            SET name = ?, learning_goal = ?, knowledge_level = ?,
                preferred_format = ?, topics_of_interest = ?, is_sample = ?, updated_at = ?
            WHERE id = ?
        """, (name, learning_goal, knowledge_level, preferred_format, topics_json, is_sample, now_iso, student_id))
    else:
        cursor.execute("""
            INSERT INTO students (id, name, learning_goal, knowledge_level, preferred_format, topics_of_interest, is_sample, created_at, updated_at)
            VALUES (?, ?, ?, ?, ?, ?, ?, ?, ?)
        """, (student_id, name, learning_goal, knowledge_level, preferred_format, topics_json, is_sample, now_iso, now_iso))

    conn.commit()
    conn.close()
    return get_student(student_id, db_path)

def list_students(db_path: str = DB_FILE) -> List[Dict[str, Any]]:
    """List all registered students."""
    conn = get_connection(db_path)
    cursor = conn.cursor()
    cursor.execute("SELECT * FROM students ORDER BY updated_at DESC")
    rows = cursor.fetchall()
    conn.close()
    result = []
    for r in rows:
        d = dict(r)
        try:
            d["topics_of_interest"] = json.loads(d["topics_of_interest"])
        except Exception:
            d["topics_of_interest"] = []
        result.append(d)
    return result

# -------------------------------------------------------------
# Activity Logging & Streak Calculation
# -------------------------------------------------------------

def log_activity(student_id: str, activity_type: str, details: str = "", timestamp: Optional[str] = None, db_path: str = DB_FILE):
    """Record an activity in the event log."""
    if not timestamp:
        timestamp = datetime.now().isoformat()
    conn = get_connection(db_path)
    cursor = conn.cursor()
    cursor.execute("""
        INSERT INTO activity_log (student_id, activity_type, details, timestamp)
        VALUES (?, ?, ?, ?)
    """, (student_id, activity_type, details, timestamp))
    conn.commit()
    conn.close()

def get_activity_log(student_id: str, limit: int = 20, db_path: str = DB_FILE) -> List[Dict[str, Any]]:
    """Get recent activity entries."""
    conn = get_connection(db_path)
    cursor = conn.cursor()
    cursor.execute("""
        SELECT * FROM activity_log WHERE student_id = ? ORDER BY timestamp DESC LIMIT ?
    """, (student_id, limit))
    rows = cursor.fetchall()
    conn.close()
    return [dict(r) for r in rows]

def calculate_learning_streak(student_id: str, db_path: str = DB_FILE) -> int:
    """
    Calculate consecutive learning streak (in days) strictly based on recorded activity timestamps.
    """
    conn = get_connection(db_path)
    cursor = conn.cursor()
    cursor.execute("""
        SELECT DISTINCT substr(timestamp, 1, 10) as act_date
        FROM activity_log
        WHERE student_id = ?
        ORDER BY act_date DESC
    """, (student_id,))
    dates_rows = cursor.fetchall()
    conn.close()

    if not dates_rows:
        return 0

    active_dates = set(r["act_date"] for r in dates_rows)
    today = date.today()
    yesterday = today - timedelta(days=1)

    today_str = today.isoformat()
    yesterday_str = yesterday.isoformat()

    # If active today or yesterday, streak is currently live
    if today_str in active_dates:
        curr = today
    elif yesterday_str in active_dates:
        curr = yesterday
    else:
        return 0

    streak = 0
    while curr.isoformat() in active_dates:
        streak += 1
        curr -= timedelta(days=1)

    return streak

# -------------------------------------------------------------
# Quiz Attempts and Question Responses
# -------------------------------------------------------------

def record_quiz_attempt(
    student_id: str,
    quiz_type: str,
    total_questions: int,
    correct_answers: int,
    score_percentage: float,
    topic_breakdown: Dict[str, Any],
    responses: List[Dict[str, Any]],
    timestamp: Optional[str] = None,
    db_path: str = DB_FILE
) -> int:
    """Record a completed quiz attempt and its individual question responses."""
    if not timestamp:
        timestamp = datetime.now().isoformat()

    conn = get_connection(db_path)
    cursor = conn.cursor()

    cursor.execute("""
        INSERT INTO quiz_attempts (student_id, quiz_type, total_questions, correct_answers, score_percentage, topic_breakdown, timestamp)
        VALUES (?, ?, ?, ?, ?, ?, ?)
    """, (student_id, quiz_type, total_questions, correct_answers, score_percentage, json.dumps(topic_breakdown), timestamp))

    attempt_id = cursor.lastrowid

    for r in responses:
        cursor.execute("""
            INSERT INTO question_responses (attempt_id, student_id, question_id, topic, difficulty, selected_option, correct_option, is_correct, concept_tag, timestamp)
            VALUES (?, ?, ?, ?, ?, ?, ?, ?, ?, ?)
        """, (
            attempt_id,
            student_id,
            r.get("question_id", ""),
            r.get("topic", ""),
            r.get("difficulty", "Medium"),
            r.get("selected_option", -1),
            r.get("correct_option", -1),
            1 if r.get("is_correct") else 0,
            r.get("concept_tag", ""),
            timestamp
        ))

    conn.commit()
    conn.close()

    # Log activity
    log_activity(
        student_id,
        "quiz",
        f"Completed {quiz_type} quiz with score {score_percentage:.1f}% ({correct_answers}/{total_questions})",
        timestamp,
        db_path
    )

    return attempt_id

def get_student_attempts(student_id: str, limit: int = 50, db_path: str = DB_FILE) -> List[Dict[str, Any]]:
    """Retrieve quiz attempt history."""
    conn = get_connection(db_path)
    cursor = conn.cursor()
    cursor.execute("""
        SELECT * FROM quiz_attempts WHERE student_id = ? ORDER BY timestamp DESC LIMIT ?
    """, (student_id, limit))
    rows = cursor.fetchall()
    conn.close()
    result = []
    for r in rows:
        d = dict(r)
        try:
            d["topic_breakdown"] = json.loads(d["topic_breakdown"])
        except Exception:
            d["topic_breakdown"] = {}
        result.append(d)
    return result

def get_student_responses(student_id: str, db_path: str = DB_FILE) -> List[Dict[str, Any]]:
    """Retrieve all question responses for a student."""
    conn = get_connection(db_path)
    cursor = conn.cursor()
    cursor.execute("""
        SELECT * FROM question_responses WHERE student_id = ? ORDER BY timestamp ASC
    """, (student_id,))
    rows = cursor.fetchall()
    conn.close()
    return [dict(r) for r in rows]

# -------------------------------------------------------------
# Topic Mastery & Lesson Progress
# -------------------------------------------------------------

def get_all_topic_mastery(student_id: str, db_path: str = DB_FILE) -> Dict[str, Dict[str, Any]]:
    """Get mastery records for all topics for a student."""
    conn = get_connection(db_path)
    cursor = conn.cursor()
    cursor.execute("""
        SELECT * FROM topic_mastery WHERE student_id = ?
    """, (student_id,))
    rows = cursor.fetchall()
    conn.close()
    return {r["topic"]: dict(r) for r in rows}

def set_topic_mastery(
    student_id: str,
    topic: str,
    mastery_score: float,
    status: str,
    attempted: int,
    correct: int,
    timestamp: Optional[str] = None,
    db_path: str = DB_FILE
):
    """Set or update mastery record for a topic."""
    if not timestamp:
        timestamp = datetime.now().isoformat()
    conn = get_connection(db_path)
    cursor = conn.cursor()
    cursor.execute("""
        INSERT INTO topic_mastery (student_id, topic, mastery_score, status, questions_attempted, questions_correct, last_assessed)
        VALUES (?, ?, ?, ?, ?, ?, ?)
        ON CONFLICT(student_id, topic) DO UPDATE SET
            mastery_score = excluded.mastery_score,
            status = excluded.status,
            questions_attempted = excluded.questions_attempted,
            questions_correct = excluded.questions_correct,
            last_assessed = excluded.last_assessed
    """, (student_id, topic, round(mastery_score, 1), status, attempted, correct, timestamp))
    conn.commit()
    conn.close()

def get_lesson_progress(student_id: str, db_path: str = DB_FILE) -> Dict[str, bool]:
    """Get completion status of lessons for a student."""
    conn = get_connection(db_path)
    cursor = conn.cursor()
    cursor.execute("""
        SELECT topic, completed FROM lesson_progress WHERE student_id = ?
    """, (student_id,))
    rows = cursor.fetchall()
    conn.close()
    return {r["topic"]: bool(r["completed"]) for r in rows}

def set_lesson_completed(student_id: str, topic: str, completed: bool = True, db_path: str = DB_FILE):
    """Mark a lesson as completed or in progress."""
    now_iso = datetime.now().isoformat()
    conn = get_connection(db_path)
    cursor = conn.cursor()
    cursor.execute("""
        INSERT INTO lesson_progress (student_id, topic, completed, completed_at)
        VALUES (?, ?, ?, ?)
        ON CONFLICT(student_id, topic) DO UPDATE SET
            completed = excluded.completed,
            completed_at = excluded.completed_at
    """, (student_id, topic, 1 if completed else 0, now_iso))
    conn.commit()
    conn.close()

    log_activity(student_id, "lesson", f"Completed study module for '{topic}'", now_iso, db_path)

# -------------------------------------------------------------
# Chat History Persistence
# -------------------------------------------------------------

def save_chat_message(student_id: str, role: str, content: str, db_path: str = DB_FILE):
    """Save an AI chat turn."""
    now_iso = datetime.now().isoformat()
    conn = get_connection(db_path)
    cursor = conn.cursor()
    cursor.execute("""
        INSERT INTO chat_history (student_id, role, content, timestamp)
        VALUES (?, ?, ?, ?)
    """, (student_id, role, content, now_iso))
    conn.commit()
    conn.close()

def get_chat_history(student_id: str, limit: int = 50, db_path: str = DB_FILE) -> List[Dict[str, str]]:
    """Get recent chat messages."""
    conn = get_connection(db_path)
    cursor = conn.cursor()
    cursor.execute("""
        SELECT role, content FROM chat_history WHERE student_id = ? ORDER BY timestamp ASC LIMIT ?
    """, (student_id, limit))
    rows = cursor.fetchall()
    conn.close()
    return [{"role": r["role"], "content": r["content"]} for r in rows]

# -------------------------------------------------------------
# Data Reset / Cleaning
# -------------------------------------------------------------

def reset_student_data(student_id: str, db_path: str = DB_FILE):
    """Clear all quiz attempts, responses, mastery, and activity for a given student."""
    conn = get_connection(db_path)
    cursor = conn.cursor()
    cursor.execute("DELETE FROM quiz_attempts WHERE student_id = ?", (student_id,))
    cursor.execute("DELETE FROM question_responses WHERE student_id = ?", (student_id,))
    cursor.execute("DELETE FROM topic_mastery WHERE student_id = ?", (student_id,))
    cursor.execute("DELETE FROM lesson_progress WHERE student_id = ?", (student_id,))
    cursor.execute("DELETE FROM activity_log WHERE student_id = ?", (student_id,))
    cursor.execute("DELETE FROM chat_history WHERE student_id = ?", (student_id,))
    conn.commit()
    conn.close()
