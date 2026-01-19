#!/usr/bin/env python
"""Simple Flask runner - no RELOADER, no issues"""
import sys
import os

# Disable Flask's reloader which can cause issues on Windows
os.environ['WERKZEUG_RUN_MAIN'] = 'true'

print("[1] Starting Backend Server", flush=True, file=sys.stderr)

try:
    from app import create_app
    app = create_app()
    
    print("[2] Flask app created - starting WSGI server", flush=True, file=sys.stderr)
    print("[3] Server listening on http://127.0.0.1:5000", flush=True, file=sys.stderr)
    
    # Start server with all safety measures
    app.run(
        host='127.0.0.1',
        port=5000,
        debug=False,
        use_reloader=False,
        use_debugger=False,
        threaded=True,
        # This should keep the process alive
    )
    
except KeyboardInterrupt:
    print("[X] Server interrupted", flush=True, file=sys.stderr)
except Exception as e:
    print(f"[E] {e}", flush=True, file=sys.stderr)
    sys.exit(1)
