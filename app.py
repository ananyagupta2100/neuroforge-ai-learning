"""
NeuroForge - AI-Based Personalized Learning Platform
Main Application Entrypoint
"""

import streamlit as st
import pandas as pd
import numpy as np
import json
import os
from datetime import datetime

# Import NeuroForge Modules
from neuroforge.db import (
    init_db,
    get_student,
    save_or_update_student,
    list_students,
    record_quiz_attempt,
    get_student_attempts,
    get_student_responses,
    get_all_topic_mastery,
    get_lesson_progress,
    set_lesson_completed,
    log_activity,
    get_activity_log,
    calculate_learning_streak,
    save_chat_message,
    get_chat_history,
    reset_student_data,
    DB_FILE
)
from data.questions_bank import (
    QUESTIONS,
    TOPICS_LIST,
    TOPIC_PREREQUISITES,
    get_diagnostic_questions,
    get_questions_by_topic
)
from data.lesson_content import LESSONS, get_lesson
from data.sample_profiles import (
    seed_sample_student,
    SAMPLE_STUDENT_ID,
    SAMPLE_STUDENT_NAME
)
from neuroforge.engine import (
    analyze_student_performance,
    sync_mastery_to_db,
    detect_knowledge_gaps,
    get_learning_path,
    MASTERY_THRESHOLD
)
from neuroforge.adaptive_quiz import (
    select_adaptive_question,
    adjust_difficulty,
    get_recommended_practice_topic
)
from neuroforge.ai_assistant import generate_ai_response
from neuroforge.ml_models import readiness_model, persona_model
from neuroforge.visualizer import (
    create_radar_chart,
    create_mastery_bar_chart,
    create_progress_trend_chart,
    create_difficulty_breakdown_chart,
    create_gauge_chart
)

# -------------------------------------------------------------
# App Configuration & Styling
# -------------------------------------------------------------

st.set_page_config(
    page_title="NeuroForge | AI Personalized Learning Platform",
    page_icon="🧠",
    layout="wide",
    initial_sidebar_state="expanded"
)

# Initialize SQLite database
init_db()

# Load Custom CSS
css_path = os.path.join(os.path.dirname(__file__), "styles", "custom.css")
if os.path.exists(css_path):
    with open(css_path, "r", encoding="utf-8") as f:
        st.markdown(f"<style>{f.read()}</style>", unsafe_allow_html=True)

# -------------------------------------------------------------
# Session State Initialization
# -------------------------------------------------------------

if "student_id" not in st.session_state:
    st.session_state.student_id = "student_default"

if "current_page" not in st.session_state:
    st.session_state.current_page = "Dashboard"

if "api_key" not in st.session_state:
    st.session_state.api_key = os.getenv("GEMINI_API_KEY", "")

# Ensure default student exists if db is empty or update legacy name
current_student = get_student(st.session_state.student_id)
if not current_student:
    current_student = save_or_update_student(
        student_id="student_default",
        name="Ananya Gupta",
        learning_goal="Master Python for AI & Data Science",
        knowledge_level="Beginner",
        preferred_format="Practice",
        topics_of_interest=["Variables and Data Types", "Loops", "Functions"],
        is_sample=0
    )

# Ensure demo profile is seeded for instant evaluation on fresh cloud deployments
if not get_student(SAMPLE_STUDENT_ID):
    seed_sample_student()
elif current_student.get("id") == "student_default" and current_student.get("name") == "Ananya Sharma":
    current_student = save_or_update_student(
        student_id="student_default",
        name="Ananya Gupta",
        learning_goal=current_student.get("learning_goal", "Master Python for AI & Data Science"),
        knowledge_level=current_student.get("knowledge_level", "Beginner"),
        preferred_format=current_student.get("preferred_format", "Practice"),
        topics_of_interest=current_student.get("topics_of_interest", ["Variables and Data Types", "Loops", "Functions"]),
        is_sample=current_student.get("is_sample", 0)
    )

# -------------------------------------------------------------
# Sidebar: Navigation & Identity
# -------------------------------------------------------------

