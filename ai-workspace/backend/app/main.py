"""
FastAPI Main Application Entry Point
-------------------------------------
Yeh backend ka main center hai jo:
1. Database tables create karta hai.
2. Initial demo data seed karta hai taake aap foran system test kar sakein.
3. Watchdog background file monitor ko start karta hai.
4. Saaray API routes register karta hai.
5. Modern Frontend UI serve karta hai.
"""

import os
from contextlib import asynccontextmanager
from fastapi import FastAPI
from fastapi.middleware.cors import CORSMiddleware
from fastapi.staticfiles import StaticFiles
from fastapi.responses import FileResponse

from .database import engine, Base, SessionLocal
from . import models
from .automation.file_monitor import file_monitor
from .routes import projects, ideas, products, inventory, finance, knowledge, ai_assistant, system

# Path references
APP_DIR = os.path.dirname(os.path.abspath(__file__))
BACKEND_DIR = os.path.dirname(APP_DIR)
ROOT_DIR = os.path.dirname(BACKEND_DIR)
FRONTEND_DIR = os.path.join(ROOT_DIR, "frontend")
DATA_DIR = os.path.join(ROOT_DIR, "data")


def seed_initial_data():
    """Seeds rich starter data if database is empty so beginner can explore immediately."""
    db = SessionLocal()
    try:
        if db.query(models.Project).count() == 0:
            print("[Init] Seeding initial sample data for AI Workspace...")
            
            # 1. Projects
            p1 = models.Project(
                title="Autonomous AI Drone with Computer Vision",
                category="personal",
                goal="ESP32 + Raspberry Pi autonomous obstacle avoidance drone",
                requirements="ESP32, Camera, Ultrasonic sensors, PID motor control",
                budget=250.0,
                deadline="2026-09-30",
                status="active",
                progress=45
            )
            p2 = models.Project(
                title="Upwork: Industrial Defect Detection System",
                category="client",
                client_name="Apex Robotics Inc.",
                goal="Real-time defect classification using YOLOv8 and Python FastAPI",
                requirements="Deliver production Docker container and REST API by end of month",
                budget=1200.0,
                deadline="2026-09-15",
                status="active",
                progress=70
            )
            db.add_all([p1, p2])
            db.commit()
            db.refresh(p1)
            db.refresh(p2)

            # 2. Milestones & Tasks
            m1 = models.Milestone(project_id=p1.id, title="Hardware Assembly & Wiring", due_date="2026-08-25", status="completed")
            m2 = models.Milestone(project_id=p1.id, title="Flight Controller PID Tuning", due_date="2026-09-05", status="in_progress")
            m3 = models.Milestone(project_id=p2.id, title="Model Training & Optimization", due_date="2026-08-20", status="completed")
            db.add_all([m1, m2, m3])
            db.commit()

            t1 = models.Task(project_id=p1.id, milestone_id=m2.id, title="Calibrate MPU6050 Gyroscope filters", priority="high", status="in_progress")
            t2 = models.Task(project_id=p1.id, milestone_id=m2.id, title="Test failsafe return-to-home protocol", priority="critical", status="todo")
            t3 = models.Task(project_id=p2.id, milestone_id=m3.id, title="Export ONNX model and benchmark latency on RTX 4090", priority="high", status="done")
            t4 = models.Task(project_id=p2.id, title="Package FastAPI Docker container for client demo", priority="critical", status="todo", due_date="2026-08-28")
            db.add_all([t1, t2, t3, t4])

            # 3. Inventory Components
            c1 = models.Component(name="ESP32-WROOM-32D Development Board", sku="COMP-ESP32-01", category="microcontrollers", stock_quantity=12, min_alert_threshold=5, unit_cost=4.50, supplier="Mouser")
            c2 = models.Component(name="MPU-6050 6-DOF IMU Sensor", sku="COMP-MPU6050", category="sensors", stock_quantity=3, min_alert_threshold=5, unit_cost=2.20, supplier="AliExpress")
            c3 = models.Component(name="2207 2400KV Brushless Motor", sku="COMP-MTR-2207", category="actuators", stock_quantity=8, min_alert_threshold=4, unit_cost=14.00, supplier="GetFPV")
            c4 = models.Component(name="4S 1500mAh 100C LiPo Battery", sku="COMP-BAT-4S", category="power", stock_quantity=2, min_alert_threshold=3, unit_cost=22.50, supplier="Tattu")
            db.add_all([c1, c2, c3, c4])
            db.commit()
            db.refresh(c1)
            db.refresh(c2)
            db.refresh(c3)
            db.refresh(c4)

            # 4. Products & BOM
            prod1 = models.Product(
                project_id=p1.id,
                name="AI Explorer Drone Kit - v1.0",
                sku="PROD-DRONE-01",
                version="v1.0",
                description="Complete open-source autonomous drone kit with ESP32 flight controller.",
                price=199.00,
                cost=85.00,
                stock=4,
                status="active"
            )
            db.add(prod1)
            db.commit()
            db.refresh(prod1)

            # Link BOM
            bom1 = models.ProductBOM(product_id=prod1.id, component_id=c1.id, quantity_needed=1)
            bom2 = models.ProductBOM(product_id=prod1.id, component_id=c2.id, quantity_needed=1)
            bom3 = models.ProductBOM(product_id=prod1.id, component_id=c3.id, quantity_needed=4)
            bom4 = models.ProductBOM(product_id=prod1.id, component_id=c4.id, quantity_needed=1)
            db.add_all([bom1, bom2, bom3, bom4])

            # 5. Orders & Finance
            o1 = models.Order(product_id=prod1.id, customer_name="TechLab Academy", quantity=2, sale_price=199.00, platform_fee=15.00, shipping_cost=18.00, product_cost=85.00, net_profit=195.00, status="completed")
            db.add(o1)

            # 6. Ideas
            i1 = models.Idea(title="Smart Agriculture Soil Moisture AI Mesh", description="Solar powered ESP32 mesh network analyzing soil health and triggering water valves", category="IoT", score=9, status="inbox")
            i2 = models.Idea(title="AI Voice Controlled CNC PCB Milling Machine", description="Use local LLM voice agent to generate G-Code and mill prototypes", category="Robotics", score=8, status="researching")
            db.add_all([i1, i2])

            # 7. Decisions & Problems
            d1 = models.Decision(project_id=p1.id, title="Switched from Arduino to ESP-IDF", rationale="Needed dual-core multitasking and FreeRTOS for gyro sampling rate @ 1kHz.")
            prob1 = models.Problem(project_id=p1.id, title="I2C Bus noise on motor throttle up", blocker_details="Gyro readings spike when motors exceed 70% throttle due to ESC electromagnetic interference.", resolution="Added 0.1uF ceramic decoupling capacitor and shielded wire.", status="resolved")
            db.add_all([d1, prob1])

            # 8. Knowledge Note
            k1 = models.KnowledgeItem(project_id=p1.id, title="PID Tuning Cheat Sheet", category="note", content="Proportional (P) fixes immediate error. Derivative (D) prevents overshoot. Integral (I) fixes steady state wind drift.")
            db.add(k1)

            db.commit()
            print("[Init] Starter data seeded successfully.")
    except Exception as e:
        print(f"[Init Warning] Could not seed starter data: {e}")
    finally:
        db.close()


