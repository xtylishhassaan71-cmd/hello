"""
Pydantic Schemas for Request & Response Validation
---------------------------------------------------
Pydantic ensure karta hai ke frontend se aane wala data bilkul sahi format mein ho
aur API response structured aur clean ho.
"""

from pydantic import BaseModel, Field
from typing import List, Optional
from datetime import datetime


# ---------- Project Schemas ----------
class ProjectBase(BaseModel):
    title: str
    category: str = "personal" # 'personal' ya 'client'
    client_name: Optional[str] = None
    goal: Optional[str] = None
    requirements: Optional[str] = None
    budget: float = 0.0
    deadline: Optional[str] = None
    status: str = "active"
    progress: int = 0

class ProjectCreate(ProjectBase):
    pass

class ProjectUpdate(BaseModel):
    title: Optional[str] = None
    category: Optional[str] = None
    client_name: Optional[str] = None
    goal: Optional[str] = None
    requirements: Optional[str] = None
    budget: Optional[float] = None
    deadline: Optional[str] = None
    status: Optional[str] = None
    progress: Optional[int] = None

class ProjectResponse(ProjectBase):
    id: int
    created_at: datetime
    updated_at: Optional[datetime] = None

    class Config:
        from_attributes = True


# ---------- Milestone Schemas ----------
class MilestoneBase(BaseModel):
    project_id: int
    title: str
    due_date: Optional[str] = None
    status: str = "pending"

class MilestoneCreate(MilestoneBase):
    pass

class MilestoneResponse(MilestoneBase):
    id: int
    created_at: datetime

    class Config:
        from_attributes = True


# ---------- Task Schemas ----------
class TaskBase(BaseModel):
    project_id: int
    milestone_id: Optional[int] = None
    title: str
    description: Optional[str] = None
    priority: str = "medium"
    status: str = "todo"
    due_date: Optional[str] = None

class TaskCreate(TaskBase):
    pass

class TaskUpdate(BaseModel):
    title: Optional[str] = None
    description: Optional[str] = None
    priority: Optional[str] = None
    status: Optional[str] = None
    due_date: Optional[str] = None
    milestone_id: Optional[int] = None

class TaskResponse(TaskBase):
    id: int
    created_at: datetime

    class Config:
        from_attributes = True


# ---------- Idea Schemas ----------
class IdeaBase(BaseModel):
    title: str
    description: Optional[str] = None
    category: str = "general"
    score: int = 5
    status: str = "inbox"

class IdeaCreate(IdeaBase):
    pass

class IdeaResponse(IdeaBase):
    id: int
    converted_project_id: Optional[int] = None
    created_at: datetime

    class Config:
        from_attributes = True


# ---------- Product & BOM Schemas ----------
class BOMItemSchema(BaseModel):
    component_id: int
    quantity_needed: int = 1

class ProductBase(BaseModel):
    project_id: Optional[int] = None
    name: str
    sku: str
    version: str = "v1.0"
    description: Optional[str] = None
    price: float = 0.0
    cost: float = 0.0
    stock: int = 0
    supplier: Optional[str] = None
    status: str = "active"

class ProductCreate(ProductBase):
    bom: Optional[List[BOMItemSchema]] = []

class ProductResponse(ProductBase):
    id: int
    created_at: datetime

    class Config:
        from_attributes = True


# ---------- Component / Inventory Schemas ----------
class ComponentBase(BaseModel):
    name: str
    sku: str
    category: str = "electronics"
    stock_quantity: int = 0
    min_alert_threshold: int = 5
    unit_cost: float = 0.0
    supplier: Optional[str] = None

class ComponentCreate(ComponentBase):
    pass

class ComponentResponse(ComponentBase):
    id: int
    created_at: datetime

    class Config:
        from_attributes = True


# ---------- Order & Finance Schemas ----------
class OrderCreate(BaseModel):
    product_id: int
    customer_name: str = "Customer"
    quantity: int = 1
    sale_price: float
    platform_fee: float = 0.0
    shipping_cost: float = 0.0
    product_cost: float = 0.0

class OrderResponse(BaseModel):
    id: int
    product_id: int
    customer_name: str
    quantity: int
    sale_price: float
    platform_fee: float
    shipping_cost: float
    product_cost: float
    net_profit: float
    status: str
    created_at: datetime

    class Config:
        from_attributes = True


# ---------- Project Memory Schemas (Decisions, Experiments, Problems) ----------
class DecisionCreate(BaseModel):
    project_id: int
    title: str
    rationale: str
    context: Optional[str] = None

class ExperimentCreate(BaseModel):
    project_id: int
    hypothesis: str
    expected_result: Optional[str] = None
    actual_result: Optional[str] = None
    status: str = "passed"

class ProblemCreate(BaseModel):
    project_id: int
    title: str
    blocker_details: str
    resolution: Optional[str] = None
    status: str = "open"


# ---------- Knowledge Items ----------
class KnowledgeCreate(BaseModel):
    project_id: Optional[int] = None
    title: str
    category: str = "note"
    content: Optional[str] = None


# ---------- AI Chat Schemas ----------
class AIChatRequest(BaseModel):
    message: str
    project_id: Optional[int] = None
    mode: Optional[str] = "general" # 'general', 'idea_to_project', 'next_action', 'troubleshoot', 'daily_briefing'

class AIChatResponse(BaseModel):
    reply: str
    tool_calls: List[dict] = []
    suggested_actions: List[str] = []
