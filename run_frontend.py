#!/usr/bin/env python3
"""Simple Flask server to serve the frontend"""
from flask import Flask, send_from_directory, render_template_string
import os

app = Flask(__name__, static_folder='frontend', static_url_path='')

@app.route('/')
def index():
    """Serve index.html"""
    return send_from_directory('frontend', 'index.html')

@app.route('/<path:path>')
def serve_static(path):
    """Serve static files"""
    return send_from_directory('frontend', path)

if __name__ == '__main__':
    print("[+] Iniciando servidor frontend en http://localhost:8000")
    app.run(host='0.0.0.0', port=8000, debug=False)
