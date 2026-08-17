"""
Vercel Serverless Entry Point
-----------------------------
Yeh file Vercel Cloud Serverless Function ke liye entry point hai.
Jab Vercel par API request aati hai, Vercel is file se FastAPI app ko execute karta hai.
"""

import sys
import os

# Root directory path ko Python sys.path mein add karte hain
CURRENT_DIR = os.path.dirname(os.path.abspath(__file__))
ROOT_DIR = os.path.dirname(CURRENT_DIR)
if ROOT_DIR not in sys.path:
    sys.path.insert(0, ROOT_DIR)

# FastAPI application import karte hain
from backend.app.main import app