with st.sidebar:
    st.markdown("""
        <div style="padding: 0.5rem 0 1rem 0;">
            <div style="font-size: 1.4rem; font-weight: 800; color: #FFFFFF; display: flex; align-items: center; gap: 0.5rem;">
                <span>🧠</span> <span>NeuroForge</span>
            </div>
            <div style="font-size: 0.8rem; color: #94A3B8; margin-top: 2px;">
                One Student. One Path. Infinite Possibilities.
            </div>
        </div>
    """, unsafe_allow_html=True)

    # Active Profile Switcher / Quick Demo Toggle
    st.markdown("<hr style='margin: 0.5rem 0 1rem 0;'>", unsafe_allow_html=True)
    st.caption("STUDENT CONTEXT")

    all_students = list_students()
    student_options = {s["id"]: s["name"] for s in all_students}

    # Add quick demo option if not seeded yet
    if SAMPLE_STUDENT_ID not in student_options:
        student_options[SAMPLE_STUDENT_ID] = SAMPLE_STUDENT_NAME

    chosen_student_id = st.selectbox(
        "Current Student:",
        options=list(student_options.keys()),
        format_func=lambda x: student_options.get(x, x),
        index=list(student_options.keys()).index(st.session_state.student_id) if st.session_state.student_id in student_options else 0,
        key="student_selector"
    )

    if chosen_student_id != st.session_state.student_id:
        if chosen_student_id == SAMPLE_STUDENT_ID and not get_student(SAMPLE_STUDENT_ID):
            seed_sample_student()
        st.session_state.student_id = chosen_student_id
        st.rerun()

    # Hackathon Demo Fast Buttons
    col_demo1, col_demo2 = st.columns(2)
    with col_demo1:
        if st.button("⚡ Demo Profile", help="Seed and load realistic student history for instant live demo", use_container_width=True):
            seed_sample_student()
            st.session_state.student_id = SAMPLE_STUDENT_ID
            st.rerun()
    with col_demo2:
        if st.button("🌱 New Profile", help="Create clean profile with zero attempts to test onboarding", use_container_width=True):
            fresh_id = f"student_{datetime.now().strftime('%H%M%S')}"
            save_or_update_student(fresh_id, "New Student", "Python Mastery", "Beginner", "Practice")
            st.session_state.student_id = fresh_id
            st.rerun()

    st.markdown("<hr style='margin: 1rem 0;'>", unsafe_allow_html=True)
    st.caption("PLATFORM NAVIGATION")

    nav_selection = st.radio(
        "Navigate To:",
        options=[
            "Dashboard",
            "Learning Assessment",
            "My Learning Path",
            "Practice & Quiz",
            "AI Learning Assistant",
            "Progress Analytics",
            "Profile & Settings"
        ],
        format_func=lambda x: {
            "Dashboard": "📊 Dashboard",
            "Learning Assessment": "📝 Learning Assessment",
            "My Learning Path": "🗺️ My Learning Path",
            "Practice & Quiz": "🎯 Practice & Quiz",
            "AI Learning Assistant": "🤖 AI Learning Assistant",
            "Progress Analytics": "📈 Progress Analytics",
            "Profile & Settings": "⚙️ Profile & Settings"
        }[x],
        index=[
            "Dashboard",
            "Learning Assessment",
            "My Learning Path",
            "Practice & Quiz",
            "AI Learning Assistant",
            "Progress Analytics",
            "Profile & Settings"
        ].index(st.session_state.current_page) if st.session_state.current_page in [
            "Dashboard",
            "Learning Assessment",
            "My Learning Path",
            "Practice & Quiz",
            "AI Learning Assistant",
            "Progress Analytics",
            "Profile & Settings"
        ] else 0,
        key="nav_radio"
    )

    if nav_selection != st.session_state.current_page:
        st.session_state.current_page = nav_selection
        st.rerun()

    st.markdown("<hr style='margin: 1.5rem 0 1rem 0;'>", unsafe_allow_html=True)

    # Optional AI Key Settings Expander
    with st.expander("🔑 AI Assistant Engine Config", expanded=False):
        st.caption("NeuroForge includes a built-in offline smart tutor. Optional external LLM API keys can also be configured:")
        user_key = st.text_input("Gemini / OpenAI API Key:", value=st.session_state.api_key, type="password")
        if user_key != st.session_state.api_key:
            st.session_state.api_key = user_key
            st.success("API Key updated!")
        st.info("💡 Works seamlessly offline without any key!")

# Refresh student data for active student
student = get_student(st.session_state.student_id)
if not student:
    student = save_or_update_student(st.session_state.student_id, "Student", "Master Python", "Beginner", "Practice")

analysis = analyze_student_performance(st.session_state.student_id)
sync_mastery_to_db(st.session_state.student_id, analysis)
learning_path_info = get_learning_path(st.session_state.student_id)
streak_days = calculate_learning_streak(st.session_state.student_id)

# -------------------------------------------------------------
# Global Brand Banner
# -------------------------------------------------------------

st.markdown(f"""
    <div class="nf-brand-header">
        <div class="nf-brand-title">
            <span>NeuroForge</span>
            <span style="font-size: 0.9rem; font-weight: 600; background: rgba(99, 102, 241, 0.3); border: 1px solid rgba(165, 180, 252, 0.4); padding: 0.2rem 0.6rem; border-radius: 9999px; -webkit-text-fill-color: #E0E7FF;">
                AI EdTech v1.0
            </span>
        </div>
        <p class="nf-brand-tagline">
            One Student. One Learning Path. Infinite Possibilities.
        </p>
    </div>
""", unsafe_allow_html=True)

