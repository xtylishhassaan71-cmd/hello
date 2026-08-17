"""
File Monitor (Watchdog) & Automation Trigger
--------------------------------------------
Yeh module background thread mein chalta hai aur project folder ko watch karta hai.
Jab bhi koi nayi file create hoti hai, delete hoti hai ya edit hoti hai:
1. Yeh event ko SQLite database (automation_logs) mein record karta hai.
2. AI Workspace ko real-time pata chal jata hai ke user ne files mein kya change kiya hai.
"""

import os
import threading
import time
from typing import Optional
from watchdog.observers import Observer
from watchdog.events import FileSystemEventHandler

from ..database import SessionLocal
from .. import models


class WorkspaceFileHandler(FileSystemEventHandler):
    """Event handler for file system changes."""

    def __init__(self, watch_dir: str):
        self.watch_dir = watch_dir

    def _log_event(self, event_type: str, file_path: str):
        # Ignore temporary, git, or sqlite files to avoid infinite loops
        rel_path = os.path.relpath(file_path, self.watch_dir)
        if any(ignored in rel_path for ignored in [".db", ".git", "__pycache__", ".tmp", "workspace.db-journal"]):
            return

        db = SessionLocal()
        try:
            desc = f"File {event_type.upper()}: {rel_path}"
            log = models.AutomationLog(
                trigger_type="file_change",
                event_description=desc,
                status="info"
            )
            db.add(log)
            db.commit()
            print(f"[FileMonitor] {desc}")
        except Exception as e:
            print(f"[FileMonitor Error] {e}")
        finally:
            db.close()

    def on_created(self, event):
        if not event.is_directory:
            self._log_event("created", event.src_path)

    def on_modified(self, event):
        if not event.is_directory:
            self._log_event("modified", event.src_path)

    def on_deleted(self, event):
        if not event.is_directory:
            self._log_event("deleted", event.src_path)


class FileMonitorManager:
    """Manages the background Watchdog observer thread."""

    def __init__(self):
        self.observer: Optional[Observer] = None
        self.is_running = False

    def start(self, path_to_watch: str):
        if self.is_running:
            return
        os.makedirs(path_to_watch, exist_ok=True)
        event_handler = WorkspaceFileHandler(path_to_watch)
        self.observer = Observer()
        self.observer.schedule(event_handler, path_to_watch, recursive=True)
        self.observer.daemon = True
        self.observer.start()
        self.is_running = True
        print(f"[FileMonitor] Started watching directory: {path_to_watch}")

    def stop(self):
        if self.observer and self.is_running:
            self.observer.stop()
            self.observer.join()
            self.is_running = False
            print("[FileMonitor] Stopped.")


file_monitor = FileMonitorManager()
