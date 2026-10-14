"""
NeuroForge Plotly Visualizations
Provides charts for student mastery, radar comparisons, progress trends,
and cognitive diagnostic heatmaps using the Navy/Slate/Violet color palette.
"""

import plotly.graph_objects as go
import plotly.express as px
from typing import Dict, List, Any

# NeuroForge Color Palette
COLOR_NAVY = "#0F172A"
COLOR_SLATE = "#1E293B"
COLOR_VIOLET = "#6366F1"
COLOR_PURPLE_LIGHT = "#A5B4FC"
COLOR_ACCENT = "#8B5CF6"
COLOR_GREEN = "#10B981"
COLOR_AMBER = "#F59E0B"
COLOR_ROSE = "#EF4444"
COLOR_BG_CARD = "#FFFFFF"

def get_status_color(score: float) -> str:
    if score >= 80.0:
        return COLOR_GREEN
    elif score >= 60.0:
        return COLOR_VIOLET
    else:
        return COLOR_AMBER

def create_radar_chart(topic_stats: Dict[str, Any]) -> go.Figure:
    """Radar (Spider) chart comparing mastery across all 5 syllabus topics."""
    topics = list(topic_stats.keys())
    scores = [topic_stats[t]["mastery_score"] for t in topics]

    # Close the radar polygon
    radar_topics = topics + [topics[0]]
    radar_scores = scores + [scores[0]]

    fig = go.Figure()

    # Target Benchmark line at 80%
    fig.add_trace(go.Scatterpolar(
        r=[80] * len(radar_topics),
        theta=radar_topics,
        mode="lines",
        name="Mastery Goal (80%)",
        line=dict(color="rgba(16, 185, 129, 0.4)", width=1.5, dash="dash")
    ))

    # Student Actual Mastery
    fig.add_trace(go.Scatterpolar(
        r=radar_scores,
        theta=radar_topics,
        fill="toself",
        name="Your Mastery",
        fillcolor="rgba(99, 102, 241, 0.25)",
        line=dict(color=COLOR_VIOLET, width=2.5),
        marker=dict(size=6, color=COLOR_ACCENT)
    ))

    fig.update_layout(
        polar=dict(
            radialaxis=dict(
                visible=True,
                range=[0, 100],
                tickfont=dict(size=10, color="#64748B"),
                gridcolor="#E2E8F0"
            ),
            angularaxis=dict(
                tickfont=dict(size=11, color="#1E293B", family="sans-serif"),
                gridcolor="#E2E8F0"
            ),
            bgcolor="rgba(248, 250, 252, 0.5)"
        ),
        showlegend=True,
        legend=dict(orientation="h", yanchor="bottom", y=-0.2, xanchor="center", x=0.5),
        margin=dict(l=40, r=40, t=20, b=30),
        height=320,
        paper_bgcolor="rgba(0,0,0,0)",
        plot_bgcolor="rgba(0,0,0,0)"
    )
    return fig

def create_mastery_bar_chart(topic_stats: Dict[str, Any]) -> go.Figure:
    """Horizontal bar chart displaying topic mastery scores with status color-coding."""
    topics = list(topic_stats.keys())
    scores = [topic_stats[t]["mastery_score"] for t in topics]
    colors = [get_status_color(s) for s in scores]

    fig = go.Figure(go.Bar(
        x=scores,
        y=topics,
        orientation="h",
        marker=dict(color=colors, line=dict(width=0)),
        text=[f"{s:.1f}%" for s in scores],
        textposition="inside",
        insidetextanchor="end",
        textfont=dict(color="#FFFFFF", size=12, family="sans-serif")
    ))

    # Add vertical benchmark line at 80%
    fig.add_vline(x=80, line_dash="dash", line_color=COLOR_GREEN, annotation_text="80% Mastered", annotation_position="top right")

    fig.update_layout(
        xaxis=dict(
            range=[0, 105],
            title="Mastery Percentage (%)",
            gridcolor="#F1F5F9",
            title_font=dict(size=11, color="#64748B")
        ),
        yaxis=dict(
            autorange="reversed",
            tickfont=dict(size=11, color="#1E293B")
        ),
        margin=dict(l=10, r=20, t=20, b=20),
        height=280,
        paper_bgcolor="rgba(0,0,0,0)",
        plot_bgcolor="rgba(0,0,0,0)"
    )
    return fig