# ==============================================================================
# SECTION 1: DASHBOARD
# ==============================================================================
if st.session_state.current_page == "Dashboard":
    # Greeting
    col_greet, col_streak = st.columns([3, 1])
    with col_greet:
        st.markdown(f"### 👋 Welcome back, **{student['name']}**!")
        st.markdown(f"<span style='color: #64748B;'>Learning Goal: **{student['learning_goal']}** • Level: **{student['knowledge_level']}**</span>", unsafe_allow_html=True)
    with col_streak:
        st.markdown(f"""
            <div style="text-align: right; background: #FFF7ED; border: 1px solid #FFEDD5; padding: 0.6rem 1rem; border-radius: 10px;">
                <div style="font-size: 0.75rem; font-weight: 700; color: #9A3412; text-transform: uppercase;">Learning Streak</div>
                <div style="font-size: 1.5rem; font-weight: 800; color: #EA580C;">🔥 {streak_days} {'Day' if streak_days == 1 else 'Days'}</div>
            </div>
        """, unsafe_allow_html=True)

    st.write("")

    # Actionable Next Activity Banner
    rec_topic = learning_path_info["recommended_topic"]
    rec_reason = learning_path_info["recommendation_reason"]
    action_type = learning_path_info["next_action_type"]

    col_banner, col_btn = st.columns([3.8, 1.2])
    with col_banner:
        st.markdown(f"""
            <div class="nf-action-banner">
                <div class="nf-action-title">
                    <span>🎯</span> <span>Recommended Next Action: {rec_topic}</span>
                </div>
                <p class="nf-action-desc">{rec_reason}</p>
            </div>
        """, unsafe_allow_html=True)
    with col_btn:
        st.write("")
        if action_type == "diagnostic":
            if st.button("🚀 Start Diagnostic", use_container_width=True, type="primary"):
                st.session_state.current_page = "Learning Assessment"
                st.rerun()
        elif action_type == "lesson":
            if st.button("📖 Study Lesson", use_container_width=True, type="primary"):
                st.session_state.current_page = "My Learning Path"
                st.rerun()
        elif action_type == "practice":
            if st.button("⚡ Start Practice", use_container_width=True, type="primary"):
                st.session_state.current_page = "Practice & Quiz"
                st.session_state["target_practice_topic"] = rec_topic
                st.rerun()
        else:
            if st.button("🏆 Take Challenge", use_container_width=True, type="primary"):
                st.session_state.current_page = "Practice & Quiz"
                st.session_state["target_practice_topic"] = rec_topic
                st.rerun()

    # KPI Metric Tiles
    attempts_list = get_student_attempts(st.session_state.student_id)
    avg_score = float(np.mean([a["score_percentage"] for a in attempts_list])) if attempts_list else 0.0
    mastered_count = learning_path_info["topics_mastered_count"]
    overall_mastery = learning_path_info["overall_mastery"]

    kpi1, kpi2, kpi3, kpi4 = st.columns(4)
    with kpi1:
        st.markdown(f"""
            <div class="nf-stat-card">
                <div class="nf-stat-label">Overall Mastery</div>
                <div class="nf-stat-value" style="color: #6366F1;">{overall_mastery:.1f}%</div>
                <div class="nf-stat-sub">Across 5 Syllabus Topics</div>
            </div>
        """, unsafe_allow_html=True)
    with kpi2:
        st.markdown(f"""
            <div class="nf-stat-card">
                <div class="nf-stat-label">Topics Mastered</div>
                <div class="nf-stat-value" style="color: #10B981;">{mastered_count} <span style="font-size: 1rem; color: #94A3B8;">/ 5</span></div>
                <div class="nf-stat-sub">≥ 80% Performance Benchmark</div>
            </div>
        """, unsafe_allow_html=True)
    with kpi3:
        st.markdown(f"""
            <div class="nf-stat-card">
                <div class="nf-stat-label">Average Quiz Score</div>
                <div class="nf-stat-value" style="color: #0F172A;">{avg_score:.1f}%</div>
                <div class="nf-stat-sub">{len(attempts_list)} Attempt(s) Recorded</div>
            </div>
        """, unsafe_allow_html=True)
    with kpi4:
        st.markdown(f"""
            <div class="nf-stat-card">
                <div class="nf-stat-label">Questions Solved</div>
                <div class="nf-stat-value" style="color: #8B5CF6;">{analysis['total_questions_answered']}</div>
                <div class="nf-stat-sub">Adaptive & Diagnostic</div>
            </div>
        """, unsafe_allow_html=True)

    st.write("")

    # If Brand New User (0 attempts) -> Display Helpful Onboarding State
    if len(attempts_list) == 0:
        st.markdown("""
            <div style="background: #FFFFFF; border: 1.5px dashed #CBD5E1; border-radius: 14px; padding: 2.5rem; text-align: center; margin: 1.5rem 0;">
                <div style="font-size: 2.8rem; margin-bottom: 0.5rem;">🧭</div>
                <h3 style="color: #0F172A; margin-bottom: 0.4rem;">Welcome to your NeuroForge Journey!</h3>
                <p style="color: #64748B; max-width: 650px; margin: 0 auto 1.5rem auto; font-size: 0.95rem;">
                    You haven't completed any quizzes yet. To unlock your real-time cognitive radar, knowledge-gap diagnosis, and adaptive path, take our quick 5-topic Diagnostic Assessment!
                </p>
            </div>
        """, unsafe_allow_html=True)
        col_onb1, col_onb2 = st.columns(2)
        with col_onb1:
            if st.button("📝 Take Diagnostic Assessment (Recommended)", type="primary", use_container_width=True):
                st.session_state.current_page = "Learning Assessment"
                st.rerun()
        with col_onb2:
            if st.button("⚡ Load Alex Rivera Demo Profile", use_container_width=True):
                seed_sample_student()
                st.session_state.student_id = SAMPLE_STUDENT_ID
                st.rerun()
    else:
        # Strengths & Knowledge Gaps Analysis
        topic_stats = analysis["topic_stats"]
        sorted_topics = sorted(topic_stats.items(), key=lambda x: x[1]["mastery_score"], reverse=True)
        strong_topics = [t for t, s in sorted_topics if s["mastery_score"] >= 70.0]
        weak_topics = [t for t, s in sorted_topics if s["mastery_score"] < 70.0 and s["total_attempted"] > 0]

        col_str, col_gap = st.columns(2)
        with col_str:
            st.markdown("#### 🌟 Strongest Topics")
            if strong_topics:
                for t in strong_topics:
                    score = topic_stats[t]["mastery_score"]
                    st.markdown(f"""
                        <div style="display: flex; justify-content: space-between; align-items: center; background: #F0FDF4; border: 1px solid #BBF7D0; padding: 0.65rem 1rem; border-radius: 8px; margin-bottom: 0.5rem;">
                            <span style="font-weight: 600; color: #166534;">{t}</span>
                            <span class="nf-badge nf-badge-mastered">{score:.1f}% Mastery</span>
                        </div>
                    """, unsafe_allow_html=True)
            else:
                st.info("Keep practicing to establish high-confidence strong topics.")

        with col_gap:
            st.markdown("#### ⚠️ Topics Requiring Improvement")
            if weak_topics:
                for t in weak_topics:
                    score = topic_stats[t]["mastery_score"]
                    badge_cls = "nf-badge-revision" if score < 50 else "nf-badge-progress"
                    st.markdown(f"""
                        <div style="display: flex; justify-content: space-between; align-items: center; background: #FFFBEB; border: 1px solid #FDE68A; padding: 0.65rem 1rem; border-radius: 8px; margin-bottom: 0.5rem;">
                            <span style="font-weight: 600; color: #92400E;">{t}</span>
                            <span class="nf-badge {badge_cls}">{score:.1f}% Mastery</span>
                        </div>
                    """, unsafe_allow_html=True)
            else:
                st.success("🎉 No critical knowledge gaps detected! All attempted topics meet the threshold.")

        st.write("")

        # Visual Analytics Charts
        col_chart1, col_chart2 = st.columns(2)
        with col_chart1:
            st.markdown("#### 📡 Topic Mastery Radar")
            radar_fig = create_radar_chart(topic_stats)
            st.plotly_chart(radar_fig, use_container_width=True)

        with col_chart2:
            st.markdown("#### 📊 Topic Proficiency Breakdown")
            bar_fig = create_mastery_bar_chart(topic_stats)
            st.plotly_chart(bar_fig, use_container_width=True)

        # Recent Activity Table
        st.markdown("#### 🕒 Recent Quiz Attempts & Activity")
        if attempts_list:
            history_rows = []
            for a in attempts_list[:5]:
                dt = a.get("timestamp", "")[:16].replace("T", " ")
                history_rows.append({
                    "Date & Time": dt,
                    "Assessment Type": a.get("quiz_type", "Quiz"),
                    "Score (%)": f"{a.get('score_percentage', 0):.1f}%",
                    "Questions": f"{a.get('correct_answers', 0)} / {a.get('total_questions', 0)}",
                    "Benchmark Status": "✅ Passed" if a.get("score_percentage", 0) >= 80 else "🔄 Reinforce"
                })
            st.dataframe(pd.DataFrame(history_rows), use_container_width=True, hide_index=True)

