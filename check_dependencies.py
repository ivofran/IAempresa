#!/usr/bin/env python
# -*- coding: utf-8 -*-
"""
Verify all dependencies are installed correctly
"""

import sys
import importlib
import subprocess

def check_package(package_name, import_name=None):
    """Check if a package is installed"""
    if import_name is None:
        import_name = package_name
    
    try:
        importlib.import_module(import_name)
        print(f"✅ {package_name:20} - OK")
        return True
    except ImportError:
        print(f"❌ {package_name:20} - NOT INSTALLED")
        return False

def main():
    print("\n" + "="*60)
    print("  DEPENDENCY VERIFICATION")
    print("="*60 + "\n")
    
    print("Python Version:")
    print(f"  {sys.version}\n")
    
    print("Checking required packages:\n")
    
    packages = [
        ("Flask", "flask"),
        ("Flask-CORS", "flask_cors"),
        ("SQLAlchemy", "sqlalchemy"),
        ("PyPDF2", "PyPDF2"),
        ("python-docx", "docx"),
        ("openpyxl", "openpyxl"),
        ("python-pptx", "pptx"),
        ("xlrd", "xlrd"),
        ("requests", "requests"),
    ]
    
    missing = []
    for package_name, import_name in packages:
        if not check_package(package_name, import_name):
            missing.append(package_name)
    
    print("\n" + "-"*60)
    
    if not missing:
        print("✅ All required packages are installed!\n")
        return 0
    else:
        print(f"\n❌ Missing packages: {', '.join(missing)}\n")
        print("Installing missing packages...")
        
        # Install missing packages
        for package in missing:
            print(f"\nInstalling {package}...")
            try:
                subprocess.check_call([sys.executable, "-m", "pip", "install", package, "-q"])
                print(f"  ✅ {package} installed successfully")
            except subprocess.CalledProcessError:
                print(f"  ❌ Failed to install {package}")
                return 1
        
        print("\n✅ All packages installed!\n")
        return 0

if __name__ == '__main__':
    sys.exit(main())
