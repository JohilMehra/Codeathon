"""
Run the app with:

    uvicorn main:app --reload

This FastAPI application integrates the existing `agent` package to
provide a simple interview web UI using Jinja2 templates and a dark theme.
"""
from fastapi import FastAPI, Request, Form
from fastapi.responses import RedirectResponse, JSONResponse
from fastapi.staticfiles import StaticFiles
from fastapi.templating import Jinja2Templates
from typing import Optional
import uuid

from agent.session_manager import SessionManager
from agent.agent_engine import InterviewAgentEngine


app = FastAPI(title="AI Interview Agent")
app.mount("/static", StaticFiles(directory="static"), name="static")
templates = Jinja2Templates(directory="templates")

# Initialize engine and session manager
session_mgr = SessionManager()
try:
    engine = InterviewAgentEngine(topics_path="topics.json", dependency_path="dependency_map.json")
except Exception:
    # Defer engine initialization failure until first use; create a minimal engine instance
    engine = None


@app.get("/")
def index(request: Request):
    return templates.TemplateResponse("index.html", {"request": request})


@app.post("/start")
async def start(request: Request, candidate_name: str = Form(...), role: str = Form(...), resume_summary: Optional[str] = Form(None), max_questions: Optional[int] = Form(5)):
    # max_questions: fixed number of questions for the interview (0 = unlimited)
    session_id = session_mgr.create_session(name=candidate_name, role=role, resume_summary=resume_summary or "", max_questions=int(max_questions or 0))
    return RedirectResponse(url=f"/interview/{session_id}", status_code=303)


def _get_engine():
    global engine
    if engine is None:
        engine = InterviewAgentEngine(topics_path="topics.json", dependency_path="dependency_map.json")
    return engine


@app.get("/interview/{session_id}")
def interview(request: Request, session_id: str):
    state = session_mgr.get_state(session_id)
    if not state:
        return templates.TemplateResponse("index.html", {"request": request, "error": "Session not found. Please start a new interview."})

    eng = _get_engine()
    try:
        question = eng.get_next_question(state)
    except Exception as e:
        return templates.TemplateResponse("index.html", {"request": request, "error": f"Engine error: {e}"})

    # enforce max questions if set in metadata
    meta = session_mgr._metadata.get(session_id, {})
    max_q = int(meta.get("max_questions", 0) or 0)
    asked = len(state.questions_asked)
    if max_q and asked >= max_q:
        # reached limit -> show confirmation in interview UI (do not auto-redirect)
        return templates.TemplateResponse("interview.html", {"request": request, "session_id": session_id, "question": question, "evaluation": None, "remaining": 0, "complete": True})

    return templates.TemplateResponse("interview.html", {"request": request, "session_id": session_id, "question": question, "evaluation": None, "remaining": max_q - asked if max_q else None})


@app.post("/submit-answer")
async def submit_answer(request: Request, session_id: str = Form(...), question: str = Form(...), answer: str = Form(...)):
    state = session_mgr.get_state(session_id)
    if not state:
        return templates.TemplateResponse("index.html", {"request": request, "error": "Session not found. Please start a new interview."})

    eng = _get_engine()
    try:
        evaluation = eng.evaluate_and_update(state, question, answer)
        # Persist state (SessionManager stores objects in memory)
        session_mgr.update_state(session_id, state)
        # Next question
        next_q = eng.get_next_question(state)
        # enforce max questions
        meta = session_mgr._metadata.get(session_id, {})
        max_q = int(meta.get("max_questions", 0) or 0)
        asked = len(state.questions_asked)
        if max_q and asked >= max_q:
            # reached limit -> show confirmation in interview UI with last evaluation
            return templates.TemplateResponse("interview.html", {"request": request, "session_id": session_id, "question": next_q, "evaluation": evaluation, "remaining": 0, "complete": True})
    except Exception as e:
        return templates.TemplateResponse("interview.html", {"request": request, "session_id": session_id, "question": {"question": "Error generating question", "topic": "", "difficulty": ""}, "evaluation": None, "error": str(e)})

    meta = session_mgr._metadata.get(session_id, {})
    max_q = int(meta.get("max_questions", 0) or 0)
    asked = len(state.questions_asked)
    remaining = (max_q - asked) if max_q else None
    return templates.TemplateResponse("interview.html", {"request": request, "session_id": session_id, "question": next_q, "evaluation": evaluation, "remaining": remaining, "complete": False})


@app.get("/report/{session_id}")
def report(request: Request, session_id: str):
    state = session_mgr.get_state(session_id)
    if not state:
        return templates.TemplateResponse("index.html", {"request": request, "error": "Session not found. Please start a new interview."})

    eng = _get_engine()
    report = eng.get_final_report(state)
    return templates.TemplateResponse("report.html", {"request": request, "report": report, "session_id": session_id})


@app.get("/api/report/{session_id}")
def api_report(session_id: str):
    state = session_mgr.get_state(session_id)
    if not state:
        return JSONResponse(status_code=404, content={"error": "Session not found"})
    eng = _get_engine()
    report = eng.get_final_report(state)
    return JSONResponse(content=report)