# ==============================================================================
# SECTION 2: LEARNING ASSESSMENT (DIAGNOSTIC ASSESSMENT)
# ==============================================================================
elif st.session_state.current_page == "Learning Assessment":
    st.markdown("### 📝 Diagnostic Learning Assessment")
    st.markdown("""
        Establish your empirical baseline across **Python Programming**. 
        This diagnostic evaluates all 5 core topics with 5 questions each (25 questions total).
        *Answers are strictly hidden until submission to maintain diagnostic integrity.*
    """)

    diagnostic_pool = get_diagnostic_questions(num_per_topic=5)

    # Initialize diagnostic answers in session state
    if "diag_answers" not in st.session_state:
        st.session_state.diag_answers = {}
    if "diag_submitted" not in st.session_state:
        st.session_state.diag_submitted = False
    if "diag_result" not in st.session_state:
        st.session_state.diag_result = None

    if not st.session_state.diag_submitted:
        # Group questions by topic using tabs
        topic_tabs = st.tabs([f"📌 {t}" for t in TOPICS_LIST])

        total_answered = len(st.session_state.diag_answers)
        st.progress(min(1.0, total_answered / len(diagnostic_pool)), text=f"Progress: {total_answered} of {len(diagnostic_pool)} questions answered")

        for idx, topic in enumerate(TOPICS_LIST):
            with topic_tabs[idx]:
                topic_qs = [q for q in diagnostic_pool if q["topic"] == topic]
                for q_idx, q in enumerate(topic_qs):
                    st.markdown(f"**Q{q_idx + 1}. [{q['difficulty']}] {q['concept']}**")
                    st.markdown(q["question"])

                    current_choice = st.session_state.diag_answers.get(q["id"], None)
                    chosen = st.radio(
                        label=f"Options for {q['id']}:",
                        options=list(range(len(q["options"]))),
                        format_func=lambda i, opts=q["options"]: opts[i],
                        index=current_choice if current_choice is not None else None,
                        key=f"diag_radio_{q['id']}",
                        label_visibility="collapsed"
                    )
                    if chosen is not None:
                        st.session_state.diag_answers[q["id"]] = chosen
                    st.markdown("<hr style='margin: 0.7rem 0;'>", unsafe_allow_html=True)

        col_sub, col_reset = st.columns([2, 1])
        with col_sub:
            if st.button("📤 Submit Assessment & Calculate Mastery", type="primary", use_container_width=True):
                # Calculate scores
                responses_data = []
                correct_count = 0
                topic_breakdown = {}

                for topic in TOPICS_LIST:
                    topic_breakdown[topic] = {"total": 0, "correct": 0, "accuracy": 0.0}

                for q in diagnostic_pool:
                    chosen = st.session_state.diag_answers.get(q["id"], -1)
                    is_correct = (chosen == q["correct_index"])
                    if is_correct:
                        correct_count += 1

                    top = q["topic"]
                    topic_breakdown[top]["total"] += 1
                    if is_correct:
                        topic_breakdown[top]["correct"] += 1

                    responses_data.append({
                        "question_id": q["id"],
                        "topic": q["topic"],
                        "difficulty": q["difficulty"],
                        "selected_option": chosen,
                        "correct_option": q["correct_index"],
                        "is_correct": is_correct,
                        "concept_tag": q["concept"]
                    })

                for top, data in topic_breakdown.items():
                    data["accuracy"] = round((data["correct"] / data["total"] * 100.0) if data["total"] > 0 else 0.0, 1)

                score_pct = round((correct_count / len(diagnostic_pool)) * 100.0, 1)

                # Persist to SQLite
                attempt_id = record_quiz_attempt(
                    student_id=st.session_state.student_id,
                    quiz_type="Diagnostic Assessment",
                    total_questions=len(diagnostic_pool),
                    correct_answers=correct_count,
                    score_percentage=score_pct,
                    topic_breakdown=topic_breakdown,
                    responses=responses_data
                )

                st.session_state.diag_submitted = True
                st.session_state.diag_result = {
                    "score_pct": score_pct,
                    "correct_count": correct_count,
                    "total_questions": len(diagnostic_pool),
                    "topic_breakdown": topic_breakdown,
                    "responses": responses_data
                }
                st.rerun()

        with col_reset:
            if st.button("Clear Selections", use_container_width=True):
                st.session_state.diag_answers = {}
                st.rerun()

    else:
        # Display Comprehensive Diagnostic Results
        res = st.session_state.diag_result
        st.success("🎉 Diagnostic Assessment Completed & Evaluated!")

        col_res1, col_res2 = st.columns([1.5, 2.5])
        with col_res1:
            st.metric(
                label="Overall Diagnostic Score",
                value=f"{res['score_pct']:.1f}%",
                delta=f"{res['correct_count']} of {res['total_questions']} Correct"
            )
            if res['score_pct'] >= 80:
                st.success("🏆 Advanced Proficiency demonstrated!")
            elif res['score_pct'] >= 60:
                st.info("📈 Solid foundation with targeted areas for improvement.")
            else:
                st.warning("⚠️ Foundational reinforcement recommended.")

            if st.button("🗺️ View Personalized Learning Path", type="primary", use_container_width=True):
                st.session_state.current_page = "My Learning Path"
                st.rerun()

            if st.button("🔄 Retake Diagnostic", use_container_width=True):
                st.session_state.diag_submitted = False
                st.session_state.diag_answers = {}
                st.session_state.diag_result = None
                st.rerun()

        with col_res2:
            st.markdown("#### Topic-by-Topic Performance Breakdown")
            tb_rows = []
            for t, data in res["topic_breakdown"].items():
                acc = data["accuracy"]
                if acc >= 80:
                    status_lbl = "Mastered"
                elif acc >= 60:
                    status_lbl = "In Progress"
                else:
                    status_lbl = "Needs Revision"
                tb_rows.append({
                    "Topic": t,
                    "Score": f"{data['correct']}/{data['total']}",
                    "Accuracy": f"{acc:.1f}%",
                    "Diagnosed Status": status_lbl
                })
            st.dataframe(pd.DataFrame(tb_rows), use_container_width=True, hide_index=True)

        st.markdown("<hr>", unsafe_allow_html=True)
        st.markdown("### 🔍 Question-by-Question Diagnostic Review & Explanations")

        for idx, q in enumerate(diagnostic_pool):
            resp = next((r for r in res["responses"] if r["question_id"] == q["id"]), None)
            is_corr = resp.get("is_correct") if resp else False
            chosen_idx = resp.get("selected_option") if resp else -1

            with st.expander(
                f"{'✅' if is_corr else '❌'} Q{idx + 1}: {q['topic']} — {q['concept']} ({q['difficulty']})",
                expanded=not is_corr
            ):
                st.markdown(q["question"])
                st.write("")
                for opt_idx, opt_text in enumerate(q["options"]):
                    if opt_idx == q["correct_index"]:
                        st.markdown(f"**Option {opt_idx + 1}:** `{opt_text}` ✅ *(Correct Answer)*")
                    elif opt_idx == chosen_idx:
                        st.markdown(f"**Option {opt_idx + 1}:** `{opt_text}` ❌ *(Your Choice)*")
                    else:
                        st.markdown(f"Option {opt_idx + 1}: `{opt_text}`")

                st.info(f"💡 **Conceptual Explanation:** {q['explanation']}")

