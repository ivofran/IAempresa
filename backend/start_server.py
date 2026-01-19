#!/usr/bin/env python
"""Simple Flask runner for Windows - without reloader issues"""

import os
import sys
import socket

# Forzar IPv4 en Windows
socket.setdefaulttimeout(30)

# Ensure we're using the correct environment
os.environ['FLASK_APP'] = 'app.py'
os.environ['FLASK_ENV'] = 'production'

def main():
    print("Starting Exanet AI Backend Server...", flush=True)
    
    try:
        # Import Flask app
        from app import create_app
        
        # Create Flask app
        app = create_app()
        
        print("✓ Flask app created successfully", flush=True)
        print("✓ Starting server on http://127.0.0.1:5000", flush=True)
        print("✓ Press Ctrl+C to stop", flush=True)
        print("", flush=True)
        
        # Run with app.run() - simpler and more reliable on Windows
        # Use 0.0.0.0 to escuchar en todos los interfaces
        app.run(
            host='0.0.0.0',
            port=5000,
            debug=False,
            use_reloader=False,
            use_debugger=False,
            threaded=True,
        )
        
    except KeyboardInterrupt:
        print("\n✓ Server stopped", flush=True)
        sys.exit(0)
    except Exception as e:
        print(f"✗ Error: {e}", flush=True)
        import traceback
        traceback.print_exc()
        sys.exit(1)

if __name__ == '__main__':
    main()
