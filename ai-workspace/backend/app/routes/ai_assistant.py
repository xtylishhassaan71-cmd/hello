"""
AI Assistant API Endpoints
---------------------------
Handles conversational AI queries, tool calling execution, and quick action helpers.
"""

from fastapi import APIRouter, Depends
from sqlalchemy.orm import Session
from typing import Dict, Any

from ..database import get_db
from .. import models, schemas
from ..ai.agent import ai_agent
from ..ai import tools

router = APIRouter(prefix="/api/ai", tags=["ai_assistant"])


@router.post("/chat", response_model=schemas.AIChatResponse)
def chat_with_agent(payload: schemas.AIChatRequest, db: Session = Depends(get_db)):
    """
    Main AI chat query endpoint. Executes tools and records conversation history.
    """
    # 1. Record user message
    user_conv = models.Conversation(
        project_id=payload.project_id,
        role="user",
        content=payload.message
    )
    db.add(user_conv)
    db.commit()

    # 2. Process via AI Agent
    result = ai_agent.process_message(
        db=db,
        user_message=payload.message,
        project_id=payload.project_id,
        mode=payload.mode
    )

    # 3. Record assistant response
    tool_json = None
    if result.get("tool_calls"):
        import json
        tool_json = json.dumps(result["tool_calls"])

    asst_conv = models.Conversation(
        project_id=payload.project_id,
        role="assistant",
        content=result["reply"],
        tool_calls=tool_json
    )
    db.add(asst_conv)
    db.commit()

    return schemas.AIChatResponse(
        reply=result["reply"],
        tool_calls=result.get("tool_calls", []),
        suggested_actions=result.get("suggested_actions", [])
    )


@router.get("/quick/daily-briefing")
def get_daily_briefing(db: Session = Depends(get_db)):
    """Generates an instant daily briefing report."""
    return tools.tool_generate_daily_briefing(db)


@router.get("/quick/next-action")
def get_next_action(project_id: int = None, db: Session = Depends(get_db)):
    """Determines the single most urgent task or blocker."""
    return tools.tool_suggest_next_action(db, project_id)


@router.get("/conversations")
def get_recent_conversations(project_id: int = None, limit: int = 30, db: Session = Depends(get_db)):
    """Fetches recent AI chat history."""
    q = db.query(models.Conversation)
    if project_id:
        q = q.filter(models.Conversation.project_id == project_id)
    return q.order_by(models.Conversation.created_at.desc()).limit(limit).all()
