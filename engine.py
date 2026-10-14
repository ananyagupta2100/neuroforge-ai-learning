"""
NeuroForge Personalization & Knowledge-Gap Detection Engine
Calculates topic-wise accuracy, tracks recent performance, detects recurrent misconceptions,
estimates mastery with difficulty weighting, evaluates prerequisite graphs, and generates
transparent, actionable personalized learning recommendations.
"""

from typing import Dict, List, Any, Optional
from collections import defaultdict
import numpy as np

from neuroforge.db import (
    get_student,
    get_student_attempts,
    get_student_responses,
    get_all_topic_mastery,
    set_topic_mastery,
    get_lesson_progress
)
from data.questions_bank import TOPICS_LIST, TOPIC_PREREQUISITES

# Mastery Thresholds
MASTERY_THRESHOLD = 80.0
NEEDS_REVISION_THRESHOLD = 60.0
MIN_ATTEMPTS_FOR_MASTERY = 4

DIFFICULTY_WEIGHTS = {
    "Easy": 1.0,
    "Medium": 1.5,
    "Hard": 2.0
}

def analyze_student_performance(student_id: str) -> Dict[str, Any]:
    """
    Perform a complete audit of the student's learning history:
    - Topic-wise totals and accuracy
    - Recency-weighted accuracy
    - Concept-level error tracking (recurring mistakes)
    - Prerequisite blockage detection
    """
    responses = get_student_responses(student_id)
    attempts = get_student_attempts(student_id)
    lesson_progress = get_lesson_progress(student_id)

    # Initialize topic statistics
    topic_stats = {}
    for topic in TOPICS_LIST:
        topic_stats[topic] = {
            "topic": topic,
            "total_attempted": 0,
            "total_correct": 0,
            "accuracy": 0.0,
            "recent_accuracy": 0.0,
            "mastery_score": 0.0,
            "status": "Not Started",
            "lesson_completed": lesson_progress.get(topic, False),
            "mistakes_by_concept": defaultdict(int),
            "recent_responses": [],
            "difficulty_accuracy": {"Easy": {"total": 0, "correct": 0},
                                    "Medium": {"total": 0, "correct": 0},
                                    "Hard": {"total": 0, "correct": 0}}
        }

    # Process all question responses
    for r in responses:
        topic = r.get("topic")
        if topic not in topic_stats:
            continue
        ts = topic_stats[topic]
        ts["total_attempted"] += 1
        is_corr = bool(r.get("is_correct"))
        if is_corr:
            ts["total_correct"] += 1

        diff = r.get("difficulty", "Medium")
        if diff in ts["difficulty_accuracy"]:
            ts["difficulty_accuracy"][diff]["total"] += 1
            if is_corr:
                ts["difficulty_accuracy"][diff]["correct"] += 1

        ts["recent_responses"].append(1 if is_corr else 0)

        # Track concept mistake tags
        if not is_corr:
            concept = r.get("concept_tag") or "General Problem"
            ts["mistakes_by_concept"][concept] += 1

    # Calculate overall and recency-weighted metrics
    for topic, ts in topic_stats.items():
        if ts["total_attempted"] > 0:
            ts["accuracy"] = round((ts["total_correct"] / ts["total_attempted"]) * 100.0, 1)

            # Recency-weighted mastery: last 6 responses weighted heavier
            rec_res = ts["recent_responses"][-8:]
            if rec_res:
                weights = np.linspace(0.8, 1.2, len(rec_res))
                weighted_avg = np.average(rec_res, weights=weights) * 100.0
                ts["recent_accuracy"] = round(float(weighted_avg), 1)
            else:
                ts["recent_accuracy"] = ts["accuracy"]

            # Blended mastery estimate: 40% overall + 60% recent performance
            raw_mastery = 0.4 * ts["accuracy"] + 0.6 * ts["recent_accuracy"]
            ts["mastery_score"] = round(min(100.0, max(0.0, raw_mastery)), 1)

            # Assign Status
            if ts["mastery_score"] >= MASTERY_THRESHOLD and ts["total_attempted"] >= MIN_ATTEMPTS_FOR_MASTERY:
                ts["status"] = "Mastered"
            elif ts["mastery_score"] < NEEDS_REVISION_THRESHOLD:
                ts["status"] = "Needs Revision"
            else:
                ts["status"] = "In Progress"
        else:
            ts["status"] = "Not Started"
            ts["accuracy"] = 0.0
            ts["recent_accuracy"] = 0.0
            ts["mastery_score"] = 0.0

        # Convert defaultdict to normal dict
        ts["mistakes_by_concept"] = dict(ts["mistakes_by_concept"])

    return {
        "topic_stats": topic_stats,
        "total_attempts": len(attempts),
        "total_questions_answered": len(responses)
    }

