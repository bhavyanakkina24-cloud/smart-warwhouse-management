"""
Launcher for NEXUS Smart Warehouse Operations Platform
"""
import uvicorn
import os
import sys

if __name__ == "__main__":
    # Ensure current directory is in sys.path
    sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
    print("Starting NEXUS WMS Autonomous Intelligence Server on http://localhost:8000 ...")
    uvicorn.run("backend.server:app", host="0.0.0.0", port=8000, reload=False)
