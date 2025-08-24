#!/usr/bin/env python3
"""
Startup script for the Anomaly Analyzer UI
Runs both the backend API server and frontend development server
"""

import subprocess
import sys
import os
import time
import signal
import threading
from pathlib import Path

def run_backend():
    """Run the Flask API server"""
    print("🚀 Starting Flask API server...")
    try:
        subprocess.run([sys.executable, "api_server.py"], check=True)
    except KeyboardInterrupt:
        print("\n🛑 Backend server stopped")
    except Exception as e:
        print(f"❌ Backend error: {e}")

def run_frontend():
    """Run the React development server"""
    print("🌐 Starting React development server...")
    try:
        # Install dependencies if needed
        if not os.path.exists("node_modules"):
            print("📦 Installing frontend dependencies...")
            subprocess.run(["npm", "install"], check=True)
        
        # Start the development server
        subprocess.run(["npm", "run", "dev"], check=True)
    except KeyboardInterrupt:
        print("\n🛑 Frontend server stopped")
    except Exception as e:
        print(f"❌ Frontend error: {e}")

def main():
    print("🎯 Anomaly Analyzer UI Startup")
    print("=" * 50)
    
    # Check if we're in the right directory
    if not os.path.exists("api_server.py"):
        print("❌ Error: api_server.py not found. Please run this script from the ui/ directory.")
        sys.exit(1)
    
    if not os.path.exists("package.json"):
        print("❌ Error: package.json not found. Please run this script from the ui/ directory.")
        sys.exit(1)
    
    print("✅ Starting both backend and frontend servers...")
    print("📡 Backend API: http://localhost:5000")
    print("🌐 Frontend UI: http://localhost:5173")
    print("=" * 50)
    
    # Start backend in a separate thread
    backend_thread = threading.Thread(target=run_backend, daemon=True)
    backend_thread.start()
    
    # Give backend time to start
    time.sleep(2)
    
    # Start frontend in main thread
    run_frontend()

if __name__ == "__main__":
    main()
