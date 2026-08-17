"""
Products & Bill of Materials (BOM) API Endpoints
------------------------------------------------
Manage products you sell, link them to projects, and configure component BOMs.
"""

from fastapi import APIRouter, Depends, HTTPException
from sqlalchemy.orm import Session
from typing import List, Dict, Any

from ..database import get_db
from .. import models, schemas

router = APIRouter(prefix="/api/products", tags=["products"])


@router.get("", response_model=List[schemas.ProductResponse])
def get_products(db: Session = Depends(get_db)):
    return db.query(models.Product).order_by(models.Product.created_at.desc()).all()


@router.post("", response_model=schemas.ProductResponse)
def create_product(payload: schemas.ProductCreate, db: Session = Depends(get_db)):
    # Check SKU unique
    existing = db.query(models.Product).filter(models.Product.sku == payload.sku).first()
    if existing:
        raise HTTPException(status_code=400, detail=f"Product with SKU '{payload.sku}' already exists.")

    bom_items_data = payload.bom
    product_dict = payload.dict(exclude={"bom"})
    product = models.Product(**product_dict)
    db.add(product)
    db.commit()
    db.refresh(product)

    # Add BOM links if provided
    if bom_items_data:
        for item in bom_items_data:
            bom_entry = models.ProductBOM(
                product_id=product.id,
                component_id=item.component_id,
                quantity_needed=item.quantity_needed
            )
            db.add(bom_entry)
        db.commit()

    return product


@router.get("/{product_id}/bom")
def get_product_bom(product_id: int, db: Session = Depends(get_db)):
    """Fetch BOM components needed to build this product."""
    bom_entries = db.query(models.ProductBOM).filter(models.ProductBOM.product_id == product_id).all()
    results = []
    for entry in bom_entries:
        comp = db.query(models.Component).filter(models.Component.id == entry.component_id).first()
        results.append({
            "bom_id": entry.id,
            "component_id": entry.component_id,
            "component_name": comp.name if comp else "Unknown",
            "sku": comp.sku if comp else "",
            "quantity_needed": entry.quantity_needed,
            "unit_cost": comp.unit_cost if comp else 0.0,
            "in_stock": comp.stock_quantity if comp else 0
        })
    return results


@router.post("/{product_id}/bom")
def add_bom_component(product_id: int, payload: schemas.BOMItemSchema, db: Session = Depends(get_db)):
    """Add a component requirement to this product's Bill of Materials."""
    entry = models.ProductBOM(
        product_id=product_id,
        component_id=payload.component_id,
        quantity_needed=payload.quantity_needed
    )
    db.add(entry)
    db.commit()
    return {"message": "Component added to BOM", "id": entry.id}


@router.delete("/{product_id}")
def delete_product(product_id: int, db: Session = Depends(get_db)):
    product = db.query(models.Product).filter(models.Product.id == product_id).first()
    if not product:
        raise HTTPException(status_code=404, detail="Product not found")
    db.delete(product)
    db.commit()
    return {"message": f"Product {product_id} deleted"}
