"""
Database Configuration & Engine Setup
--------------------------------------
Yeh file SQLite database banati hai aur backend ko database ke sath connect karti hai.
SQLite ek local serverless database hai, jo aapke system par 'workspace.db' file ke roop mein save hota hai.
"""

import os
from sqlalchemy import create_engine
from sqlalchemy.orm import declarative_base, sessionmaker

# Database file ka path define karte hain
BASE_DIR = os.path.dirname(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))

# Vercel / Cloud serverless environment support (Vercel par sirf /tmp writable hota hai)
if os.environ.get("VERCEL") or os.environ.get("AWS_LAMBDA_FUNCTION_NAME") or not os.access(BASE_DIR, os.W_OK):
    DATA_DIR = "/tmp"
else:
    DATA_DIR = os.path.join(BASE_DIR, "data")

os.makedirs(DATA_DIR, exist_ok=True)

DB_PATH = os.path.join(DATA_DIR, "workspace.db")
SQLALCHEMY_DATABASE_URL = f"sqlite:///{DB_PATH}"

# SQLite Engine banate hain (check_same_thread=False zaroori hai multi-threading ke liye)
engine = create_engine(
    SQLALCHEMY_DATABASE_URL, 
    connect_args={"check_same_thread": False}
)

# Har API request ke liye fresh database session create karne ke liye sessionmaker
SessionLocal = sessionmaker(autocommit=False, autoflush=False, bind=engine)

# Base class jis se hamari saari database tables inherit karengi
Base = declarative_base()

def get_db():
    """
    Dependency helper: API endpoints ko temporary DB session deta hai 
    aur kaam khatam hone par session safely close kar deta hai.
    """
    db = SessionLocal()
    try:
        yield db
    finally:
        db.close()
