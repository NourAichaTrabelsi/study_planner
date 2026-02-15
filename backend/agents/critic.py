"""
Critic Agent: flags unrealistic plans and decides if the roadmap is approved.
"""
import json
from typing import Any

from langchain_core.messages import HumanMessage, SystemMessage
from langchain_core.output_parsers import StrOutputParser

from llm import get_llm
from state import StudyPlanState

CRITIC_SYSTEM = """You are a Critic Agent. You review the full pipeline: curriculum proposal + time validation.

Your job: decide if the plan is realistic and approved, or should be revised.

Consider:
- Is the curriculum coherent and well-ordered?
- Did the Time Estimation Agent flag feasibility issues?
- Are there too many topics for the time available?
- Is the plan actionable (clear milestones)?

Output JSON only (no markdown):
{
  "feedback": "2-4 sentence overall critique",
  "issues": ["list", "of", "specific", "issues"] or [],
  "approved": true or false
}

Set approved to false if there are serious issues (infeasible schedule, vague plan, or major time concerns). Set approved to true only when the plan is realistic and actionable."""


def critic_agent(state: StudyPlanState) -> dict[str, Any]:
    llm = get_llm(temperature=0.2)
    proposal = state.get("curriculum_proposal", "")
    phases = state.get("curriculum_phases", [])
    time_estimate = state.get("time_estimate", "")
    feasible = state.get("feasible", True)
    time_concerns = state.get("time_concerns", [])

    phases_str = json.dumps(phases, indent=2) if phases else "N/A"

    prompt = f"""Review this study plan.

Curriculum: {proposal}

Phases: {phases_str}

Time Estimation verdict: {time_estimate}
Feasible: {feasible}
Time concerns: {time_concerns}

Return only valid JSON (no markdown)."""

    chain = llm | StrOutputParser()
    raw = chain.invoke(
        [SystemMessage(content=CRITIC_SYSTEM), HumanMessage(content=prompt)]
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
            "feedback": raw[:400],
            "issues": [],
            "approved": feasible,
        }

    approved = data.get("approved", feasible and len(data.get("issues", [])) == 0)
    return {
        "critic_feedback": data.get("feedback", ""),
        "issues": data.get("issues", []),
        "approved": approved,
    }
