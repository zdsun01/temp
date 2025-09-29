#!/usr/bin/env python3
"""
AuroraBid API Startup Script
Simple script to start the FastAPI backend locally
"""

import sys
import os
import subprocess
from pathlib import Path

def check_dependencies():
    """Check if required dependencies are installed"""
    required_packages = [
        'fastapi', 'uvicorn', 'pydantic', 'yaml', 'psutil', 'pandas', 'numpy'
    ]

    missing = []
    for package in required_packages:
        try:
            __import__(package)
        except ImportError:
            missing.append(package)

    if missing:
        print(f"Missing required packages: {', '.join(missing)}")
        print("Install them with: pip install -r requirements.txt")
        return False
    return True

def main():
    """Main startup function"""
    print("Starting AuroraBid API Server...")

    # Check if we're in the right directory
    if not Path("src/api/main.py").exists():
        print("Error: src/api/main.py not found. Run from the AuroraBid root directory.")
        sys.exit(1)

    # Check dependencies
    if not check_dependencies():
        sys.exit(1)

    # Set Python path
    os.environ['PYTHONPATH'] = str(Path.cwd())

    print("Dependencies checked")
    print("Environment configured")
    print("Starting server on http://localhost:8000")
    print("API docs available at http://localhost:8000/docs")
    print("\nPress Ctrl+C to stop the server\n")

    try:
        # Start the server
        subprocess.run([
            sys.executable, "-m", "uvicorn",
            "src.api.main:app",
            "--host", "0.0.0.0",
            "--port", "8000",
            "--reload"
        ])
    except KeyboardInterrupt:
        print("\nServer stopped by user")
    except Exception as e:
        print(f"Error starting server: {e}")
        sys.exit(1)

if __name__ == "__main__":
    main()