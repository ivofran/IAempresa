"""
IMAGE PROCESSING MODULE - Complete Example and Usage Guide

This module provides multimodal image processing capabilities integrated with Flask backend
and RAG System, enabling:
- OCR (Optical Character Recognition)
- Table extraction
- Document generation (Excel, Word, PDF)
- Batch processing
"""

# ============================================================================
# 1. EXAMPLE: Process a Single Image
# ============================================================================

from image_processor import OCREngine, TableExtractor, DocumentGenerator

def example_single_image():
    """Process a single image and extract all data"""
    
    # Initialize engine
    ocr = OCREngine()
    table_extractor = TableExtractor()
    
    # OCR extraction
    result = ocr.extract_structured_text('uploads/images/invoice.jpg')
    
    print("=== Extracted Text ===")
    print(result['text'][:500])  # First 500 characters
    
    # Detect tables
    table_result = table_extractor.detect_table_structure(result['text'])
    print(f"\nTable detected: {table_result['has_table_structure']}")
    
    # Extract tables
    tables = table_extractor.extract_table_from_text(result['text'])
    print(f"Number of tables: {len(tables)}")
    
    # Extract numbers and amounts
    numbers = table_extractor.extract_numbers_and_amounts(result['text'])
    print(f"Numbers found: {numbers}")
    
    # Extract key-value pairs
    kv = table_extractor.extract_key_value_pairs(result['text'])
    print(f"Key-value pairs: {kv}")
    
    return result


# ============================================================================
# 2. EXAMPLE: Generate Documents from Extracted Data
# ============================================================================

def example_generate_documents():
    """Generate Excel, Word, and PDF from extracted data"""
    
    # Sample extracted data
    data = {
        'text': '''
            FACTURA #001
            Fecha: 2024-01-14
            Cliente: Juan Pérez
            
            Descripción      Cantidad    Precio    Total
            Servicio A       5           $100      $500
            Servicio B       3           $50       $150
            
            TOTAL: $650
        ''',
        'tables': [
            [
                ['Descripción', 'Cantidad', 'Precio', 'Total'],
                ['Servicio A', '5', '$100', '$500'],
                ['Servicio B', '3', '$50', '$150']
            ]
        ]
    }
    
    doc_gen = DocumentGenerator()
    
    # Create Excel
    excel_success = doc_gen.create_excel(
        data,
        'output/factura.xlsx',
        'Factura #001'
    )
    print(f"Excel created: {excel_success}")
    
    # Create Word
    word_success = doc_gen.create_word(
        data,
        'output/factura.docx',
        'Factura #001'
    )
    print(f"Word document created: {word_success}")
    
    # Create PDF
    pdf_success = doc_gen.create_pdf(
        data,
        'output/factura.pdf',
        'Factura #001'
    )
    print(f"PDF created: {pdf_success}")


# ============================================================================
# 3. EXAMPLE: Batch Process Multiple Images
# ============================================================================

def example_batch_processing():
    """Process multiple images and generate consolidated report"""
    
    from image_processor import BatchProcessor
    
    # Initialize batch processor
    processor = BatchProcessor(max_images=5)
    
    # List of images to process
    images = [
        'uploads/images/factura_1.jpg',
        'uploads/images/factura_2.jpg',
        'uploads/images/tabla_1.jpg'
    ]
    
    # Process batch
    result = processor.process_batch(images)
    
    print("=== Batch Processing Results ===")
    print(f"Total images: {result['total_images']}")
    print(f"Processed: {result['processed_images']}")
    
    # Generate consolidated report
    success = processor.generate_consolidated_report(
        output_format='excel',
        output_path='output/consolidated_report.xlsx'
    )
    print(f"Report generated: {success}")
    
    # Get summary
    summary = processor.get_summary()
    print(f"\nSummary: {summary}")


# ============================================================================
# 4. API ENDPOINTS - Usage Examples
# ============================================================================

