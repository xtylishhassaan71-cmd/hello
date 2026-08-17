"""
Inventory & Components Management API Endpoints
------------------------------------------------
Track parts (ESP32, motors, sensors, batteries), stock levels, and trigger low-stock alerts.
"""

from fastapi import APIRouter, Depends, HTTPException
from sqlalchemy.orm import Session
from typing import List

from ..database import get_db
from .. import models, schemas
from ..ai import tools

router = APIRouter(prefix="/api/inventory", tags=["inventory"])


@router.get("", response_model=List[schemas.ComponentResponse])
def get_inventory(db: Session = Depends(get_db)):
    return db.query(models.Component).order_by(models.Component.stock_quantity.asc()).all()


@router.get("/alerts")
def get_low_stock_alerts(db: Session = Depends(get_db)):
    """Returns all items whose stock quantity is below or equal to threshold."""
    return tools.tool_check_inventory(db)


@router.post("", response_model=schemas.ComponentResponse)
def create_component(payload: schemas.ComponentCreate, db: Session = Depends(get_db)):
    existing = db.query(models.Component).filter(models.Component.sku == payload.sku).first()
    if existing:
        raise HTTPException(status_code=400, detail=f"Component with SKU '{payload.sku}' already exists.")
    comp = models.Component(**payload.dict())
    db.add(comp)
    db.commit()
    db.refresh(comp)
    return comp


@router.put("/{component_id}", response_model=schemas.ComponentResponse)
def update_component(component_id: int, payload: schemas.ComponentCreate, db: Session = Depends(get_db)):
    comp = db.query(models.Component).filter(models.Component.id == component_id).first()
    if not comp:
        raise HTTPException(status_code=404, detail="Component not found")
    for key, val in payload.dict().items():
        setattr(comp, key, val)
    db.commit()
    db.refresh(comp)
    return comp


@router.patch("/{component_id}/stock")
def adjust_stock(component_id: int, delta: int, db: Session = Depends(get_db)):
    """Add or subtract stock quantity."""
    comp = db.query(models.Component).filter(models.Component.id == component_id).first()
    if not comp:
        raise HTTPException(status_code=404, detail="Component not found")
    comp.stock_quantity = max(0, comp.stock_quantity + delta)
    db.commit()
    db.refresh(comp)
    return {"message": f"Updated stock for {comp.name}", "stock_quantity": comp.stock_quantity}


@router.delete("/{component_id}")
def delete_component(component_id: int, db: Session = Depends(get_db)):
    comp = db.query(models.Component).filter(models.Component.id == component_id).first()
    if not comp:
        raise HTTPException(status_code=404, detail="Component not found")
    db.delete(comp)
    db.commit()
    return {"message": f"Component {component_id} deleted"}