@asynccontextmanager
async def lifespan(app: FastAPI):
    # Startup
    try:
        Base.metadata.create_all(bind=engine)
        seed_initial_data()
    except Exception as e:
        print(f"[Startup Warning] DB Init error: {e}")

    # Watchdog monitor runs locally (skipped on cloud serverless read-only containers)
    if not os.environ.get("VERCEL"):
        try:
            file_monitor.start(DATA_DIR)
        except Exception as e:
            print(f"[FileMonitor Warning] {e}")

    yield

    # Shutdown
    if not os.environ.get("VERCEL"):
        try:
            file_monitor.stop()
        except Exception:
            pass


app = FastAPI(
    title="AI Workspace / Project Engineer",
    description="Unified Workspace for AI Agent, Automation Engineering, Projects, Inventory & Finance",
    version="1.0.0",
    lifespan=lifespan
)

# CORS Middleware
app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

# Include API Routers
app.include_router(projects.router)
app.include_router(ideas.router)
app.include_router(products.router)
app.include_router(inventory.router)
app.include_router(finance.router)
app.include_router(knowledge.router)
app.include_router(ai_assistant.router)
app.include_router(system.router)

# Mount Static Files (Frontend UI)
if os.path.exists(FRONTEND_DIR):
    app.mount("/static", StaticFiles(directory=FRONTEND_DIR), name="static")

@app.get("/")
def serve_index():
    index_file = os.path.join(FRONTEND_DIR, "index.html")
    if os.path.exists(index_file):
        return FileResponse(index_file)
    return {"message": "AI Workspace API is running. Frontend directory created."}
