"""
AI Project Memory & Context Retrieval
--------------------------------------
Yeh module AI ko 'Project Memory' deta hai.
AI pichlay decisions, experiments ke results, aur puranay problems ko read karke
smart context banata hai taake woh galat mashwaray na de.
"""

from sqlalchemy.orm import Session
from .. import models
from typing import Dict, Any, List


def get_project_context(db: Session, project_id: int) -> Dict[str, Any]:
    """Retrieves full historical memory of a project for the AI agent."""
    project = db.query(models.Project).filter(models.Project.id == project_id).first()
    if not project:
        return {}

    decisions = db.query(models.Decision).filter(models.Decision.project_id == project_id).all()
    experiments = db.query(models.Experiment).filter(models.Experiment.project_id == project_id).all()
    problems = db.query(models.Problem).filter(models.Problem.project_id == project_id).all()
    tasks = db.query(models.Task).filter(models.Task.project_id == project_id).all()
    notes = db.query(models.KnowledgeItem).filter(models.KnowledgeItem.project_id == project_id).all()

    return {
        "project": {
            "id": project.id,
            "title": project.title,
            "category": project.category,
            "goal": project.goal,
            "status": project.status,
            "progress": project.progress,
            "deadline": project.deadline
        },
        "tasks": [{"title": t.title, "status": t.status, "priority": t.priority} for t in tasks],
        "past_decisions": [{"title": d.title, "rationale": d.rationale} for d in decisions],
        "experiments": [{"hypothesis": e.hypothesis, "result": e.actual_result, "status": e.status} for e in experiments],
        "problems_history": [{"title": p.title, "details": p.blocker_details, "resolution": p.resolution, "status": p.status} for p in problems],
        "knowledge_notes": [{"title": k.title, "content": k.content} for k in notes]
    }


def search_project_memory(db: Session, query: str) -> List[Dict[str, Any]]:
    """Searches past decisions, notes, and problem resolutions by keyword."""
    results = []
    
    # Decisions search
    decisions = db.query(models.Decision).filter(models.Decision.title.ilike(f"%{query}%")).all()
    for d in decisions:
        results.append({"type": "decision", "title": d.title, "content": d.rationale, "project_id": d.project_id})

    # Problems search
    problems = db.query(models.Problem).filter(models.Problem.title.ilike(f"%{query}%")).all()
    for p in problems:
        results.append({"type": "problem", "title": p.title, "content": f"Blocker: {p.blocker_details} | Solution: {p.resolution}", "project_id": p.project_id})

    # Notes search
    notes = db.query(models.KnowledgeItem).filter(models.KnowledgeItem.title.ilike(f"%{query}%")).all()
    for n in notes:
        results.append({"type": "knowledge_note", "title": n.title, "content": n.content, "project_id": n.project_id})

    return results
