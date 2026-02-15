"""
Curriculum Agent: proposes a learning roadmap (phases, topics, suggested hours).
"""
import json
from typing import Any

from langchain_core.messages import HumanMessage, SystemMessage
from langchain_core.output_parsers import StrOutputParser

from llm import get_llm
from state import StudyPlanState

CURRICULUM_SYSTEM = """You are a Curriculum Agent. Your job is to propose a realistic learning roadmap for a student.

Given:
- Topic/subject to learn
- Student's current level (e.g. beginner, intermediate)
- Available hours per week they can study
- Time constraint (e.g. "8 weeks" or "by March 1")

Output a structured learning plan as JSON with this exact structure (no extra fields):
{
  "overview": "1-2 sentence summary of the roadmap",
  "phases": [
    {
      "name": "Phase name",
      "topics": ["topic1", "topic2"],
      "suggested_hours": number,
      "rationale": "brief why this order"
    }
  ],
  "total_suggested_hours": number
}

Be realistic: match total hours to (available_hours_per_week * number of weeks). Prefer clarity and feasibility over ambition."""


def curriculum_agent(state: StudyPlanState) -> dict[str, Any]:
    llm = get_llm(temperature=0.4)
    topic = state["topic"]
    hours_per_week = state.get("available_hours_per_week", 10)
    weeks = state.get("weeks_or_deadline", "8 weeks")
    level = state.get("current_level", "beginner")

    prompt = f"""Create a study roadmap.

Topic: {topic}
Current level: {level}
Available hours per week: {hours_per_week}
Time constraint: {weeks}

Return only valid JSON (no markdown code blocks)."""

    chain = llm | StrOutputParser()
    raw = chain.invoke(
        [SystemMessage(content=CURRICULUM_SYSTEM), HumanMessage(content=prompt)]
    )
    # Strip markdown code fence if present
    text = raw.strip()
    if text.startswith("```"):
        lines = text.split("\n")
        if lines[0].startswith("```"):
            lines = lines[1:]
        if lines and lines[-1].strip() == "```":
            lines = lines[:-1]
        text = "\n".join(lines)

    try:
        data = json.loads(text)
    except json.JSONDecodeError:
        data = {
            "overview": text[:500],
            "phases": [],
            "total_suggested_hours": hours_per_week * 8,
        }

    phases = data.get("phases", [])
    total = data.get("total_suggested_hours", 0)

    return {
        "curriculum_proposal": data.get("overview", raw[:1000]),
        "curriculum_phases": phases,
        "total_estimated_hours": total,
    }
