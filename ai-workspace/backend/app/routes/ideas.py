"""
Ideas Management API Endpoints
-------------------------------
Store ideas, research them, score them (1-10), and convert good ideas directly into Projects.
"""

from fastapi import APIRouter, Depends, HTTPException
from sqlalchemy.orm import Session
from typing import List

from ..database import get_db
from .. import models, schemas
from ..ai import tools

router = APIRouter(prefix="/api/ideas", tags=["ideas"])


@router.get("", response_model=List[schemas.IdeaResponse])
def get_ideas(status: str = None, db: Session = Depends(get_db)):
    query = db.query(models.Idea)
    if status:
        query = query.filter(models.Idea.status == status)
    return query.order_by(models.Idea.score.desc()).all()


@router.post("", response_model=schemas.IdeaResponse)
def create_idea(payload: schemas.IdeaCreate, db: Session = Depends(get_db)):
    idea = models.Idea(**payload.dict())
    db.add(idea)
    db.commit()
    db.refresh(idea)
    return idea


@router.put("/{idea_id}", response_model=schemas.IdeaResponse)
def update_idea(idea_id: int, payload: schemas.IdeaCreate, db: Session = Depends(get_db)):
    idea = db.query(models.Idea).filter(models.Idea.id == idea_id).first()
    if not idea:
        raise HTTPException(status_code=404, detail="Idea not found")
    for key, value in payload.dict().items():
        setattr(idea, key, value)
    db.commit()
    db.refresh(idea)
    return idea


@router.post("/{idea_id}/convert-to-project")
def convert_idea_to_project(idea_id: int, db: Session = Depends(get_db)):
    """
    Idea ko automatically Project mein convert karta hai aur starter tasks create karta hai.
    """
    idea = db.query(models.Idea).filter(models.Idea.id == idea_id).first()
    if not idea:
        raise HTTPException(status_code=404, detail="Idea not found")

    # Create new project
    res = tools.tool_create_project(
        db=db,
        title=idea.title,
        category="personal",
        goal=idea.description or f"Implement idea: {idea.title}",
        budget=100.0,
        deadline="In 30 days"
    )
    proj_id = res["project_id"]

    # Starter Milestones & Tasks
    tools.tool_create_milestone(db, project_id=proj_id, title="Research & Validation", due_date="Week 1")
    tools.tool_create_task(db, project_id=proj_id, title=f"Initial feasibility study for {idea.title}", priority="high")
    tools.tool_create_task(db, project_id=proj_id, title="Design schematics or system architecture", priority="medium")

    # Update idea status
    idea.status = "converted"
    idea.converted_project_id = proj_id
    db.commit()

    return {
        "status": "success",
        "message": f"Idea '{idea.title}' converted to Project #{proj_id}!",
        "project_id": proj_id
    }


@router.delete("/{idea_id}")
def delete_idea(idea_id: int, db: Session = Depends(get_db)):
    idea = db.query(models.Idea).filter(models.Idea.id == idea_id).first()
    if not idea:
        raise HTTPException(status_code=404, detail="Idea not found")
    db.delete(idea)
    db.commit()
    return {"message": f"Idea {idea_id} deleted"}
