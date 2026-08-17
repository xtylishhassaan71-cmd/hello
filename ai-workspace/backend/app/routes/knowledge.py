"""
Knowledge Base & Project Memory API Endpoints
----------------------------------------------
Decisions, Experiments, Problems (Blockers/Bugs), and Research Notes.
"""

from fastapi import APIRouter, Depends, HTTPException
from sqlalchemy.orm import Session
from typing import List, Dict, Any

from ..database import get_db
from .. import models, schemas
from ..ai import memory

router = APIRouter(prefix="/api/knowledge", tags=["knowledge"])


# ---------- Decisions ----------
@router.get("/decisions")
def get_decisions(project_id: int = None, db: Session = Depends(get_db)):
    q = db.query(models.Decision)
    if project_id:
        q = q.filter(models.Decision.project_id == project_id)
    return q.order_by(models.Decision.created_at.desc()).all()


@router.post("/decisions")
def create_decision(payload: schemas.DecisionCreate, db: Session = Depends(get_db)):
    decision = models.Decision(**payload.dict())
    db.add(decision)
    db.commit()
    db.refresh(decision)
    return decision


# ---------- Experiments ----------
@router.get("/experiments")
def get_experiments(project_id: int = None, db: Session = Depends(get_db)):
    q = db.query(models.Experiment)
    if project_id:
        q = q.filter(models.Experiment.project_id == project_id)
    return q.order_by(models.Experiment.created_at.desc()).all()


@router.post("/experiments")
def create_experiment(payload: schemas.ExperimentCreate, db: Session = Depends(get_db)):
    exp = models.Experiment(**payload.dict())
    db.add(exp)
    db.commit()
    db.refresh(exp)
    return exp


# ---------- Problems & Blockers ----------
@router.get("/problems")
def get_problems(project_id: int = None, status: str = None, db: Session = Depends(get_db)):
    q = db.query(models.Problem)
    if project_id:
        q = q.filter(models.Problem.project_id == project_id)
    if status:
        q = q.filter(models.Problem.status == status)
    return q.order_by(models.Problem.created_at.desc()).all()


@router.post("/problems")
def create_problem(payload: schemas.ProblemCreate, db: Session = Depends(get_db)):
    prob = models.Problem(**payload.dict())
    db.add(prob)
    db.commit()
    db.refresh(prob)
    return prob


@router.patch("/problems/{problem_id}/resolve")
def resolve_problem(problem_id: int, resolution: str, db: Session = Depends(get_db)):
    prob = db.query(models.Problem).filter(models.Problem.id == problem_id).first()
    if not prob:
        raise HTTPException(status_code=404, detail="Problem not found")
    prob.status = "resolved"
    prob.resolution = resolution
    db.commit()
    return {"message": "Problem resolved", "id": prob.id}


# ---------- Notes / Knowledge Items ----------
@router.get("/notes")
def get_notes(project_id: int = None, db: Session = Depends(get_db)):
    q = db.query(models.KnowledgeItem)
    if project_id:
        q = q.filter(models.KnowledgeItem.project_id == project_id)
    return q.order_by(models.KnowledgeItem.created_at.desc()).all()


@router.post("/notes")
def create_note(payload: schemas.KnowledgeCreate, db: Session = Depends(get_db)):
    item = models.KnowledgeItem(**payload.dict())
    db.add(item)
    db.commit()
    db.refresh(item)
    return item


@router.get("/search")
def search_memory(query: str, db: Session = Depends(get_db)):
    return memory.search_project_memory(db, query)
