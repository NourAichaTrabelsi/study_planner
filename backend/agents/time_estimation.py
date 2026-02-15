"""
Time Estimation Agent: validates whether the proposed schedule is feasible.
"""
import json
from typing import Any

from langchain_core.messages import HumanMessage, SystemMessage
from langchain_core.output_parsers import StrOutputParser

from llm import get_llm
from state import StudyPlanState

TIME_ESTIMATION_SYSTEM = """You are a Time Estimation Agent. You validate whether a proposed study plan is feasible given the student's available time.

Given:
- The curriculum proposal (phases, suggested hours)
- Available hours per week
- Time constraint (weeks or deadline)

Output JSON only (no markdown):
{
  "summary": "1-2 sentence feasibility verdict",
  "total_estimated_hours": number,
  "feasible": true or false,
  "concerns": ["list", "of", "concerns"] or [],
  "suggestions": ["optional adjustments if not feasible"]
}

Be strict: if total_estimated_hours > (available_hours_per_week * weeks), set feasible to false and add concerns."""


def time_estimation_agent(state: StudyPlanState) -> dict[str, Any]:
    llm = get_llm(temperature=0.2)
    proposal = state.get("curriculum_proposal", "")
    phases = state.get("curriculum_phases", [])
    hours_per_week = state.get("available_hours_per_week", 10)
    weeks_str = state.get("weeks_or_deadline", "8 weeks")
    total_proposed = state.get("total_estimated_hours", 0)

    phases_str = json.dumps(phases, indent=2) if phases else "Not specified"

    prompt = f"""Validate this study plan.

Curriculum overview: {proposal}

Phases (with suggested hours):
{phases_str}

Total suggested hours in plan: {total_proposed}
Available hours per week: {hours_per_week}
Time constraint: {weeks_str}

Return only valid JSON (no markdown)."""

    chain = llm | StrOutputParser()
    raw = chain.invoke(
        [SystemMessage(content=TIME_ESTIMATION_SYSTEM), HumanMessage(content=prompt)]
    )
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
            "summary": raw[:300],
            "total_estimated_hours": total_proposed,
            "feasible": True,
            "concerns": [],
            "suggestions": [],
        }

    return {
        "time_estimate": data.get("summary", ""),
        "total_estimated_hours": data.get("total_estimated_hours", total_proposed),
        "feasible": data.get("feasible", True),
        "time_concerns": data.get("concerns", []),
    }
