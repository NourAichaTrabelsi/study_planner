"""
LangGraph workflow: Curriculum -> Time Estimation -> Critic -> (revise or end).
"""
from langgraph.graph import END, StateGraph
from langgraph.checkpoint.memory import MemorySaver

from state import StudyPlanState
from agents import curriculum_agent, time_estimation_agent, critic_agent

MAX_REVISIONS = 2


def _route_after_critic(state: StudyPlanState) -> str:
    """If critic did not approve and we have revisions left, loop to curriculum; else end."""
    approved = state.get("approved", False)
    revision = state.get("revision", 0)
    max_revisions = state.get("max_revisions", MAX_REVISIONS)
    if not approved and revision < max_revisions:
        return "revise"
    return "end"


def _increment_revision(state: StudyPlanState) -> dict:
    """Increment revision when looping back so we eventually stop after max_revisions."""
    rev = state.get("revision", 0)
    return {"revision": rev + 1}


def build_study_plan_graph():
    workflow = StateGraph(StudyPlanState)

    workflow.add_node("curriculum", curriculum_agent)
    workflow.add_node("time_estimation", time_estimation_agent)
    workflow.add_node("critic", critic_agent)
    workflow.add_node("revise", _increment_revision)

    workflow.set_entry_point("curriculum")
    workflow.add_edge("curriculum", "time_estimation")
    workflow.add_edge("time_estimation", "critic")
    workflow.add_conditional_edges(
        "critic", _route_after_critic, {"revise": "revise", "end": END}
    )
    workflow.add_edge("revise", "curriculum")

    memory = MemorySaver()
    return workflow.compile(checkpointer=memory)