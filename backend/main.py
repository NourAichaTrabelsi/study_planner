"""
FastAPI app: multi-agent study plan generator.
POST /generate: run the LangGraph workflow and return the validated plan.
"""
from fastapi import FastAPI, HTTPException
from fastapi.middleware.cors import CORSMiddleware
from pydantic import BaseModel, Field

from graph import build_study_plan_graph

app = FastAPI(
    title="Study Plan Multi-Agent API",
    description="Curriculum + Time Estimation + Critic agents produce a validated study plan.",
)

app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)


class GenerateRequest(BaseModel):
    topic: str = Field(..., description="Subject or topic to learn")
    available_hours_per_week: float = Field(10.0, ge=0.5, le=80, description="Hours per week for study")
    weeks_or_deadline: str = Field("8 weeks", description="e.g. '8 weeks' or 'by March 1'")
    current_level: str = Field("beginner", description="e.g. beginner, intermediate")
    max_revisions: int = Field(2, ge=0, le=5, description="Max revision loops if critic rejects")


class GenerateResponse(BaseModel):
    topic: str
    curriculum_proposal: str
    curriculum_phases: list[dict]
    time_estimate: str
    total_estimated_hours: float
    feasible: bool
    time_concerns: list[str]
    critic_feedback: str
    approved: bool
    issues: list[str]
    revision: int


@app.get("/health")
def health():
    return {"status": "ok"}


@app.post("/generate", response_model=GenerateResponse)
def generate_plan(req: GenerateRequest):
    graph = build_study_plan_graph()
    initial: dict = {
        "topic": req.topic,
        "available_hours_per_week": req.available_hours_per_week,
        "weeks_or_deadline": req.weeks_or_deadline,
        "current_level": req.current_level,
        "revision": 0,
        "max_revisions": req.max_revisions,
    }
    config = {"configurable": {"thread_id": "default"}}
    try:
        final_state = graph.invoke(initial, config)
    except Exception as e:
        raise HTTPException(status_code=500, detail=f"Workflow error: {str(e)}") from e

    if not final_state:
        raise HTTPException(status_code=500, detail="No final state returned")

    return GenerateResponse(
        topic=final_state.get("topic", req.topic),
        curriculum_proposal=final_state.get("curriculum_proposal", ""),
        curriculum_phases=final_state.get("curriculum_phases", []),
        time_estimate=final_state.get("time_estimate", ""),
        total_estimated_hours=final_state.get("total_estimated_hours", 0),
        feasible=final_state.get("feasible", True),
        time_concerns=final_state.get("time_concerns", []),
        critic_feedback=final_state.get("critic_feedback", ""),
        approved=final_state.get("approved", False),
        issues=final_state.get("issues", []),
        revision=final_state.get("revision", 0),
    )