# ==============================================================================
# SECTION 3: MY LEARNING PATH
# ==============================================================================
elif st.session_state.current_page == "My Learning Path":
    st.markdown("### 🗺️ My Personalized Learning Path")
    st.markdown("""
        Your adaptive curriculum is dynamically ordered based on prerequisite dependencies and your 
        diagnosed mastery scores. Topics requiring revision are prioritized to prevent downstream conceptual bottlenecks.
    """)

    rec_topic = learning_path_info["recommended_topic"]
    path_nodes = learning_path_info["path_items"]
    gaps = learning_path_info["knowledge_gaps"]

    # Active Recommendation Callout
    st.markdown(f"""
        <div class="nf-action-banner">
            <div class="nf-action-title">
                <span>📍 Current Focus:</span> <span>{rec_topic}</span>
            </div>
            <p class="nf-action-desc">{learning_path_info['recommendation_reason']}</p>
        </div>
    """, unsafe_allow_html=True)

    # Prerequisite Knowledge Gap Alerts (if any)
    if gaps:
        with st.expander("⚠️ Active Knowledge-Gap Alerts", expanded=True):
            for g in gaps:
                st.markdown(f"""
                    <div class="nf-gap-box">
                        <div class="nf-gap-title">⚠️ Knowledge Gap in '{g['topic']}' ({g['mastery_score']}% Mastery)</div>
                        <p class="nf-gap-text">
                            <strong>Prerequisite Impact:</strong> Blocks advancement in {', '.join(g['dependent_topics']) if g['dependent_topics'] else 'advanced patterns'}.<br>
                            <strong>Frequent Pitfalls:</strong> {', '.join(g['top_mistakes']) if g['top_mistakes'] else 'Core application'}.
                        </p>
                    </div>
                """, unsafe_allow_html=True)

    st.write("")
    st.markdown("#### 📚 Curriculum Sequence & Lesson Modules")

    for node in path_nodes:
        topic_name = node["topic"]
        status = node["status"]
        mastery = node["mastery_score"]
        is_rec = node["is_recommended"]

        # Badge styling
        badge_cls = {
            "Mastered": "nf-badge-mastered",
            "In Progress": "nf-badge-progress",
            "Needs Revision": "nf-badge-revision",
            "Not Started": "nf-badge-notstarted"
        }.get(status, "nf-badge-notstarted")

        card_cls = "nf-path-card-active" if is_rec else "nf-path-card"

        with st.container():
            st.markdown(f"""
                <div class="{card_cls}">
                    <div class="nf-path-header">
                        <div>
                            <span class="nf-path-step">Stage {node['step']} { '• ⭐ RECOMMENDED NOW' if is_rec else '' }</span>
                            <div class="nf-path-name">{topic_name}</div>
                        </div>
                        <span class="nf-badge {badge_cls}">{status}</span>
                    </div>
                    <div style="font-size: 0.85rem; color: #64748B; margin-bottom: 0.6rem;">
                        <strong>Rationale:</strong> {node['rationale']}
                    </div>
                </div>
            """, unsafe_allow_html=True)

            # Progress Bar for this topic
            st.progress(mastery / 100.0, text=f"Mastery: {mastery:.1f}% (Benchmark: 80%)")

            # Interactive Lesson Expander
            lesson = get_lesson(topic_name)
            if lesson:
                with st.expander(f"📖 Explore Lesson: {lesson['title']} ({lesson['estimated_minutes']} mins)", expanded=False):
                    st.caption(f"Difficulty: {lesson['difficulty']} • Prerequisites: {lesson['prerequisites']}")
                    st.markdown(f"*{lesson['summary']}*")
                    st.markdown("<hr style='margin: 0.5rem 0;'>", unsafe_allow_html=True)

                    for sec in lesson["sections"]:
                        st.markdown(f"##### {sec['title']}")
                        st.markdown(sec["content"])
                        if sec.get("code"):
                            st.code(sec["code"], language="python")

                    # Lesson Completion Control
                    col_l1, col_l2 = st.columns([2, 1])
                    with col_l1:
                        if st.button(f"✅ Mark Lesson as Completed", key=f"comp_{topic_name}"):
                            set_lesson_completed(st.session_state.student_id, topic_name, True)
                            st.success(f"Lesson for '{topic_name}' recorded as completed!")
                            st.rerun()
                    with col_l2:
                        if st.button(f"🎯 Practice {topic_name}", key=f"prac_{topic_name}", type="primary"):
                            st.session_state.current_page = "Practice & Quiz"
                            st.session_state["target_practice_topic"] = topic_name
                            st.rerun()

            st.write("")

