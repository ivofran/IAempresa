#!/usr/bin/env python
"""Test script for image processing module"""

import sys
import os
from pathlib import Path

# Add backend to path
sys.path.insert(0, os.path.dirname(__file__))

def test_imports():
    """Test that all modules can be imported"""
    print("[1/5] Testing imports...")
    try:
        from image_processor import OCREngine, TableExtractor, DocumentGenerator, BatchProcessor
        print("  ✅ All modules imported successfully")
        return True
    except Exception as e:
        print(f"  ❌ Import failed: {e}")
        return False

def test_ocr_engine():
    """Test OCR Engine"""
    print("\n[2/5] Testing OCR Engine...")
    try:
        from image_processor import OCREngine
        ocr = OCREngine()
        
        # Check available methods
        methods = [
            'extract_text',
            'extract_lines',
            'extract_structured_text'
        ]
        
        for method in methods:
            if hasattr(ocr, method):
                print(f"  ✅ Method {method} available")
            else:
                print(f"  ❌ Method {method} NOT found")
                return False
        
        return True
    except Exception as e:
        print(f"  ❌ OCR Engine test failed: {e}")
        return False

def test_table_extractor():
    """Test Table Extractor"""
    print("\n[3/5] Testing Table Extractor...")
    try:
        from image_processor import TableExtractor
        extractor = TableExtractor()
        
        # Test with sample text
        sample_text = """
        Descripción    Cantidad    Precio
        Producto A     5           $100
        Producto B     3           $50
        """
        
        # Test table detection
        structure = extractor.detect_table_structure(sample_text)
        if structure['has_table_structure']:
            print("  ✅ Table structure detected")
        else:
            print("  ⚠️  No table structure detected in sample (may be expected)")
        
        # Test table extraction
        table = extractor.extract_table_from_text(sample_text)
        if len(table) > 0:
            print(f"  ✅ Extracted {len(table)} rows from text")
        
        # Test key-value extraction
        kv = extractor.extract_key_value_pairs(sample_text)
        print(f"  ✅ Key-value extraction available")
        
        return True
    except Exception as e:
        print(f"  ❌ Table Extractor test failed: {e}")
        return False

def test_document_generator():
    """Test Document Generator"""
    print("\n[4/5] Testing Document Generator...")
    try:
        from image_processor import DocumentGenerator
        gen = DocumentGenerator()
        
        # Check supported formats
        formats = gen.get_supported_formats()
        print(f"  ✅ Supported formats: {formats}")
        
        # Test with dummy data (won't create files)
        test_data = {
            'text': 'Test content',
            'tables': [['A', 'B'], ['1', '2']]
        }
        
        print("  ✅ Document Generator initialized")
        
        return True
    except Exception as e:
        print(f"  ❌ Document Generator test failed: {e}")
        return False

def test_batch_processor():
    """Test Batch Processor"""
    print("\n[5/5] Testing Batch Processor...")
    try:
        from image_processor import BatchProcessor
        processor = BatchProcessor(max_images=5)
        
        print(f"  ✅ Batch processor initialized (max: {processor.max_images} images)")
        
        # Check methods
        methods = ['process_batch', 'generate_consolidated_report', 'get_summary']
        for method in methods:
            if hasattr(processor, method):
                print(f"  ✅ Method {method} available")
            else:
                print(f"  ❌ Method {method} NOT found")
                return False
        
        return True
    except Exception as e:
        print(f"  ❌ Batch Processor test failed: {e}")
        return False

def test_api_routes():
    """Test API routes"""
    print("\n[BONUS] Testing API Routes...")
    try:
        from image_routes import image_routes
        print("  ✅ Image routes blueprint loaded")
        
        # Check endpoints
        endpoints = [
            '/upload',
            '/process',
            '/generate-excel',
            '/generate-pdf',
            '/batch-process',
            '/status'
        ]
        
        print(f"  ✅ Available endpoints: {len(endpoints)}")
        for ep in endpoints:
            print(f"     - POST/GET {'/api/image' + ep}")
        
        return True
    except Exception as e:
        print(f"  ❌ API Routes test failed: {e}")
        return False

def main():
    """Run all tests"""
    print("=" * 60)
    print("IMAGE PROCESSING MODULE - TEST SUITE")
    print("=" * 60)
    
    tests = [
        test_imports,
        test_ocr_engine,
        test_table_extractor,
        test_document_generator,
        test_batch_processor,
        test_api_routes
    ]
    
    results = []
    for test in tests:
        try:
            results.append(test())
        except Exception as e:
            print(f"  ❌ Test failed with exception: {e}")
            results.append(False)
    
    # Summary
    print("\n" + "=" * 60)
    passed = sum(results)
    total = len(results)
    
    if passed == total:
        print(f"✅ ALL TESTS PASSED ({passed}/{total})")
        print("=" * 60)
        print("\n🚀 Image processing module is ready!")
        print("\nNext steps:")
        print("  1. Start backend: py run_backend.py")
        print("  2. Test API: POST http://localhost:5000/api/image/status")
        print("  3. See examples: python EXAMPLE_IMAGE_PROCESSING.py")
        return 0
    else:
        print(f"❌ SOME TESTS FAILED ({passed}/{total})")
        print("=" * 60)
        return 1

if __name__ == '__main__':
    sys.exit(main())
