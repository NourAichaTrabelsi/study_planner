"""
Shared state schema for the study plan multi-agent workflow.
"""
from typing import TypedDict


class StudyPlanState(TypedDict, total=False):
    """State passed between Curriculum, Time Estimation, and Critic agents."""

    # Input
    topic: str
    available_hours_per_week: float
    weeks_or_deadline: str  # e.g. "8 weeks" or "by March 1"
    current_level: str  # e.g. "beginner", "intermediate"

    # Curriculum Agent output
    curriculum_proposal: str
    curriculum_phases: list  # [{name, topics[], suggested_hours}]

    # Time Estimation Agent output
    time_estimate: str
    total_estimated_hours: float
    feasible: bool
    time_concerns: list

    # Critic Agent output
    critic_feedback: str
    issues: list
    approved: bool

    # Meta
    revision: int
    max_revisions: int
