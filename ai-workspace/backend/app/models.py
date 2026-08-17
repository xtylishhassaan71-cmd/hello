"""
SQLAlchemy Database Models
---------------------------
Yeh file hamare complete AI Workspace ke tables aur schema ko define karti hai:
1. Projects (Personal & Client projects jaise Upwork, Robotics, AI, etc.)
2. Tasks & Milestones (Kaam aur deadlines)
3. Ideas (New raw ideas, scoring, and research)
4. Products & BOM (Bill of Materials - components needed)
5. Components & Inventory (Parts, stock level, reorder alerts)
6. Orders & Finance (Sales, profit, platform fees, costs)
7. Decisions, Experiments, Problems (Project Memory & troubleshooting)
8. Knowledge Base & Chat History
9. Automation Logs (File monitor & system watcher events)
"""

from datetime import datetime
from sqlalchemy import (
    Column, Integer, String, Text, Float, Boolean, DateTime, ForeignKey
)
from sqlalchemy.orm import relationship
from .database import Base


class Project(Base):
    """
    Projects Table: Personal projects (AI, Robotics, Software) 
    aur Client projects (Upwork/Fiverr/Clients).
    """
    __tablename__ = "projects"

    id = Column(Integer, primary_key=True, index=True)
    title = Column(String(200), nullable=False, index=True)
    category = Column(String(50), default="personal")  # 'personal' ya 'client'
    client_name = Column(String(100), nullable=True)   # agar client project ho
    goal = Column(Text, nullable=True)
    requirements = Column(Text, nullable=True)
    budget = Column(Float, default=0.0)
    deadline = Column(String(50), nullable=True)
    status = Column(String(50), default="active")       # 'planning', 'active', 'testing', 'completed', 'blocked'
    progress = Column(Integer, default=0)              # 0 se 100%
    created_at = Column(DateTime, default=datetime.utcnow)
    updated_at = Column(DateTime, default=datetime.utcnow, onupdate=datetime.utcnow)

    # Relationships
    milestones = relationship("Milestone", back_populates="project", cascade="all, delete-orphan")
    tasks = relationship("Task", back_populates="project", cascade="all, delete-orphan")
    decisions = relationship("Decision", back_populates="project", cascade="all, delete-orphan")
    experiments = relationship("Experiment", back_populates="project", cascade="all, delete-orphan")
    problems = relationship("Problem", back_populates="project", cascade="all, delete-orphan")
    knowledge_items = relationship("KnowledgeItem", back_populates="project", cascade="all, delete-orphan")
    products = relationship("Product", back_populates="project")


class Milestone(Base):
    """
    Project ke baray phases / milestones (e.g. 'Prototype Complete', 'Client Beta')
    """
    __tablename__ = "milestones"

    id = Column(Integer, primary_key=True, index=True)
    project_id = Column(Integer, ForeignKey("projects.id"), nullable=False)
    title = Column(String(200), nullable=False)
    due_date = Column(String(50), nullable=True)
    status = Column(String(50), default="pending")  # 'pending', 'in_progress', 'completed'
    created_at = Column(DateTime, default=datetime.utcnow)

    project = relationship("Project", back_populates="milestones")
    tasks = relationship("Task", back_populates="milestone")


class Task(Base):
    """
    Daily work items aur actionable tasks
    """
    __tablename__ = "tasks"

    id = Column(Integer, primary_key=True, index=True)
    project_id = Column(Integer, ForeignKey("projects.id"), nullable=False)
    milestone_id = Column(Integer, ForeignKey("milestones.id"), nullable=True)
    title = Column(String(250), nullable=False)
    description = Column(Text, nullable=True)
    priority = Column(String(20), default="medium")  # 'low', 'medium', 'high', 'critical'
    status = Column(String(30), default="todo")      # 'todo', 'in_progress', 'blocked', 'done'
    due_date = Column(String(50), nullable=True)
    created_at = Column(DateTime, default=datetime.utcnow)

    project = relationship("Project", back_populates="tasks")
    milestone = relationship("Milestone", back_populates="tasks")


class Idea(Base):
    """
    Ideas Inbox: Naye ideas store karna, score karna, aur baad mein project banana
    """
    __tablename__ = "ideas"

    id = Column(Integer, primary_key=True, index=True)
    title = Column(String(200), nullable=False)
    description = Column(Text, nullable=True)
    category = Column(String(50), default="general")
    score = Column(Integer, default=5)               # 1 se 10 score
    status = Column(String(50), default="inbox")     # 'inbox', 'researching', 'approved', 'converted', 'rejected'
    converted_project_id = Column(Integer, nullable=True)
    created_at = Column(DateTime, default=datetime.utcnow)


class Product(Base):
    """
    Products You Sell: Projects ko product banana aur sell karna
    """
    __tablename__ = "products"

    id = Column(Integer, primary_key=True, index=True)
    project_id = Column(Integer, ForeignKey("projects.id"), nullable=True)
    name = Column(String(200), nullable=False)
    sku = Column(String(50), unique=True, index=True)
    version = Column(String(20), default="v1.0")
    description = Column(Text, nullable=True)
    price = Column(Float, default=0.0)
    cost = Column(Float, default=0.0)
    stock = Column(Integer, default=0)
    supplier = Column(String(100), nullable=True)
    status = Column(String(50), default="active")    # 'draft', 'active', 'archived'
    created_at = Column(DateTime, default=datetime.utcnow)

    project = relationship("Project", back_populates="products")
    bom_items = relationship("ProductBOM", back_populates="product", cascade="all, delete-orphan")
    orders = relationship("Order", back_populates="product")