# ==============================================================================
# SECTION 4: PRACTICE & QUIZ (ADAPTIVE PRACTICE ENGINE)
# ==============================================================================
elif st.session_state.current_page == "Practice & Quiz":
    st.markdown("### 🎯 Adaptive Practice & Drill Engine")
    st.markdown("""
        The NeuroForge adaptive engine selects questions targeting your weakest concepts, automatically
        adjusting difficulty (*Easy ➔ Medium ➔ Hard*) based on your consecutive accuracy streak.
    """)

    # Determine default topic to practice
    recommended_topic = get_recommended_practice_topic(analysis)
    if "target_practice_topic" in st.session_state and st.session_state["target_practice_topic"]:
        default_topic = st.session_state["target_practice_topic"]
    else:
        default_topic = recommended_topic

    col_top, col_diff, col_streak = st.columns([2.5, 1.5, 1.5])
    with col_top:
        active_practice_topic = st.selectbox(
            "Select Practice Topic:",
            options=TOPICS_LIST,
            index=TOPICS_LIST.index(default_topic) if default_topic in TOPICS_LIST else 0,
            key="practice_topic_selector"
        )
    with col_diff:
        if "adapt_difficulty" not in st.session_state:
            st.session_state.adapt_difficulty = "Medium"
        st.markdown(f"""
            <div style="background: #F1F5F9; padding: 0.5rem 0.8rem; border-radius: 8px; text-align: center; margin-top: 1.6rem;">
                <span style="font-size: 0.75rem; color: #64748B; font-weight: 700; text-transform: uppercase;">Difficulty Tier</span><br>
                <strong style="color: #6366F1; font-size: 1rem;">{st.session_state.adapt_difficulty}</strong>
            </div>
        """, unsafe_allow_html=True)
    with col_streak:
        if "consecutive_correct" not in st.session_state:
            st.session_state.consecutive_correct = 0
        st.markdown(f"""
            <div style="background: #ECFDF5; padding: 0.5rem 0.8rem; border-radius: 8px; text-align: center; margin-top: 1.6rem;">
                <span style="font-size: 0.75rem; color: #047857; font-weight: 700; text-transform: uppercase;">Correct Streak</span><br>
                <strong style="color: #059669; font-size: 1rem;">🔥 {st.session_state.consecutive_correct}</strong>
            </div>
        """, unsafe_allow_html=True)

    # Initialize adaptive session questions
    if "adapt_current_q" not in st.session_state or st.session_state.get("adapt_topic_cached") != active_practice_topic:
        st.session_state.adapt_used_ids = []
        st.session_state.adapt_current_q = select_adaptive_question(active_practice_topic, st.session_state.adapt_difficulty)
        st.session_state.adapt_topic_cached = active_practice_topic
        st.session_state.adapt_answered = False
        st.session_state.adapt_selected_opt = None
        st.session_state.adapt_feedback = None

    q = st.session_state.adapt_current_q

    if q:
        st.markdown(f"""
            <div style="background: #FFFFFF; border: 1px solid #E2E8F0; border-radius: 12px; padding: 1.5rem; margin: 1rem 0; box-shadow: 0 2px 6px rgba(0,0,0,0.03);">
                <div style="display: flex; justify-content: space-between; align-items: center; margin-bottom: 0.8rem;">
                    <span style="font-size: 0.85rem; font-weight: 700; color: #6366F1; text-transform: uppercase;">
                        {q['topic']} • Concept: {q['concept']}
                    </span>
                    <span class="nf-badge nf-badge-progress">{q['difficulty']}</span>
                </div>
            </div>
        """, unsafe_allow_html=True)

        st.markdown(q["question"])
        st.write("")

        # Hint Feature
        with st.expander("💡 Need a hint?", expanded=False):
            st.info(f"**Hint:** {q.get('hint', 'Review the syntax rules for this topic.')}")

        # Multiple choice radio
        selected_option = st.radio(
            "Choose your answer:",
            options=list(range(len(q["options"]))),
            format_func=lambda i, opts=q["options"]: opts[i],
            index=st.session_state.adapt_selected_opt,
            disabled=st.session_state.adapt_answered,
            key=f"adapt_opt_{q['id']}"
        )

        col_act1, col_act2 = st.columns([1.5, 2])
        with col_act1:
            if not st.session_state.adapt_answered:
                if st.button("Check Answer", type="primary", use_container_width=True):
                    is_correct = (selected_option == q["correct_index"])
                    st.session_state.adapt_answered = True
                    st.session_state.adapt_selected_opt = selected_option

                    if is_correct:
                        st.session_state.consecutive_correct += 1
                        prev_diff = st.session_state.adapt_difficulty
                        st.session_state.adapt_difficulty = adjust_difficulty(prev_diff, st.session_state.consecutive_correct, 0)
                        diff_msg = f" (Promoted to {st.session_state.adapt_difficulty}!)" if prev_diff != st.session_state.adapt_difficulty else ""
                        st.session_state.adapt_feedback = {
                            "status": "correct",
                            "message": f"🎉 **Spot on!** That is correct!{diff_msg}",
                            "explanation": q["explanation"]
                        }
                    else:
                        st.session_state.consecutive_correct = 0
                        prev_diff = st.session_state.adapt_difficulty
                        st.session_state.adapt_difficulty = adjust_difficulty(prev_diff, 0, 1)
                        diff_msg = f" (Stepping down to {st.session_state.adapt_difficulty} for reinforcement)" if prev_diff != st.session_state.adapt_difficulty else ""
                        st.session_state.adapt_feedback = {
                            "status": "incorrect",
                            "message": f"❌ **Not quite.**{diff_msg}",
                            "explanation": q["explanation"]
                        }

                    # Persist response to SQLite
                    record_quiz_attempt(
                        student_id=st.session_state.student_id,
                        quiz_type=f"Adaptive Practice: {q['topic']}",
                        total_questions=1,
                        correct_answers=1 if is_correct else 0,
                        score_percentage=100.0 if is_correct else 0.0,
                        topic_breakdown={q["topic"]: {"total": 1, "correct": 1 if is_correct else 0, "accuracy": 100.0 if is_correct else 0.0}},
                        responses=[{
                            "question_id": q["id"],
                            "topic": q["topic"],
                            "difficulty": q["difficulty"],
                            "selected_option": selected_option,
                            "correct_option": q["correct_index"],
                            "is_correct": is_correct,
                            "concept_tag": q["concept"]
                        }]
                    )
                    st.rerun()

            else:
                if st.button("Next Adaptive Question ➔", type="primary", use_container_width=True):
                    st.session_state.adapt_used_ids.append(q["id"])
                    st.session_state.adapt_current_q = select_adaptive_question(
                        active_practice_topic,
                        st.session_state.adapt_difficulty,
                        exclude_ids=st.session_state.adapt_used_ids
                    )
                    st.session_state.adapt_answered = False
                    st.session_state.adapt_selected_opt = None
                    st.session_state.adapt_feedback = None
                    st.rerun()

        # Display Feedback
        if st.session_state.adapt_feedback:
            fb = st.session_state.adapt_feedback
            if fb["status"] == "correct":
                st.success(fb["message"])
            else:
                st.error(fb["message"])
            st.info(f"💡 **Explanation:** {fb['explanation']}")
    else:
        st.info("No questions available for this topic.")

