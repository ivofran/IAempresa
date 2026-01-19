"""Image processing module with OCR, table extraction, and document generation"""

import cv2
import numpy as np
import logging
from pathlib import Path
from PIL import Image
import pytesseract
import re
from typing import Dict, List, Optional
import json

logger = logging.getLogger(__name__)

# Configure pytesseract (update path if needed for Windows)
try:
    pytesseract.pytesseract.pytesseract_cmd = r'C:\Program Files\Tesseract-OCR\tesseract.exe'
except:
    pass


class OCREngine:
    """OCR processing using Tesseract"""
    
    def __init__(self):
        self.min_confidence = 0.3
    
    def extract_text(self, image_path: str) -> Dict:
        """Extract text from image using OCR"""
        try:
            if not Path(image_path).exists():
                return {'status': 'error', 'error': 'File not found'}
            
            # Open image
            img = Image.open(image_path)
            
            # Get image size
            width, height = img.size
            
            # Extract text using pytesseract
            text = pytesseract.image_to_string(img, lang='spa+eng')
            
            # Get detailed data for confidence
            data = pytesseract.image_to_data(img, output_type=pytesseract.Output.DICT)
            
            # Calculate average confidence
            confidences = [int(conf) for conf in data['conf'] if int(conf) > 0]
            avg_confidence = sum(confidences) / len(confidences) if confidences else 0
            
            # Count words
            words_count = len([w for w in text.split() if w.strip()])
            
            return {
                'status': 'success',
                'text': text.strip(),
                'confidence': round(avg_confidence / 100, 3),
                'image_size': {'width': width, 'height': height},
                'words_count': words_count,
                'language': 'spa+eng'
            }
        
        except Exception as e:
            logger.error(f"OCR extraction failed: {str(e)}")
            return {
                'status': 'error',
                'error': str(e),
                'text': '',
                'confidence': 0
            }
    
    def extract_structured_text(self, image_path: str) -> Dict:
        """Extract structured text (lines and paragraphs)"""
        try:
            if not Path(image_path).exists():
                return {'lines': [], 'paragraphs': []}
            
            img = Image.open(image_path)
            data = pytesseract.image_to_data(img, output_type=pytesseract.Output.DICT)
            
            # Extract lines
            lines = []
            current_line = []
            previous_top = None
            
            for i, text in enumerate(data['text']):
                if not text.strip():
                    continue
                
                top = data['top'][i]
                
                # Check if still on same line (same y position)
                if previous_top is None or abs(top - previous_top) < 10:
                    current_line.append(text)
                else:
                    if current_line:
                        lines.append(' '.join(current_line))
                    current_line = [text]
                
                previous_top = top
            
            if current_line:
                lines.append(' '.join(current_line))
            
            # Extract paragraphs (groups of consecutive lines)
            paragraphs = []
            current_paragraph = []
            
            for i, line in enumerate(lines):
                current_paragraph.append(line)
                
                # New paragraph after 2+ empty lines or long text
                if i < len(lines) - 1:
                    if len(current_paragraph) > 5 or (i % 10 == 0):
                        paragraphs.append('\n'.join(current_paragraph))
                        current_paragraph = []
            
            if current_paragraph:
                paragraphs.append('\n'.join(current_paragraph))
            
            return {
                'lines': lines,
                'paragraphs': [p.strip() for p in paragraphs if p.strip()]
            }
        
        except Exception as e:
            logger.error(f"Structured text extraction failed: {str(e)}")
            return {'lines': [], 'paragraphs': []}


class TableExtractor:
    """Extract tables and structured data from text"""
    
    def detect_table_structure(self, text: str) -> Dict:
        """Detect if text contains table structure"""
        try:
            # Simple heuristic: look for repeating delimiters, consistent spacing
            lines = text.split('\n')
            
            # Count lines with multiple spaces or pipe characters
            structured_lines = 0
            for line in lines:
                if '|' in line or line.count(' ') > 5:
                    structured_lines += 1
            
            has_table = structured_lines > len(lines) * 0.3
            
            return {
                'has_table_structure': has_table,
                'confidence': 0.5 if has_table else 0.0,
                'structured_lines': structured_lines,
                'total_lines': len(lines)
            }
        
        except Exception as e:
            logger.error(f"Table detection failed: {str(e)}")
            return {'has_table_structure': False, 'confidence': 0}
    
    def extract_table_from_text(self, text: str) -> List[Dict]:
        """Extract table data from text"""
        try:
            tables = []
            lines = text.split('\n')
            
            # Simple table extraction: consecutive non-empty lines
            current_table = []
            
            for line in lines:
                if line.strip():
                    # Split by multiple spaces or pipes
                    cells = [cell.strip() for cell in re.split(r'\s{2,}|\|', line) if cell.strip()]
                    if cells:
                        current_table.append(cells)
                elif current_table:
                    if len(current_table) > 1:  # Only save if multiple rows
                        tables.append({
                            'rows': current_table,
                            'columns': len(current_table[0]) if current_table else 0
                        })
                    current_table = []
            
            if current_table and len(current_table) > 1:
                tables.append({
                    'rows': current_table,
                    'columns': len(current_table[0]) if current_table else 0
                })
            
            return tables
        
        except Exception as e:
            logger.error(f"Table extraction failed: {str(e)}")
            return []
    
    def extract_numbers_and_amounts(self, text: str) -> List[Dict]:
        """Extract numbers and monetary amounts"""
        try:
            numbers = []
            
            # Extract currency amounts
            currency_pattern = r'(\$|€|£|¥)\s*([\d,]+\.?\d*)'
            for match in re.finditer(currency_pattern, text):
                numbers.append({
                    'type': 'currency',
                    'symbol': match.group(1),
                    'value': match.group(2),
                    'position': match.start()
                })
            
            # Extract decimal numbers
            number_pattern = r'\b\d+([.,]\d+)?\b'
            for match in re.finditer(number_pattern, text):
                numbers.append({
                    'type': 'number',
                    'value': match.group(0),
                    'position': match.start()
                })
            
            return numbers[:20]  # Limit to first 20
        
        except Exception as e:
            logger.error(f"Number extraction failed: {str(e)}")
            return []
    
    def extract_key_value_pairs(self, text: str) -> List[Dict]:
        """Extract key-value pairs from text"""
        try:
            pairs = []
            lines = text.split('\n')
            
            for line in lines:
                # Look for pattern: "key: value" or "key = value"
                match = re.match(r'^\s*([^:=]+)[:=]\s*(.+)$', line)
                if match:
                    key = match.group(1).strip()
                    value = match.group(2).strip()
                    
                    if len(key) > 2 and len(value) > 2:
                        pairs.append({
                            'key': key,
                            'value': value
                        })
            
            return pairs[:15]  # Limit to first 15
        
        except Exception as e:
            logger.error(f"Key-value extraction failed: {str(e)}")
            return []


