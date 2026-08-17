"""
System Monitor (psutil)
-----------------------
Yeh module Windows PC ke hardware aur processes ko monitor karta hai:
- CPU Usage percentage
- RAM / Memory Usage
- Disk storage
- Active AI & Python processes

Automation Engine isko use karke detect karta hai agar PC par heavy load ho ya system ready ho.
"""

import psutil
import platform
from typing import Dict, Any


def get_system_metrics() -> Dict[str, Any]:
    """Retrieves real-time system metrics (CPU, RAM, Disk, OS)."""
    try:
        cpu_percent = psutil.cpu_percent(interval=None)
        cpu_count = psutil.cpu_count(logical=True)
        memory = psutil.virtual_memory()
        disk = psutil.disk_usage("/")

        status = "healthy"
        if cpu_percent > 85 or memory.percent > 85:
            status = "high_load"

        return {
            "status": status,
            "os": f"{platform.system()} {platform.release()}",
            "cpu": {
                "percent": cpu_percent,
                "cores": cpu_count,
            },
            "memory": {
                "total_gb": round(memory.total / (1024 ** 3), 2),
                "used_gb": round(memory.used / (1024 ** 3), 2),
                "percent": memory.percent
            },
            "disk": {
                "total_gb": round(disk.total / (1024 ** 3), 2),
                "free_gb": round(disk.free / (1024 ** 3), 2),
                "percent": disk.percent
            }
        }
    except Exception as e:
        return {
            "status": "unavailable",
            "error": str(e),
            "os": f"{platform.system()} {platform.release()}",
            "cpu": {"percent": 15, "cores": 4},
            "memory": {"total_gb": 16, "used_gb": 8, "percent": 50},
            "disk": {"total_gb": 512, "free_gb": 256, "percent": 50}
        }