# ==============================================================================
# SECTION 5: AI LEARNING ASSISTANT
# ==============================================================================
elif st.session_state.current_page == "AI Learning Assistant":
    st.markdown("### 🤖 NeuroForge AI Learning Assistant")
    st.markdown("""
        Your personalized AI programming mentor. Context-aware of your current skill level, 
        diagnosed weak topics, and active learning goals. Works **100% offline** with built-in 
        pedagogical intelligence and connects to LLM APIs when configured.
    """)

    weak_topics_list = [g["topic"] for g in learning_path_info["knowledge_gaps"]]

    # Suggested Prompts Chips
    st.caption("QUICK QUESTIONS:")
    chip_col1, chip_col2, chip_col3 = st.columns(3)
    preset_query = None
    with chip_col1:
        if st.button("🔁 Explain loops with an example", use_container_width=True):
            preset_query = "Explain loops using a simple example."
    with chip_col2:
        if st.button("⚖️ Difference between list and tuple", use_container_width=True):
            preset_query = "What is the difference between a list and a tuple in Python?"
    with chip_col3:
        if st.button("🎯 Give me a practice challenge", use_container_width=True):
            preset_query = "Give me a practice question about functions."

    chip_col4, chip_col5, chip_col6 = st.columns(3)
    with chip_col4:
        if st.button("🐞 Debug IndexError vs KeyError", use_container_width=True):
            preset_query = "Why is my Python code producing IndexError and how to avoid it?"
    with chip_col5:
        if st.button("⚠️ Mutable default argument trap", use_container_width=True):
            preset_query = "Explain the mutable default argument trap in Python functions."
    with chip_col6:
        if st.button("⚖️ Difference between == and is", use_container_width=True):
            preset_query = "What is the difference between == and is in Python?"

    # Load persistent chat history from SQLite
    history_messages = get_chat_history(st.session_state.student_id)

    # Render Chat History
    for msg in history_messages:
        with st.chat_message(msg["role"]):
            st.markdown(msg["content"])

    # Chat Input
    user_input = st.chat_input("Ask about Python syntax, errors, concepts, or practice problems...")
    prompt_to_run = preset_query or user_input

    if prompt_to_run:
        # Display user message
        with st.chat_message("user"):
            st.markdown(prompt_to_run)
        save_chat_message(st.session_state.student_id, "user", prompt_to_run)

        # Generate contextual AI response
        with st.chat_message("assistant"):
            with st.spinner("NeuroForge AI is analyzing your query..."):
                ai_reply = generate_ai_response(
                    user_prompt=prompt_to_run,
                    student_profile=student,
                    weak_topics=weak_topics_list,
                    api_key=st.session_state.api_key
                )
                st.markdown(ai_reply)
                save_chat_message(st.session_state.student_id, "assistant", ai_reply)
        st.rerun()

