"""
AI Agent Tools (Function Calling Definitions)
----------------------------------------------
AI Agent seedhi baat karne ke bajaye in functions ko execute karta hai.
Yeh tools database mein data insert, update aur query karte hain.
"""

from typing import Dict, Any, List
from sqlalchemy.orm import Session
from .. import models


def tool_create_project(db: Session, title: str, category: str = "personal", goal: str = "", requirements: str = "", budget: float = 0.0, deadline: str = "", client_name: str = "") -> Dict[str, Any]:
    """Creates a new project in the workspace."""
    project = models.Project(
        title=title,
        category=category,
        goal=goal,
        requirements=requirements,
        budget=budget,
        deadline=deadline,
        client_name=client_name,
        status="planning",
        progress=10
    )
    db.add(project)
    db.commit()
    db.refresh(project)
    return {
        "status": "success",
        "project_id": project.id,
        "title": project.title,
        "message": f"Project '{project.title}' successfully created with ID {project.id}."
    }


def tool_create_task(db: Session, project_id: int, title: str, description: str = "", priority: str = "medium", due_date: str = "") -> Dict[str, Any]:
    """Creates a new task under a specific project."""
    project = db.query(models.Project).filter(models.Project.id == project_id).first()
    if not project:
        return {"status": "error", "message": f"Project with ID {project_id} not found."}

    task = models.Task(
        project_id=project_id,
        title=title,
        description=description,
        priority=priority,
        status="todo",
        due_date=due_date
    )
    db.add(task)
    db.commit()
    db.refresh(task)
    return {
        "status": "success",
        "task_id": task.id,
        "project_title": project.title,
        "title": task.title,
        "message": f"Task '{task.title}' added to project '{project.title}'."
    }


def tool_update_task(db: Session, task_id: int, status: str = None, priority: str = None) -> Dict[str, Any]:
    """Updates status or priority of an existing task."""
    task = db.query(models.Task).filter(models.Task.id == task_id).first()
    if not task:
        return {"status": "error", "message": f"Task with ID {task_id} not found."}

    if status:
        task.status = status
    if priority:
        task.priority = priority
    
    db.commit()
    db.refresh(task)
    return {
        "status": "success",
        "task_id": task.id,
        "new_status": task.status,
        "message": f"Task '{task.title}' updated to status '{task.status}'."
    }


def tool_create_milestone(db: Session, project_id: int, title: str, due_date: str = "") -> Dict[str, Any]:
    """Creates a project milestone."""
    milestone = models.Milestone(
        project_id=project_id,
        title=title,
        due_date=due_date,
        status="pending"
    )
    db.add(milestone)
    db.commit()
    db.refresh(milestone)
    return {"status": "success", "milestone_id": milestone.id, "title": milestone.title}


def tool_save_decision(db: Session, project_id: int, title: str, rationale: str, context: str = "") -> Dict[str, Any]:
    """Saves an architectural or business decision to the project's memory."""
    decision = models.Decision(
        project_id=project_id,
        title=title,
        rationale=rationale,
        context=context
    )
    db.add(decision)
    db.commit()
    db.refresh(decision)
    return {"status": "success", "decision_id": decision.id, "title": decision.title}


def tool_create_problem(db: Session, project_id: int, title: str, blocker_details: str) -> Dict[str, Any]:
    """Logs a bug, blocker, or challenge faced during work."""
    problem = models.Problem(
        project_id=project_id,
        title=title,
        blocker_details=blocker_details,
        status="open"
    )
    db.add(problem)
    db.commit()
    db.refresh(problem)
    return {"status": "success", "problem_id": problem.id, "title": problem.title}


def tool_check_inventory(db: Session, sku: str = "") -> Dict[str, Any]:
    """Checks stock levels of components and identifies low-stock items."""
    query = db.query(models.Component)
    if sku:
        query = query.filter(models.Component.sku == sku)
    components = query.all()
    
    low_stock = []
    inventory_summary = []
    for c in components:
        is_low = c.stock_quantity <= c.min_alert_threshold
        item_data = {
            "id": c.id,
            "name": c.name,
            "sku": c.sku,
            "stock": c.stock_quantity,
            "min_threshold": c.min_alert_threshold,
            "is_low": is_low
        }
        inventory_summary.append(item_data)
        if is_low:
            low_stock.append(item_data)

    return {
        "status": "success",
        "total_items": len(components),
        "low_stock_count": len(low_stock),
        "low_stock_items": low_stock,
        "items": inventory_summary[:10]
    }


