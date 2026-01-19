#!/usr/bin/env python
"""Simple Flask server launcher"""
import os
import sys

# Clean environment
os.environ.pop('WERKZEUG_SERVER_FD', None)
os.environ.pop('WERKZEUG_RUN_MAIN', None)

try:
    from app import create_app
    app = create_app()
    print("[✓] Backend iniciado en http://127.0.0.1:5000", flush=True)
    app.run(host='127.0.0.1', port=5000, debug=False, use_reloader=False)
except Exception as e:
    print(f"[✗] Error: {e}", flush=True)
    sys.exit(1)