# ==============================================================================
# SECTION 6: PROGRESS ANALYTICS
# ==============================================================================
elif st.session_state.current_page == "Progress Analytics":
    st.markdown("### 📈 Comprehensive Progress & ML Analytics")
    st.markdown("""
        Deep quantitative metrics tracking cognitive growth, difficulty calibration, 
        and predictive machine learning estimates powered by **scikit-learn**.
    """)

    attempts = get_student_attempts(st.session_state.student_id)
    topic_stats = analysis["topic_stats"]
    overall_acc = float(np.mean([t["accuracy"] for t in topic_stats.values()]))
    recent_acc = float(np.mean([t["recent_accuracy"] for t in topic_stats.values()]))
    total_q = analysis["total_questions_answered"]

    # Machine Learning Section
    st.markdown("#### 🧠 Scikit-Learn Predictive Intelligence")
    col_ml1, col_ml2 = st.columns(2)

    with col_ml1:
        # 1. Readiness Predictor Model
        pred = readiness_model.predict_readiness(
            overall_acc=overall_acc,
            recent_acc=recent_acc,
            total_questions=total_q,
            streak_days=streak_days,
            prereq_mastery=overall_acc
        )
        st.markdown(f"""
            <div style="background: #FFFFFF; border: 1px solid #E2E8F0; border-radius: 12px; padding: 1.25rem; box-shadow: 0 2px 6px rgba(0,0,0,0.03);">
                <div style="font-size: 0.8rem; font-weight: 700; color: #64748B; text-transform: uppercase;">ML Assessment Readiness Score</div>
                <div style="font-size: 2.2rem; font-weight: 800; color: {pred['badge_color']};">{pred['readiness_score']}%</div>
                <div style="font-weight: 600; color: #1E293B; margin-top: 0.2rem;">{pred['category']}</div>
                <p style="font-size: 0.85rem; color: #64748B; margin-top: 0.4rem; margin-bottom: 0.8rem;">{pred['message']}</p>
                <div style="font-size: 0.75rem; font-weight: 700; color: #94A3B8; text-transform: uppercase;">Contributing Features:</div>
            </div>
        """, unsafe_allow_html=True)
        for f in pred["factors"]:
            st.caption(f"• **{f['factor']}**: {f['score']} ({f['impact']})")

    with col_ml2:
        # 2. Learning Persona Classifier (K-Means)
        persona = persona_model.classify_persona(accuracy=overall_acc, total_questions=total_q, streak=streak_days)
        st.markdown(f"""
            <div style="background: #FFFFFF; border: 1px solid #E2E8F0; border-radius: 12px; padding: 1.25rem; box-shadow: 0 2px 6px rgba(0,0,0,0.03);">
                <div style="font-size: 0.8rem; font-weight: 700; color: #64748B; text-transform: uppercase;">Learner Archetype (K-Means Clustering)</div>
                <div style="font-size: 1.6rem; font-weight: 800; color: {persona['color']};">{persona['name']}</div>
                <div style="font-weight: 600; color: #1E293B; margin-top: 0.2rem;">{persona['tagline']}</div>
                <p style="font-size: 0.85rem; color: #64748B; margin-top: 0.5rem; line-height: 1.45;">
                    💡 <strong>Pedagogical Strategy:</strong><br>{persona['recommendation']}
                </p>
            </div>
        """, unsafe_allow_html=True)

    st.write("")
    st.markdown("<hr style='margin: 1rem 0;'>", unsafe_allow_html=True)

    # Visualization Row 1
    col_c1, col_c2 = st.columns(2)
    with col_c1:
        st.markdown("#### 📈 Score Progression Over Time")
        trend_fig = create_progress_trend_chart(attempts)
        st.plotly_chart(trend_fig, use_container_width=True)

    with col_c2:
        st.markdown("#### 🎯 Difficulty Tier Accuracy")
        diff_fig = create_difficulty_breakdown_chart(topic_stats)
        st.plotly_chart(diff_fig, use_container_width=True)

    # Concept Misconceptions Table
    st.markdown("#### 🔍 Recurrent Concept Misconceptions Detected")
    misconceptions = []
    for topic, data in topic_stats.items():
        for concept, err_count in data["mistakes_by_concept"].items():
            if err_count > 0:
                misconceptions.append({
                    "Topic": topic,
                    "Concept Tag": concept,
                    "Errors Recorded": err_count,
                    "Recommendation": f"Review {topic} lesson and test on '{concept}'"
                })

    if misconceptions:
        st.dataframe(pd.DataFrame(misconceptions), use_container_width=True, hide_index=True)
    else:
        st.success("No recurring mistakes identified. Accurate concept retention across all questions!")

# ==============================================================================
# SECTION 7: PROFILE & SETTINGS
# ==============================================================================
elif st.session_state.current_page == "Profile & Settings":
    st.markdown("### ⚙️ Profile & Platform Settings")
    st.markdown("Manage your learning preferences, hackathon demo seeds, and export performance audits.")

    with st.form("profile_form"):
        st.markdown("#### 👤 Student Information")
        p_name = st.text_input("Full Name:", value=student["name"])
        p_goal = st.selectbox(
            "Primary Learning Goal:",
            options=[
                "Master Python Fundamentals",
                "Ace Technical Coding Interviews",
                "Python for AI & Machine Learning",
                "Build Web & Automation Projects",
                "University Exam Preparation"
            ],
            index=0 if student.get("learning_goal") not in [
                "Master Python Fundamentals",
                "Ace Technical Coding Interviews",
                "Python for AI & Machine Learning",
                "Build Web & Automation Projects",
                "University Exam Preparation"
            ] else [
                "Master Python Fundamentals",
                "Ace Technical Coding Interviews",
                "Python for AI & Machine Learning",
                "Build Web & Automation Projects",
                "University Exam Preparation"
            ].index(student["learning_goal"])
        )
        p_level = st.select_slider(
            "Current Self-Assessed Knowledge Level:",
            options=["Beginner", "Intermediate", "Advanced"],
            value=student["knowledge_level"]
        )
        p_format = st.radio(
            "Preferred Learning Format:",
            options=["Practice", "Examples", "Text"],
            index=["Practice", "Examples", "Text"].index(student.get("preferred_format", "Practice")),
            horizontal=True
        )
        p_interests = st.multiselect(
            "Topics of Primary Interest:",
            options=TOPICS_LIST,
            default=student.get("topics_of_interest", [])
        )

        if st.form_submit_button("Save Profile Changes", type="primary"):
            save_or_update_student(
                student_id=st.session_state.student_id,
                name=p_name,
                learning_goal=p_goal,
                knowledge_level=p_level,
                preferred_format=p_format,
                topics_of_interest=p_interests,
                is_sample=student.get("is_sample", 0)
            )
            st.success("Profile successfully saved in SQLite database!")
            st.rerun()

    st.write("")
    st.markdown("<hr style='margin: 1.5rem 0;'>", unsafe_allow_html=True)

    st.markdown("#### 🛠️ Hackathon Demonstration & Data Management")
    c_d1, c_d2 = st.columns(2)
    with c_d1:
        st.markdown("##### ⚡ Pre-populated Demo Profile")
        st.caption("Resets or seeds 'Alex Rivera' with realistic knowledge gaps in Loops & Dictionaries for judges.")
        if st.button("Load Demo Profile (Alex Rivera)", use_container_width=True):
            seed_sample_student()
            st.session_state.student_id = SAMPLE_STUDENT_ID
            st.success("Loaded Alex Rivera demo profile!")
            st.rerun()

    with c_d2:
        st.markdown("##### 🧹 Reset Active Student History")
        st.caption("Clears all attempts, responses, and streaks for the active student to test fresh onboarding.")
        if st.button("Reset Current Student Data", use_container_width=True):
            reset_student_data(st.session_state.student_id)
            st.warning("Current student data reset!")
            st.rerun()

    st.write("")
    st.markdown("#### 📥 Export Student Learning Portfolio")
    export_payload = {
        "student": student,
        "mastery_analysis": analysis,
        "learning_path": learning_path_info,
        "quiz_history": get_student_attempts(st.session_state.student_id)
    }
    st.download_button(
        label="Download Full Learning Audit (JSON)",
        data=json.dumps(export_payload, indent=2),
        file_name=f"neuroforge_{st.session_state.student_id}_audit.json",
        mime="application/json",
        use_container_width=True
    )
