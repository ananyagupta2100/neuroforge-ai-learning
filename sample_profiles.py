"""
Sample student profile generator for hackathon demonstrations.
Provides realistic historical quiz attempts, knowledge gaps, and streak logs.
"""

from datetime import datetime, timedelta
import json
from neuroforge.db import (
    save_or_update_student,
    record_quiz_attempt,
    set_topic_mastery,
    set_lesson_completed,
    log_activity,
    get_connection,
    DB_FILE
)

SAMPLE_STUDENT_ID = "sample_alex"
SAMPLE_STUDENT_NAME = "Alex Rivera (Demo Profile)"

def seed_sample_student(db_path: str = DB_FILE):
    """Seed the database with sample student Alex Rivera and realistic learning history."""
    # 1. Clear any old sample data first to keep it idempotent
    conn = get_connection(db_path)
    cursor = conn.cursor()
    cursor.execute("DELETE FROM quiz_attempts WHERE student_id = ?", (SAMPLE_STUDENT_ID,))
    cursor.execute("DELETE FROM question_responses WHERE student_id = ?", (SAMPLE_STUDENT_ID,))
    cursor.execute("DELETE FROM topic_mastery WHERE student_id = ?", (SAMPLE_STUDENT_ID,))
    cursor.execute("DELETE FROM lesson_progress WHERE student_id = ?", (SAMPLE_STUDENT_ID,))
    cursor.execute("DELETE FROM activity_log WHERE student_id = ?", (SAMPLE_STUDENT_ID,))
    cursor.execute("DELETE FROM chat_history WHERE student_id = ?", (SAMPLE_STUDENT_ID,))
    conn.commit()
    conn.close()

    # 2. Save profile
    save_or_update_student(
        student_id=SAMPLE_STUDENT_ID,
        name=SAMPLE_STUDENT_NAME,
        learning_goal="Ace Python Technical Interviews",
        knowledge_level="Intermediate",
        preferred_format="Practice",
        topics_of_interest=["Loops", "Functions", "Lists and Dictionaries"],
        is_sample=1,
        db_path=db_path
    )

    now = datetime.now()
    two_days_ago = (now - timedelta(days=2)).isoformat()
    yesterday = (now - timedelta(days=1)).isoformat()
    today_iso = now.isoformat()

    # 3. Diagnostic Quiz Attempt (2 days ago)
    diagnostic_responses = [
        # Variables (4/5)
        {"question_id": "var_01", "topic": "Variables and Data Types", "difficulty": "Easy", "selected_option": 1, "correct_option": 1, "is_correct": True, "concept_tag": "Dynamic Typing"},
        {"question_id": "var_02", "topic": "Variables and Data Types", "difficulty": "Easy", "selected_option": 1, "correct_option": 1, "is_correct": True, "concept_tag": "Floor Division"},
        {"question_id": "var_03", "topic": "Variables and Data Types", "difficulty": "Medium", "selected_option": 1, "correct_option": 1, "is_correct": True, "concept_tag": "String Immutability"},
        {"question_id": "var_04", "topic": "Variables and Data Types", "difficulty": "Medium", "selected_option": 2, "correct_option": 2, "is_correct": True, "concept_tag": "Boolean Evaluation"},
        {"question_id": "var_06", "topic": "Variables and Data Types", "difficulty": "Hard", "selected_option": 0, "correct_option": 1, "is_correct": False, "concept_tag": "Object Identity"},

        # Conditional Statements (4/5)
        {"question_id": "cond_01", "topic": "Conditional Statements", "difficulty": "Easy", "selected_option": 1, "correct_option": 1, "is_correct": True, "concept_tag": "if-elif Flow"},
        {"question_id": "cond_02", "topic": "Conditional Statements", "difficulty": "Easy", "selected_option": 1, "correct_option": 1, "is_correct": True, "concept_tag": "Short-Circuiting"},
        {"question_id": "cond_03", "topic": "Conditional Statements", "difficulty": "Medium", "selected_option": 1, "correct_option": 1, "is_correct": True, "concept_tag": "Ternary Operator"},
        {"question_id": "cond_04", "topic": "Conditional Statements", "difficulty": "Medium", "selected_option": 0, "correct_option": 0, "is_correct": True, "concept_tag": "Chained Comparisons"},
        {"question_id": "cond_06", "topic": "Conditional Statements", "difficulty": "Hard", "selected_option": 0, "correct_option": 1, "is_correct": False, "concept_tag": "Operator Precedence"},

        # Loops (2/5) - WEAK!
        {"question_id": "loop_01", "topic": "Loops", "difficulty": "Easy", "selected_option": 0, "correct_option": 0, "is_correct": True, "concept_tag": "range() Step"},
        {"question_id": "loop_02", "topic": "Loops", "difficulty": "Easy", "selected_option": 0, "correct_option": 0, "is_correct": True, "concept_tag": "break Statement"},
        {"question_id": "loop_03", "topic": "Loops", "difficulty": "Medium", "selected_option": 0, "correct_option": 1, "is_correct": False, "concept_tag": "continue Statement"},
        {"question_id": "loop_04", "topic": "Loops", "difficulty": "Medium", "selected_option": 0, "correct_option": 1, "is_correct": False, "concept_tag": "for-else Construct"},
        {"question_id": "loop_05", "topic": "Loops", "difficulty": "Medium", "selected_option": 3, "correct_option": 1, "is_correct": False, "concept_tag": "while Loop State"},

        # Functions (3/5) - DEVELOPING
        {"question_id": "func_01", "topic": "Functions", "difficulty": "Easy", "selected_option": 1, "correct_option": 1, "is_correct": True, "concept_tag": "Return vs Print"},
        {"question_id": "func_02", "topic": "Functions", "difficulty": "Easy", "selected_option": 0, "correct_option": 0, "is_correct": True, "concept_tag": "Default Arguments"},
        {"question_id": "func_03", "topic": "Functions", "difficulty": "Medium", "selected_option": 1, "correct_option": 1, "is_correct": True, "concept_tag": "Variable Scope"},
        {"question_id": "func_04", "topic": "Functions", "difficulty": "Medium", "selected_option": 0, "correct_option": 1, "is_correct": False, "concept_tag": "*args and **kwargs"},
        {"question_id": "func_06", "topic": "Functions", "difficulty": "Hard", "selected_option": 0, "correct_option": 1, "is_correct": False, "concept_tag": "Mutable Default Arg"},

        # Lists & Dictionaries (2/5) - DEVELOPING/WEAK
        {"question_id": "coll_01", "topic": "Lists and Dictionaries", "difficulty": "Easy", "selected_option": 1, "correct_option": 1, "is_correct": True, "concept_tag": "List Slicing"},
        {"question_id": "coll_02", "topic": "Lists and Dictionaries", "difficulty": "Easy", "selected_option": 1, "correct_option": 1, "is_correct": True, "concept_tag": "dict.get()"},
        {"question_id": "coll_03", "topic": "Lists and Dictionaries", "difficulty": "Medium", "selected_option": 0, "correct_option": 1, "is_correct": False, "concept_tag": "Comprehensions"},
        {"question_id": "coll_04", "topic": "Lists and Dictionaries", "difficulty": "Medium", "selected_option": 1, "correct_option": 2, "is_correct": False, "concept_tag": "Key Hashability"},
        {"question_id": "coll_06", "topic": "Lists and Dictionaries", "difficulty": "Hard", "selected_option": 2, "correct_option": 1, "is_correct": False, "concept_tag": "Negative Slicing"}
    ]

    topic_bd = {
        "Variables and Data Types": {"total": 5, "correct": 4, "accuracy": 80.0},
        "Conditional Statements": {"total": 5, "correct": 4, "accuracy": 80.0},
        "Loops": {"total": 5, "correct": 2, "accuracy": 40.0},
        "Functions": {"total": 5, "correct": 3, "accuracy": 60.0},
        "Lists and Dictionaries": {"total": 5, "correct": 2, "accuracy": 40.0}
    }

    record_quiz_attempt(
        student_id=SAMPLE_STUDENT_ID,
        quiz_type="Diagnostic Assessment",
        total_questions=25,
        correct_answers=15,
        score_percentage=60.0,
        topic_breakdown=topic_bd,
        responses=diagnostic_responses,
        timestamp=two_days_ago,
        db_path=db_path
    )

    # 4. Adaptive Practice Attempt (yesterday)
    practice_responses = [
        {"question_id": "loop_01", "topic": "Loops", "difficulty": "Easy", "selected_option": 0, "correct_option": 0, "is_correct": True, "concept_tag": "range() Step"},
        {"question_id": "loop_02", "topic": "Loops", "difficulty": "Easy", "selected_option": 0, "correct_option": 0, "is_correct": True, "concept_tag": "break Statement"},
        {"question_id": "loop_05", "topic": "Loops", "difficulty": "Medium", "selected_option": 1, "correct_option": 1, "is_correct": True, "concept_tag": "while Loop State"},
        {"question_id": "loop_06", "topic": "Loops", "difficulty": "Hard", "selected_option": 1, "correct_option": 0, "is_correct": False, "concept_tag": "Nested Loop Accumulation"}
    ]
    practice_bd = {"Loops": {"total": 4, "correct": 3, "accuracy": 75.0}}

    record_quiz_attempt(
        student_id=SAMPLE_STUDENT_ID,
        quiz_type="Adaptive Practice: Loops",
        total_questions=4,
        correct_answers=3,
        score_percentage=75.0,
        topic_breakdown=practice_bd,
        responses=practice_responses,
        timestamp=yesterday,
        db_path=db_path
    )

    # 5. Set mastery states
    set_topic_mastery(SAMPLE_STUDENT_ID, "Variables and Data Types", 85.0, "Mastered", 5, 4, two_days_ago, db_path)
    set_topic_mastery(SAMPLE_STUDENT_ID, "Conditional Statements", 80.0, "Mastered", 5, 4, two_days_ago, db_path)
    set_topic_mastery(SAMPLE_STUDENT_ID, "Loops", 55.0, "In Progress", 9, 5, yesterday, db_path)
    set_topic_mastery(SAMPLE_STUDENT_ID, "Functions", 60.0, "In Progress", 5, 3, two_days_ago, db_path)
    set_topic_mastery(SAMPLE_STUDENT_ID, "Lists and Dictionaries", 40.0, "Needs Revision", 5, 2, two_days_ago, db_path)

    # 6. Lesson completions
    set_lesson_completed(SAMPLE_STUDENT_ID, "Variables and Data Types", True, db_path)
    set_lesson_completed(SAMPLE_STUDENT_ID, "Conditional Statements", True, db_path)
    set_lesson_completed(SAMPLE_STUDENT_ID, "Loops", True, db_path)

    # 7. Activity logs for streak
    log_activity(SAMPLE_STUDENT_ID, "streak", "Daily Study Session", two_days_ago, db_path)
    log_activity(SAMPLE_STUDENT_ID, "streak", "Daily Practice & Drill", yesterday, db_path)
    log_activity(SAMPLE_STUDENT_ID, "chat", "Asked AI Assistant about while loop termination", today_iso, db_path)
