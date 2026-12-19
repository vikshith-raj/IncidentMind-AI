
import os
import uuid
from typing import Literal

from dotenv import load_dotenv
from fastapi import FastAPI, HTTPException
from fastapi.middleware.cors import CORSMiddleware
from groq import Groq
from pydantic import BaseModel

from memory.hindsight_manager import store_incident, recall_incidents

load_dotenv()

app = FastAPI(
    title="IncidentMind AI",
    description="AI-powered Production Incident Investigation Agent",
    version="1.0.0",
)

app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],
    allow_methods=["*"],
    allow_headers=["*"],
)

api_key = os.getenv("GROQ_API_KEY")
groq_client = Groq(api_key=api_key) if api_key else None
MODEL = os.getenv("GROQ_MODEL", "openai/gpt-oss-120b")

# Temporary session storage for pending engineer feedback.
pending_incidents = {}


class IncidentRequest(BaseModel):
    logs: str


class FeedbackRequest(BaseModel):
    incident_id: str
    outcome: Literal["successful", "unsuccessful"]
    notes: str = ""


@app.get("/")
def home():
    return {
        "message": "Welcome to IncidentMind AI",
        "status": "Running"
    }


@app.get("/health")
def health():
    return {
        "status": "healthy",
        "groq_configured": groq_client is not None,
        "hindsight_url": "http://localhost:8888"
    }


@app.post("/analyze")
def analyze_incident(request: IncidentRequest):

    if not groq_client:
        raise HTTPException(
            status_code=500,
            detail="Groq API key is missing. Check backend/.env."
        )

    logs = request.logs.strip()

    if not logs:
        raise HTTPException(
            status_code=400,
            detail="Please provide incident logs."
        )

    # Retrieve similar historical incidents from Hindsight.
    memories = []
    memory_error = None

    try:
        memories = recall_incidents(logs[:3000])
    except Exception as exc:
        memory_error = str(exc)

    history_text = "\n".join(
        f"- {item}" for item in memories
    ) or "No relevant historical incidents were retrieved."

    prompt = f"""
You are IncidentMind AI, a careful production incident investigation agent.

Analyze the production logs below.

Use historical incidents as evidence where relevant,
but do not assume they have the same root cause.

Provide:
1. Incident category
2. Severity (Low, Medium, High, or Critical)
3. Likely root cause
4. Evidence from the logs
5. Recommended recovery actions
6. Preventive measures

Distinguish confirmed evidence from hypotheses.
Do not claim certainty without evidence.
Do not recommend destructive actions without human approval.

RELEVANT HISTORICAL INCIDENT MEMORY:
{history_text}

CURRENT PRODUCTION LOGS:
{logs[:12000]}
"""

    try:
        response = groq_client.chat.completions.create(
            model=MODEL,
            messages=[
                {
                    "role": "system",
                    "content": "You are an expert Site Reliability Engineer."
                },
                {
                    "role": "user",
                    "content": prompt
                }
            ],
            temperature=0.2
        )

        analysis = (
            response.choices[0].message.content
            or "No analysis was returned."
        )

    except Exception as exc:
        raise HTTPException(
            status_code=502,
            detail=f"AI analysis failed: {exc}"
        )

    incident_id = str(uuid.uuid4())

    pending_incidents[incident_id] = {
        "logs": logs,
        "analysis": analysis
    }

    # Store the investigation in Hindsight long-term memory.
    memory_saved = False

    try:
        store_incident(
            f"""
Incident ID: {incident_id}
Symptoms: {logs[:1200]}
AI investigation: {analysis[:1200]}
Outcome: Pending engineer feedback.
"""
        )

        memory_saved = True

    except Exception as exc:
        memory_error = str(exc)

    return {
        "status": "success",
        "incident_id": incident_id,
        "incident_analysis": analysis,
        "historical_memories": memories,
        "memory_saved": memory_saved,
        "memory_error": memory_error
    }


@app.post("/feedback")
def submit_feedback(request: FeedbackRequest):

    incident = pending_incidents.get(request.incident_id)

    if not incident:
        raise HTTPException(
            status_code=404,
            detail=(
                "Incident not found in this running session. "
                "Analyze it again, then submit feedback."
            )
        )

    feedback_memory = f"""
Incident logs: {incident["logs"][:1200]}

Investigation: {incident["analysis"][:1200]}

Resolution outcome: {request.outcome}

Engineer feedback: {
    request.notes[:500]
    if request.notes
    else "No additional notes provided."
}
"""

    try:
        store_incident(feedback_memory)

    except Exception as exc:
        raise HTTPException(
            status_code=502,
            detail=f"Could not store feedback in Hindsight: {exc}"
        )

    del pending_incidents[request.incident_id]

    return {
        "status": "success",
        "message": (
            f"{request.outcome.capitalize()} "
            "outcome saved to incident memory."
        )
    }
