#!/usr/bin/env python
"""
Simple backend starter script
Run from project root: python run-backend.py
"""
import os
import sys
from pathlib import Path

# Add backend to Python path
backend_path = Path(__file__).parent / "backend"
sys.path.insert(0, str(backend_path))
sys.path.insert(0, str(backend_path.parent))

# Now run uvicorn
import uvicorn

if __name__ == "__main__":
    uvicorn.run(
        "app.main:app",
        app_dir=str(backend_path),
        host="0.0.0.0",
        port=8000,
        reload=True,
    )
