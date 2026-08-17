"""
Sales, Orders, and Finance API Endpoints
-----------------------------------------
Track customer orders, auto-deduct inventory BOM components on order placement,
and calculate real-time net profit and platform margins.
"""

from fastapi import APIRouter, Depends, HTTPException
from sqlalchemy.orm import Session
from typing import List

from ..database import get_db
from .. import models, schemas
from ..ai import tools

router = APIRouter(prefix="/api/finance", tags=["finance"])


@router.get("/orders", response_model=List[schemas.OrderResponse])
def get_orders(db: Session = Depends(get_db)):
    return db.query(models.Order).order_by(models.Order.created_at.desc()).all()


@router.get("/profit-summary")
def get_profit_summary(db: Session = Depends(get_db)):
    """Returns total revenue, costs, platform fees, and net profit."""
    return tools.tool_calculate_profit(db)


@router.post("/orders", response_model=schemas.OrderResponse)
def create_order(payload: schemas.OrderCreate, db: Session = Depends(get_db)):
    """
    Creates an order, calculates net profit, and automatically deducts BOM component stock.
    """
    product = db.query(models.Product).filter(models.Product.id == payload.product_id).first()
    if not product:
        raise HTTPException(status_code=404, detail="Product not found")

    # Net profit = (Sale Price * Qty) - (Product Cost * Qty) - Platform Fee - Shipping
    gross_revenue = payload.sale_price * payload.quantity
    total_cost = (payload.product_cost or product.cost) * payload.quantity
    net_profit = gross_revenue - total_cost - payload.platform_fee - payload.shipping_cost

    order = models.Order(
        product_id=payload.product_id,
        customer_name=payload.customer_name,
        quantity=payload.quantity,
        sale_price=payload.sale_price,
        platform_fee=payload.platform_fee,
        shipping_cost=payload.shipping_cost,
        product_cost=payload.product_cost or product.cost,
        net_profit=net_profit,
        status="completed"
    )
    db.add(order)

    # AUTOMATION: Auto deduct product stock & BOM inventory stock!
    if product.stock >= payload.quantity:
        product.stock -= payload.quantity

    # Deduct individual BOM parts
    bom_items = db.query(models.ProductBOM).filter(models.ProductBOM.product_id == product.id).all()
    for bom in bom_items:
        comp = db.query(models.Component).filter(models.Component.id == bom.component_id).first()
        if comp:
            comp.stock_quantity = max(0, comp.stock_quantity - (bom.quantity_needed * payload.quantity))

    db.commit()
    db.refresh(order)
    return order
