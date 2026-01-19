#!/usr/bin/env python
"""Simple Flask runner with error handling"""
import sys
import os
import logging

# Set up detailed logging
logging.basicConfig(
    level=logging.DEBUG,
    format='%(asctime)s - %(name)s - %(levelname)s - %(message)s'
)

print("=" * 60, flush=True)
print("Starting Flask Backend Server", flush=True)
print("=" * 60, flush=True)

try:
    print("[1] Importing app factory...", flush=True)
    from app import create_app
    
    print("[2] Creating app instance...", flush=True)
    app = create_app(os.getenv('FLASK_ENV', 'development'))
    
    print("[3] App instance created successfully", flush=True)
    print(f"[4] Running on http://127.0.0.1:5000", flush=True)
    print("=" * 60, flush=True)
    
    # Run with explicit threading support
    print("[5] Starting WSGI server...", flush=True)
    try:
        app.run(
            host='127.0.0.1',
            port=5000,
            debug=False,
            use_reloader=False,
            threaded=True
        )
    except KeyboardInterrupt:
        print("\nShutdown requested", flush=True)
    except Exception as e:
        print(f"Server error: {e}", flush=True)
        import traceback
        traceback.print_exc()
    
except Exception as e:
    print(f"ERROR: {str(e)}", flush=True)
    import traceback
    traceback.print_exc()
    sys.exit(1)