"""
API ENDPOINTS AVAILABLE:

1. Upload Image
   POST /api/image/upload
   Body: multipart/form-data with 'file' field
   Response: {filename, filepath, file_size}

2. Process Single Image
   POST /api/image/process
   Body: {"filepath": "uploads/images/filename.jpg"}
   Response: {text, tables, numbers, confidence, ...}

3. Generate Excel
   POST /api/image/generate-excel
   Body: {
       "data": {text, tables},
       "title": "Document Title"
   }
   Response: Excel file (download)

4. Generate PDF
   POST /api/image/generate-pdf
   Body: {
       "data": {text, tables},
       "title": "Document Title"
   }
   Response: PDF file (download)

5. Batch Process
   POST /api/image/batch-process
   Body: {
       "filepaths": ["path1.jpg", "path2.jpg"],
       "output_format": "excel|word|pdf"
   }
   Response: {consolidated_data, summary, report_path}

6. Get Status
   GET /api/image/status
   Response: {features, supported_formats, capabilities}
"""

# ============================================================================
# 5. PYTHON CLIENT EXAMPLES
# ============================================================================

import requests
import json

def api_upload_image(filepath):
    """Upload image via API"""
    with open(filepath, 'rb') as f:
        files = {'file': f}
        response = requests.post(
            'http://localhost:5000/api/image/upload',
            files=files
        )
    return response.json()

def api_process_image(filepath):
    """Process image via API"""
    response = requests.post(
        'http://localhost:5000/api/image/process',
        json={'filepath': filepath}
    )
    return response.json()

def api_generate_excel(data, title="Document"):
    """Generate Excel via API"""
    response = requests.post(
        'http://localhost:5000/api/image/generate-excel',
        json={'data': data, 'title': title}
    )
    
    # Save file
    with open('output.xlsx', 'wb') as f:
        f.write(response.content)
    
    return True

def api_batch_process(filepaths, output_format='excel'):
    """Batch process images via API"""
    response = requests.post(
        'http://localhost:5000/api/image/batch-process',
        json={'filepaths': filepaths, 'output_format': output_format}
    )
    return response.json()


# ============================================================================
# 6. COMPLETE WORKFLOW EXAMPLE
# ============================================================================

def complete_workflow_example():
    """Complete workflow: upload, process, extract, generate"""
    
    print("=" * 60)
    print("COMPLETE IMAGE PROCESSING WORKFLOW")
    print("=" * 60)
    
    # Step 1: Upload image via API
    print("\n[1] Uploading image...")
    upload_result = api_upload_image('sample_invoice.jpg')
    filepath = upload_result['filepath']
    print(f"✓ Uploaded: {filepath}")
    
    # Step 2: Process image
    print("\n[2] Processing image...")
    process_result = api_process_image(filepath)
    
    if process_result['status'] == 'success':
        print(f"✓ Extracted {process_result['word_count']} words")
        print(f"✓ Confidence: {process_result['confidence']}%")
        print(f"✓ Tables detected: {process_result['table_detected']}")
    
    # Step 3: Generate documents
    print("\n[3] Generating documents...")
    
    # Extract data for document generation
    doc_data = {
        'text': process_result['text'],
        'tables': process_result['tables']
    }
    
    # Generate Excel
    api_generate_excel(doc_data, "Invoice Report")
    print("✓ Excel generated: output.xlsx")
    
    # Generate PDF
    response = requests.post(
        'http://localhost:5000/api/image/generate-pdf',
        json={'data': doc_data, 'title': "Invoice Report"}
    )
    with open('output.pdf', 'wb') as f:
        f.write(response.content)
    print("✓ PDF generated: output.pdf")
    
    print("\n" + "=" * 60)
    print("WORKFLOW COMPLETE")
    print("=" * 60)


# ============================================================================
# 7. RUN EXAMPLES
# ============================================================================

if __name__ == '__main__':
    print("Image Processing Module - Usage Examples\n")
    
    # Uncomment to run examples:
    # example_single_image()
    # example_generate_documents()
    # example_batch_processing()
    # complete_workflow_example()
    
    print("See docstrings and examples above for usage instructions.")