def sync_mastery_to_db(student_id: str, analysis: Dict[str, Any]):
    """Sync calculated mastery metrics back into SQLite topic_mastery table."""
    topic_stats = analysis["topic_stats"]
    for topic, data in topic_stats.items():
        set_topic_mastery(
            student_id=student_id,
            topic=topic,
            mastery_score=data["mastery_score"],
            status=data["status"],
            attempted=data["total_attempted"],
            correct=data["total_correct"]
        )

def detect_knowledge_gaps(analysis: Dict[str, Any]) -> List[Dict[str, Any]]:
    """
    Identify specific knowledge gaps where student struggles.
    Prioritizes topics that are prerequisites for other topics in the curriculum.
    """
    gaps = []
    topic_stats = analysis["topic_stats"]

    for topic in TOPICS_LIST:
        data = topic_stats[topic]
        if data["total_attempted"] > 0 and data["status"] in ["Needs Revision", "In Progress"]:
            # Find which downstream topics depend on this weak topic
            dependent_topics = [
                t for t, prereqs in TOPIC_PREREQUISITES.items() if topic in prereqs
            ]

            # Frequent mistake concepts
            top_mistakes = sorted(
                data["mistakes_by_concept"].items(),
                key=lambda x: x[1],
                reverse=True
            )

            severity = "High" if data["mastery_score"] < 50 else "Medium"

            gaps.append({
                "topic": topic,
                "mastery_score": data["mastery_score"],
                "accuracy": data["accuracy"],
                "status": data["status"],
                "severity": severity,
                "dependent_topics": dependent_topics,
                "top_mistakes": [c[0] for c in top_mistakes[:3]],
                "mistake_counts": [c[1] for c in top_mistakes[:3]]
            })

    # Sort gaps: High severity first, then by lowest mastery
    gaps.sort(key=lambda g: (0 if g["severity"] == "High" else 1, g["mastery_score"]))
    return gaps

