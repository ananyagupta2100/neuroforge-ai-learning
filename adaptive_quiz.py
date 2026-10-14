"""
NeuroForge Adaptive Practice & Quiz Engine
Dynamically selects questions targeting weak topics, shifts difficulty based on
consecutive performance, tracks mistakes, and reassesses mastery upon completion.
"""

from typing import Dict, List, Any, Optional
import random
from data.questions_bank import QUESTIONS, get_questions_by_topic, TOPICS_LIST

DIFFICULTY_LEVELS = ["Easy", "Medium", "Hard"]

def adjust_difficulty(current_difficulty: str, consecutive_correct: int, consecutive_incorrect: int) -> str:
    """
    Adaptive difficulty adjustment policy:
    - 2 consecutive correct answers -> Promote to next harder difficulty
    - 1 or more incorrect answers -> Demote to lower difficulty for foundational reinforcement
    """
    idx = DIFFICULTY_LEVELS.index(current_difficulty)

    if consecutive_correct >= 2:
        # Step up
        new_idx = min(len(DIFFICULTY_LEVELS) - 1, idx + 1)
        return DIFFICULTY_LEVELS[new_idx]
    elif consecutive_incorrect >= 1:
        # Step down
        new_idx = max(0, idx - 1)
        return DIFFICULTY_LEVELS[new_idx]

    return current_difficulty

def select_adaptive_question(
    topic: str,
    target_difficulty: str,
    exclude_ids: Optional[List[str]] = None
) -> Optional[Dict[str, Any]]:
    """
    Select an optimal question from the topic matching the target difficulty.
    Falls back gracefully to adjacent difficulties if none remain unanswered.
    """
    if exclude_ids is None:
        exclude_ids = []

    topic_pool = [q for q in QUESTIONS if q["topic"] == topic and q["id"] not in exclude_ids]

    if not topic_pool:
        # If all questions in this topic have been used, recycle excluding none
        topic_pool = [q for q in QUESTIONS if q["topic"] == topic]

    # Try exact difficulty match
    exact_match = [q for q in topic_pool if q["difficulty"] == target_difficulty]
    if exact_match:
        return random.choice(exact_match)

    # Fallback to closest available difficulty
    return random.choice(topic_pool) if topic_pool else None

def get_recommended_practice_topic(analysis: Dict[str, Any]) -> str:
    """Determine which topic most urgently needs practice based on student audit."""
    topic_stats = analysis["topic_stats"]

    # 1. First priority: any topic in 'Needs Revision'
    needs_rev = [t for t, s in topic_stats.items() if s["status"] == "Needs Revision" and s["total_attempted"] > 0]
    if needs_rev:
        return sorted(needs_rev, key=lambda t: topic_stats[t]["mastery_score"])[0]

    # 2. Second priority: any topic in 'In Progress'
    in_prog = [t for t, s in topic_stats.items() if s["status"] == "In Progress"]
    if in_prog:
        return sorted(in_prog, key=lambda t: topic_stats[t]["mastery_score"])[0]

    # 3. Third priority: first 'Not Started' topic
    not_started = [t for t, s in topic_stats.items() if s["status"] == "Not Started"]
    if not_started:
        return not_started[0]

    # Default to first topic
    return TOPICS_LIST[0]