def tool_calculate_profit(db: Session, product_id: int = None) -> Dict[str, Any]:
    """Calculates revenue, product costs, platform fees, and net profit from orders."""
    query = db.query(models.Order)
    if product_id:
        query = query.filter(models.Order.product_id == product_id)
    orders = query.all()

    total_revenue = sum((o.sale_price or 0.0) * (o.quantity or 1) for o in orders)
    total_cost = sum((o.product_cost or 0.0) * (o.quantity or 1) for o in orders)
    total_fees = sum((o.platform_fee or 0.0) + (o.shipping_cost or 0.0) for o in orders)
    net_profit = sum((o.net_profit or 0.0) for o in orders)

    return {
        "status": "success",
        "total_orders": len(orders),
        "total_revenue": total_revenue,
        "total_cost": total_cost,
        "platform_fees_and_shipping": total_fees,
        "net_profit": net_profit,
        "profit_margin_percent": round((net_profit / total_revenue * 100), 2) if total_revenue > 0 else 0
    }


def tool_suggest_next_action(db: Session, project_id: int = None) -> Dict[str, Any]:
    """
    Analyzes active tasks, deadlines, and blockers to determine the single most high-priority next action.
    """
    tasks_query = db.query(models.Task).filter(models.Task.status != "done")
    if project_id:
        tasks_query = tasks_query.filter(models.Task.project_id == project_id)
    
    # Priority order: critical > high > medium > low
    pending_tasks = tasks_query.all()
    priority_map = {"critical": 0, "high": 1, "medium": 2, "low": 3}
    sorted_tasks = sorted(pending_tasks, key=lambda t: priority_map.get(t.priority.lower(), 4))

    # Check for active problems
    open_problems = db.query(models.Problem).filter(models.Problem.status == "open").all()

    if open_problems:
        prob = open_problems[0]
        return {
            "status": "success",
            "action_type": "resolve_blocker",
            "title": f"Resolve Blocker: {prob.title}",
            "details": prob.blocker_details,
            "urgency": "critical",
            "recommendation": f"Pehle problem #{prob.id} ({prob.title}) ko solve karein taake project progress ruk na jaye."
        }

    if sorted_tasks:
        top_task = sorted_tasks[0]
        proj = db.query(models.Project).filter(models.Project.id == top_task.project_id).first()
        return {
            "status": "success",
            "action_type": "complete_task",
            "task_id": top_task.id,
            "project_title": proj.title if proj else "Unknown",
            "title": top_task.title,
            "priority": top_task.priority,
            "due_date": top_task.due_date,
            "recommendation": f"Highest priority task: '{top_task.title}' for project '{proj.title if proj else ''}' (Priority: {top_task.priority})."
        }

    return {
        "status": "success",
        "action_type": "idle",
        "message": "All current tasks are completed! You can start a new milestone or convert an idea from the Ideas Inbox."
    }


def tool_generate_daily_briefing(db: Session) -> Dict[str, Any]:
    """
    Summarizes today's active projects, upcoming deadlines, pending tasks, and system health.
    """
    total_projects = db.query(models.Project).count()
    active_projects = db.query(models.Project).filter(models.Project.status == "active").all()
    pending_tasks = db.query(models.Task).filter(models.Task.status != "done").all()
    open_problems = db.query(models.Problem).filter(models.Problem.status == "open").all()
    low_stock = db.query(models.Component).filter(models.Component.stock_quantity <= models.Component.min_alert_threshold).all()

    return {
        "status": "success",
        "active_projects_count": len(active_projects),
        "active_projects": [{"id": p.id, "title": p.title, "progress": p.progress} for p in active_projects],
        "pending_tasks_count": len(pending_tasks),
        "critical_blockers_count": len(open_problems),
        "low_inventory_count": len(low_stock),
        "summary": f"Aapke {len(active_projects)} active projects hain, {len(pending_tasks)} pending tasks hain aur {len(open_problems)} blockers hain."
    }
