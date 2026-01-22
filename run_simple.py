"""
Simple runner for the Sleeper Bus Booking System
Uses SQLite instead of PostgreSQL and runs without Redis
"""
import sys
import os

# Add app directory to path
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))

# Set simple config
os.environ['USE_SIMPLE_CONFIG'] = '1'

import uvicorn
from app.main import app

if __name__ == "__main__":
    print("=" * 60)
    print("🚌 Sleeper Bus Booking System - Simple Mode")
    print("=" * 60)
    print("\n📋 Starting server...")
    print("   - Using SQLite database (no PostgreSQL needed)")
    print("   - Running without Redis cache")
    print("   - API will be available at: http://localhost:8000")
    print("   - API Docs: http://localhost:8000/docs")
    print("   - Alternative Docs: http://localhost:8000/redoc")
    print("\n⚠️  Note: This is a simplified mode for quick testing")
    print("   For production, use PostgreSQL and Redis with docker-compose")
    print("\n" + "=" * 60)
    print("Press Ctrl+C to stop the server")
    print("=" * 60 + "\n")
    
    uvicorn.run(
        "app.main:app",
        host="0.0.0.0",
        port=8000,
        reload=True,
        log_level="info"
    )
