"""Quick start script with better error handling"""
import os
import sys

# Set simple config
os.environ['USE_SIMPLE_CONFIG'] = '1'

# Add current directory to path
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))

print("=" * 60)
print("🚌 Starting Sleeper Bus Booking System...")
print("=" * 60)

try:
    import uvicorn
    from app.main import app
    
    print("\n✅ Application loaded successfully!")
    print("\n📍 Server will be available at:")
    print("   - API: http://localhost:8000")
    print("   - Docs: http://localhost:8000/docs")
    print("   - ReDoc: http://localhost:8000/redoc")
    print("\n" + "=" * 60)
    print("Press Ctrl+C to stop")
    print("=" * 60 + "\n")
    
    uvicorn.run(
        app,
        host="0.0.0.0",
        port=8000,
        log_level="info"
    )
except ImportError as e:
    print(f"\n❌ Import Error: {e}")
    print("\nTrying to identify the issue...")
    import traceback
    traceback.print_exc()
except Exception as e:
    print(f"\n❌ Error: {e}")
    import traceback
    traceback.print_exc()
