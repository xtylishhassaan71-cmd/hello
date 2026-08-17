"""
System & Automation Logs API Endpoints
---------------------------------------
Provides live system metrics (CPU/RAM/Disk via psutil) and Watchdog file monitor logs.
"""

from fastapi import APIRouter, Depends
from sqlalchemy.orm import Session
from typing import List

from ..database import get_db
from .. import models
from ..automation.system_monitor import get_system_metrics

router = APIRouter(prefix="/api/system", tags=["system"])


@router.get("/metrics")
def get_metrics():
    """Live CPU, RAM, Disk and OS status."""
    return get_system_metrics()


@router.get("/automation-logs")
def get_automation_logs(limit: int = 50, db: Session = Depends(get_db)):
    """Watchdog and background automation event logs."""
    return db.query(models.AutomationLog).order_by(models.AutomationLog.created_at.desc()).limit(limit).all()