class Component(Base):
    """
    Inventory Components (e.g. ESP32, Motors, Batteries, Sensors)
    """
    __tablename__ = "components"

    id = Column(Integer, primary_key=True, index=True)
    name = Column(String(150), nullable=False)
    sku = Column(String(50), unique=True, index=True)
    category = Column(String(50), default="electronics")
    stock_quantity = Column(Integer, default=0)
    min_alert_threshold = Column(Integer, default=5) # Alert jab stock kam ho
    unit_cost = Column(Float, default=0.0)
    supplier = Column(String(100), nullable=True)
    created_at = Column(DateTime, default=datetime.utcnow)

    bom_entries = relationship("ProductBOM", back_populates="component")


class ProductBOM(Base):
    """
    Bill of Materials (BOM): Ek product ko banane ke liye konse components aur kitni quantity chahiye
    """
    __tablename__ = "product_bom"

    id = Column(Integer, primary_key=True, index=True)
    product_id = Column(Integer, ForeignKey("products.id"), nullable=False)
    component_id = Column(Integer, ForeignKey("components.id"), nullable=False)
    quantity_needed = Column(Integer, default=1)

    product = relationship("Product", back_populates="bom_items")
    component = relationship("Component", back_populates="bom_entries")


class Order(Base):
    """
    Sales, Platform Fees, and Profit Calculation
    """
    __tablename__ = "orders"

    id = Column(Integer, primary_key=True, index=True)
    product_id = Column(Integer, ForeignKey("products.id"), nullable=False)
    customer_name = Column(String(150), default="Customer")
    quantity = Column(Integer, default=1)
    sale_price = Column(Float, default=0.0)
    platform_fee = Column(Float, default=0.0)
    shipping_cost = Column(Float, default=0.0)
    product_cost = Column(Float, default=0.0)
    net_profit = Column(Float, default=0.0)
    status = Column(String(50), default="completed") # 'pending', 'completed', 'refunded'
    created_at = Column(DateTime, default=datetime.utcnow)

    product = relationship("Product", back_populates="orders")


class Decision(Base):
    """
    Project Decisions Memory: AI yaad rakhta hai ke konsa faisla kyun kiya gaya
    """
    __tablename__ = "decisions"

    id = Column(Integer, primary_key=True, index=True)
    project_id = Column(Integer, ForeignKey("projects.id"), nullable=False)
    title = Column(String(200), nullable=False)
    rationale = Column(Text, nullable=False)
    context = Column(Text, nullable=True)
    created_at = Column(DateTime, default=datetime.utcnow)

    project = relationship("Project", back_populates="decisions")


class Experiment(Base):
    """
    Tests and Experiments (Hypothesis, Expected, Actual Results)
    """
    __tablename__ = "experiments"

    id = Column(Integer, primary_key=True, index=True)
    project_id = Column(Integer, ForeignKey("projects.id"), nullable=False)
    hypothesis = Column(String(250), nullable=False)
    expected_result = Column(Text, nullable=True)
    actual_result = Column(Text, nullable=True)
    status = Column(String(50), default="passed") # 'passed', 'failed', 'running'
    created_at = Column(DateTime, default=datetime.utcnow)

    project = relationship("Project", back_populates="experiments")


class Problem(Base):
    """
    Bugs, Blockers, aur AI Troubleshooting history
    """
    __tablename__ = "problems"

    id = Column(Integer, primary_key=True, index=True)
    project_id = Column(Integer, ForeignKey("projects.id"), nullable=False)
    title = Column(String(200), nullable=False)
    blocker_details = Column(Text, nullable=False)
    resolution = Column(Text, nullable=True)
    status = Column(String(50), default="open") # 'open', 'in_progress', 'resolved'
    created_at = Column(DateTime, default=datetime.utcnow)

    project = relationship("Project", back_populates="problems")


class KnowledgeItem(Base):
    """
    Notes, PDFs, Datasheets, Research links
    """
    __tablename__ = "knowledge_items"

    id = Column(Integer, primary_key=True, index=True)
    project_id = Column(Integer, ForeignKey("projects.id"), nullable=True)
    title = Column(String(200), nullable=False)
    category = Column(String(50), default="note") # 'note', 'pdf', 'datasheet', 'research'
    content = Column(Text, nullable=True)
    file_path = Column(String(300), nullable=True)
    created_at = Column(DateTime, default=datetime.utcnow)

    project = relationship("Project", back_populates="knowledge_items")


class Conversation(Base):
    """
    AI Assistant Chat History & Tool Execution Logs
    """
    __tablename__ = "conversations"

    id = Column(Integer, primary_key=True, index=True)
    project_id = Column(Integer, ForeignKey("projects.id"), nullable=True)
    role = Column(String(20), nullable=False) # 'user', 'assistant', 'system', 'tool'
    content = Column(Text, nullable=False)
    tool_calls = Column(Text, nullable=True) # JSON string of executed tools
    created_at = Column(DateTime, default=datetime.utcnow)


class AutomationLog(Base):
    """
    Logs for watchdog file changes, system alerts, and cron automations
    """
    __tablename__ = "automation_logs"

    id = Column(Integer, primary_key=True, index=True)
    trigger_type = Column(String(50), default="file_change") # 'file_change', 'system_alert', 'schedule'
    event_description = Column(Text, nullable=False)
    status = Column(String(30), default="info") # 'info', 'warning', 'action_taken'
    created_at = Column(DateTime, default=datetime.utcnow)