class DocumentGenerator:
    """Generate documents in various formats"""
    
    def generate_pdf(self, text: str, title: str = "Document") -> Optional[str]:
        """Generate PDF from text"""
        try:
            from reportlab.lib.pagesizes import letter
            from reportlab.lib.styles import getSampleStyleSheet
            from reportlab.platypus import SimpleDocTemplate, Paragraph, Spacer
            from reportlab.lib.units import inch
            
            output_path = f"exports/{title.replace(' ', '_')}.pdf"
            Path("exports").mkdir(exist_ok=True)
            
            doc = SimpleDocTemplate(output_path, pagesize=letter)
            styles = getSampleStyleSheet()
            story = []
            
            # Add title
            story.append(Paragraph(title, styles['Heading1']))
            story.append(Spacer(1, 0.5*inch))
            
            # Add content
            for paragraph in text.split('\n\n'):
                if paragraph.strip():
                    story.append(Paragraph(paragraph, styles['Normal']))
                    story.append(Spacer(1, 0.2*inch))
            
            doc.build(story)
            return output_path
        
        except Exception as e:
            logger.error(f"PDF generation failed: {str(e)}")
            return None
    
    def generate_excel(self, tables: List[Dict], title: str = "Document") -> Optional[str]:
        """Generate Excel from table data"""
        try:
            import openpyxl
            from openpyxl.styles import Font, PatternFill
            
            output_path = f"exports/{title.replace(' ', '_')}.xlsx"
            Path("exports").mkdir(exist_ok=True)
            
            wb = openpyxl.Workbook()
            ws = wb.active
            ws.title = "Data"
            
            row = 1
            for table in tables:
                # Add header
                header_fill = PatternFill(start_color="CCCCCC", end_color="CCCCCC", fill_type="solid")
                header_font = Font(bold=True)
                
                for col_idx, cell_value in enumerate(table['rows'][0], 1):
                    cell = ws.cell(row=row, column=col_idx)
                    cell.value = cell_value
                    cell.fill = header_fill
                    cell.font = header_font
                
                row += 1
                
                # Add data rows
                for table_row in table['rows'][1:]:
                    for col_idx, cell_value in enumerate(table_row, 1):
                        ws.cell(row=row, column=col_idx).value = cell_value
                    row += 1
                
                row += 2  # Space between tables
            
            wb.save(output_path)
            return output_path
        
        except Exception as e:
            logger.error(f"Excel generation failed: {str(e)}")
            return None


class BatchProcessor:
    """Process multiple images in batch"""
    
    def __init__(self, max_images: int = 5):
        self.max_images = max_images
        self.ocr_engine = OCREngine()
        self.table_extractor = TableExtractor()
    
    def process_batch(self, image_paths: List[str]) -> List[Dict]:
        """Process multiple images"""
        try:
            if len(image_paths) > self.max_images:
                logger.warning(f"Batch size {len(image_paths)} exceeds limit {self.max_images}")
                image_paths = image_paths[:self.max_images]
            
            results = []
            for path in image_paths:
                try:
                    ocr_result = self.ocr_engine.extract_text(path)
                    
                    if ocr_result['status'] == 'success':
                        results.append({
                            'path': path,
                            'text': ocr_result['text'],
                            'confidence': ocr_result['confidence'],
                            'status': 'success'
                        })
                    else:
                        results.append({
                            'path': path,
                            'error': ocr_result.get('error'),
                            'status': 'error'
                        })
                
                except Exception as e:
                    results.append({
                        'path': path,
                        'error': str(e),
                        'status': 'error'
                    })
            
            return results
        
        except Exception as e:
            logger.error(f"Batch processing failed: {str(e)}")
            return []