def create_progress_trend_chart(attempts: List[Dict[str, Any]]) -> go.Figure:
    """Line and scatter plot tracking score progression over quiz attempts."""
    if not attempts:
        fig = go.Figure()
        fig.update_layout(
            annotations=[dict(text="No quiz history yet. Take a quiz to see your progress trend!", showarrow=False, font=dict(size=13, color="#64748B"))],
            height=280,
            paper_bgcolor="rgba(0,0,0,0)",
            plot_bgcolor="rgba(0,0,0,0)"
        )
        return fig

    # Reverse to chronological order
    chronological = list(reversed(attempts))
    labels = [f"#{i+1} ({a.get('quiz_type', 'Quiz')[:12]})" for i, a in enumerate(chronological)]
    scores = [a.get("score_percentage", 0.0) for a in chronological]

    fig = go.Figure()

    # Mastery benchmark zone
    fig.add_hline(y=80, line_dash="dot", line_color=COLOR_GREEN, annotation_text="Mastery (80%)", annotation_position="bottom right")

    # Score line
    fig.add_trace(go.Scatter(
        x=labels,
        y=scores,
        mode="lines+markers",
        name="Score",
        line=dict(color=COLOR_VIOLET, width=3),
        marker=dict(size=9, color=COLOR_NAVY, line=dict(color="#FFFFFF", width=2)),
        fill="tozeroy",
        fillcolor="rgba(99, 102, 241, 0.1)"
    ))

    fig.update_layout(
        yaxis=dict(
            range=[0, 105],
            title="Score (%)",
            gridcolor="#F1F5F9",
            title_font=dict(size=11, color="#64748B")
        ),
        xaxis=dict(
            gridcolor="#F1F5F9",
            tickfont=dict(size=10, color="#64748B")
        ),
        margin=dict(l=20, r=20, t=20, b=20),
        height=280,
        paper_bgcolor="rgba(0,0,0,0)",
        plot_bgcolor="rgba(0,0,0,0)"
    )
    return fig

def create_difficulty_breakdown_chart(topic_stats: Dict[str, Any]) -> go.Figure:
    """Grouped bar chart showing accuracy across Easy, Medium, and Hard tiers."""
    difficulties = ["Easy", "Medium", "Hard"]
    totals = {"Easy": 0, "Medium": 0, "Hard": 0}
    corrects = {"Easy": 0, "Medium": 0, "Hard": 0}

    for topic, data in topic_stats.items():
        diff_dict = data.get("difficulty_accuracy", {})
        for d in difficulties:
            totals[d] += diff_dict.get(d, {}).get("total", 0)
            corrects[d] += diff_dict.get(d, {}).get("correct", 0)

    accuracies = []
    for d in difficulties:
        acc = (corrects[d] / totals[d] * 100.0) if totals[d] > 0 else 0.0
        accuracies.append(round(acc, 1))

    colors = [COLOR_GREEN, COLOR_VIOLET, COLOR_ACCENT]

    fig = go.Figure(go.Bar(
        x=difficulties,
        y=accuracies,
        marker=dict(color=colors),
        text=[f"{acc}% ({corrects[d]}/{totals[d]})" for acc, d in zip(accuracies, difficulties)],
        textposition="outside",
        textfont=dict(size=11, color="#1E293B")
    ))

    fig.update_layout(
        yaxis=dict(
            range=[0, 115],
            title="Accuracy (%)",
            gridcolor="#F1F5F9",
            title_font=dict(size=11, color="#64748B")
        ),
        xaxis=dict(
            title="Question Difficulty Tier",
            tickfont=dict(size=12, color="#1E293B")
        ),
        margin=dict(l=20, r=20, t=30, b=20),
        height=280,
        paper_bgcolor="rgba(0,0,0,0)",
        plot_bgcolor="rgba(0,0,0,0)"
    )
    return fig

def create_gauge_chart(score: float, title: str = "Overall Mastery") -> go.Figure:
    """Gauge indicator for overall proficiency."""
    fig = go.Figure(go.Indicator(
        mode="gauge+number",
        value=score,
        title={'text': title, 'font': {'size': 14, 'color': '#1E293B'}},
        number={'suffix': "%", 'font': {'size': 26, 'color': '#0F172A'}},
        gauge={
            'axis': {'range': [0, 100], 'tickwidth': 1, 'tickcolor': "#CBD5E1"},
            'bar': {'color': COLOR_VIOLET, 'thickness': 0.3},
            'bgcolor': "white",
            'borderwidth': 1,
            'bordercolor': "#E2E8F0",
            'steps': [
                {'range': [0, 60], 'color': 'rgba(239, 68, 68, 0.15)'},
                {'range': [60, 80], 'color': 'rgba(245, 158, 11, 0.15)'},
                {'range': [80, 100], 'color': 'rgba(16, 185, 129, 0.2)'}
            ],
            'threshold': {
                'line': {'color': COLOR_GREEN, 'width': 3},
                'thickness': 0.8,
                'value': 80
            }
        }
    ))
    fig.update_layout(
        margin=dict(l=20, r=20, t=40, b=20),
        height=200,
        paper_bgcolor="rgba(0,0,0,0)"
    )
    return fig
