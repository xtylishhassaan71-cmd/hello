"""
Projects, Milestones, and Tasks API Endpoints
---------------------------------------------
CRUD operations for My Projects (Personal/Robotics/AI) and Client Projects (Upwork/Fiverr).
"""

from fastapi import APIRouter, Depends, HTTPException
from sqlalchemy.orm import Session
from typing import List

from ..database import get_db
from .. import models, schemas

router = APIRouter(prefix="/api/projects", tags=["projects"])


# ============================================================================
# Task Specific Routes (Defined FIRST to avoid /{project_id} collision)
# ============================================================================

@router.get("/tasks/all", response_model=List[schemas.TaskResponse])
def get_all_tasks(status: str = None, db: Session = Depends(get_db)):
    query = db.query(models.Task)
    if status:
        query = query.filter(models.Task.status == status)
    return query.order_by(models.Task.created_at.desc()).all()


@router.post("/tasks", response_model=schemas.TaskResponse)
def create_task(payload: schemas.TaskCreate, db: Session = Depends(get_db)):
    task = models.Task(**payload.dict())
    db.add(task)
    db.commit()
    db.refresh(task)
    return task


@router.put("/tasks/{task_id}", response_model=schemas.TaskResponse)
def update_task(task_id: int, payload: schemas.TaskUpdate, db: Session = Depends(get_db)):
    task = db.query(models.Task).filter(models.Task.id == task_id).first()
    if not task:
        raise HTTPException(status_code=404, detail="Task not found")
    
    update_data = payload.dict(exclude_unset=True)
    for key, value in update_data.items():
        setattr(task, key, value)
    
    db.commit()
    db.refresh(task)
    return task


@router.delete("/tasks/{task_id}")
def delete_task(task_id: int, db: Session = Depends(get_db)):
    task = db.query(models.Task).filter(models.Task.id == task_id).first()
    if not task:
        raise HTTPException(status_code=404, detail="Task not found")
    db.delete(task)
    db.commit()
    return {"message": f"Task {task_id} deleted"}


# ============================================================================
# Project Specific Routes
# ============================================================================

@router.get("", response_model=List[schemas.ProjectResponse])
def get_projects(category: str = None, db: Session = Depends(get_db)):
    """Fetch all projects, optionally filtered by category ('personal' or 'client')."""
    query = db.query(models.Project)
    if category:
        query = query.filter(models.Project.category == category)
    return query.order_by(models.Project.updated_at.desc()).all()


@router.post("", response_model=schemas.ProjectResponse)
def create_project(payload: schemas.ProjectCreate, db: Session = Depends(get_db)):
    """Create a new project."""
    project = models.Project(**payload.dict())
    db.add(project)
    db.commit()
    db.refresh(project)
    return project


@router.get("/{project_id}", response_model=schemas.ProjectResponse)
def get_project_by_id(project_id: int, db: Session = Depends(get_db)):
    """Get project details."""
    project = db.query(models.Project).filter(models.Project.id == project_id).first()
    if not project:
        raise HTTPException(status_code=404, detail="Project not found")
    return project


@router.put("/{project_id}", response_model=schemas.ProjectResponse)
def update_project(project_id: int, payload: schemas.ProjectUpdate, db: Session = Depends(get_db)):
    """Update project status, progress, deadline, or budget."""
    project = db.query(models.Project).filter(models.Project.id == project_id).first()
    if not project:
        raise HTTPException(status_code=404, detail="Project not found")
    
    update_data = payload.dict(exclude_unset=True)
    for key, value in update_data.items():
        setattr(project, key, value)
    
    db.commit()
    db.refresh(project)
    return project


@router.delete("/{project_id}")
def delete_project(project_id: int, db: Session = Depends(get_db)):
    """Delete a project and all associated tasks."""
    project = db.query(models.Project).filter(models.Project.id == project_id).first()
    if not project:
        raise HTTPException(status_code=404, detail="Project not found")
    db.delete(project)
    db.commit()
    return {"message": f"Project {project_id} deleted successfully"}


# ---------- Milestones & Project Sub-Tasks ----------
@router.get("/{project_id}/milestones", response_model=List[schemas.MilestoneResponse])
def get_project_milestones(project_id: int, db: Session = Depends(get_db)):
    return db.query(models.Milestone).filter(models.Milestone.project_id == project_id).all()


@router.post("/{project_id}/milestones", response_model=schemas.MilestoneResponse)
def create_milestone(project_id: int, payload: schemas.MilestoneBase, db: Session = Depends(get_db)):
    milestone = models.Milestone(**payload.dict())
    milestone.project_id = project_id
    db.add(milestone)
    db.commit()
    db.refresh(milestone)
    return milestone


@router.get("/{project_id}/tasks", response_model=List[schemas.TaskResponse])
def get_project_tasks(project_id: int, db: Session = Depends(get_db)):
    return db.query(models.Task).filter(models.Task.project_id == project_id).all()