def get_learning_path(student_id: str) -> Dict[str, Any]:
    """
    Construct the adaptive learning path for the student:
    - Evaluates student goals and knowledge level
    - Evaluates prerequisite graph
    - Determines which topic the student should focus on next
    - Returns structured path nodes with status, badges, lessons, and explanations
    """
    student = get_student(student_id)
    if not student:
        student = {
            "name": "Student",
            "knowledge_level": "Beginner",
            "learning_goal": "Python Mastery",
            "preferred_format": "Practice"
        }

    analysis = analyze_student_performance(student_id)
    topic_stats = analysis["topic_stats"]
    gaps = detect_knowledge_gaps(analysis)

    path_items = []
    recommended_topic = None
    recommendation_reason = ""
    next_action_type = "quiz" # "diagnostic", "lesson", "practice", "challenge"

    has_any_attempts = analysis["total_attempts"] > 0

    if not has_any_attempts:
        # Brand new student onboarding state
        recommended_topic = TOPICS_LIST[0]
        recommendation_reason = "Take the Diagnostic Assessment to benchmark your current knowledge and unlock a tailored path."
        next_action_type = "diagnostic"
    else:
        # Check prerequisite dependencies
        # If an earlier prerequisite has status 'Needs Revision', prioritize it first!
        for topic in TOPICS_LIST:
            data = topic_stats[topic]
            prereqs = TOPIC_PREREQUISITES.get(topic, [])

            # Check if any prerequisite is weak
            unmet_prereqs = [p for p in prereqs if topic_stats[p]["status"] in ["Needs Revision", "Not Started"]]

            if unmet_prereqs and data["status"] in ["In Progress", "Needs Revision"]:
                # The student is working on a topic without mastering its prerequisite!
                prereq_to_fix = unmet_prereqs[0]
                recommended_topic = prereq_to_fix
                recommendation_reason = (
                    f"⚠️ Prerequisite Alert: '{prereq_to_fix}' has a mastery of "
                    f"{topic_stats[prereq_to_fix]['mastery_score']}% (< {MASTERY_THRESHOLD}%). "
                    f"Strengthening '{prereq_to_fix}' is required before advancing in '{topic}'."
                )
                next_action_type = "practice"
                break

        # If no prerequisite conflict, pick the lowest mastery topic that is In Progress or Needs Revision
        if not recommended_topic and gaps:
            top_gap = gaps[0]
            recommended_topic = top_gap["topic"]
            if not topic_stats[recommended_topic]["lesson_completed"]:
                recommendation_reason = (
                    f"Mastery in '{recommended_topic}' is {top_gap['mastery_score']}%. "
                    f"Review the lesson module to clarify foundational concepts, especially {', '.join(top_gap['top_mistakes']) if top_gap['top_mistakes'] else 'core syntax'}."
                )
                next_action_type = "lesson"
            else:
                recommendation_reason = (
                    f"'{recommended_topic}' is currently at {top_gap['mastery_score']}% mastery. "
                    f"Complete an adaptive drill targeting recurring pitfalls in {', '.join(top_gap['top_mistakes']) if top_gap['top_mistakes'] else 'problem areas'}."
                )
                next_action_type = "practice"

        # If all started topics are mastered, pick the next Not Started topic
        if not recommended_topic:
            for topic in TOPICS_LIST:
                if topic_stats[topic]["status"] == "Not Started":
                    recommended_topic = topic
                    recommendation_reason = f"Ready to begin the next sequential topic: '{topic}'."
                    next_action_type = "lesson"
                    break

        # If all 5 topics are Mastered!
        if not recommended_topic:
            recommended_topic = TOPICS_LIST[-1]
            recommendation_reason = "🎉 Outstanding! You have mastered all foundational topics. Ready for advanced capstone drills!"
            next_action_type = "challenge"

    # Assemble structured path list
    for idx, topic in enumerate(TOPICS_LIST):
        data = topic_stats[topic]
        is_current_recommended = (topic == recommended_topic)
        prereqs = TOPIC_PREREQUISITES.get(topic, [])

        # Explain why this topic is in its current state
        if data["status"] == "Mastered":
            rationale = f"Mastered with {data['mastery_score']}% score across {data['total_attempted']} questions."
        elif data["status"] == "Needs Revision":
            rationale = f"Knowledge gap detected ({data['mastery_score']}% score). Requires reinforcement."
        elif data["status"] == "In Progress":
            rationale = f"Active topic ({data['mastery_score']}% score). Continue practicing to reach 80% mastery threshold."
        else:
            if prereqs:
                rationale = f"Prerequisites: {', '.join(prereqs)}."
            else:
                rationale = "Ready for introductory assessment."

        path_items.append({
            "step": idx + 1,
            "topic": topic,
            "status": data["status"],
            "mastery_score": data["mastery_score"],
            "total_attempted": data["total_attempted"],
            "accuracy": data["accuracy"],
            "lesson_completed": data["lesson_completed"],
            "is_recommended": is_current_recommended,
            "rationale": rationale,
            "prerequisites": prereqs
        })

    return {
        "student": student,
        "path_items": path_items,
        "recommended_topic": recommended_topic,
        "recommendation_reason": recommendation_reason,
        "next_action_type": next_action_type,
        "overall_mastery": round(float(np.mean([t["mastery_score"] for t in topic_stats.values()])), 1),
        "topics_mastered_count": sum(1 for t in topic_stats.values() if t["status"] == "Mastered"),
        "knowledge_gaps": gaps
    }
