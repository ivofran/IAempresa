"""Batch Processor - Process multiple images in sequence"""

import os
import logging
from pathlib import Path
from typing import List, Dict, Any
from .ocr_engine import OCREngine
from .table_extractor import TableExtractor
from .document_generator import DocumentGenerator

logger = logging.getLogger(__name__)


class BatchProcessor:
    """Process multiple images and generate consolidated reports"""
    
    def __init__(self, max_images: int = 5):
        """
        Initialize batch processor
        
        Args:
            max_images: Maximum number of images to process per batch
        """
        self.max_images = max_images
        self.ocr_engine = OCREngine()
        self.table_extractor = TableExtractor()
        self.doc_generator = DocumentGenerator()
        self.results = []
    
    def process_batch(self, image_paths: List[str]) -> Dict[str, Any]:
        """
        Process multiple images and extract all data
        
        Args:
            image_paths: List of paths to images
            
        Returns:
            dict with processing results for all images
        """
        try:
            # Limit to max_images
            image_paths = image_paths[:self.max_images]
            
            self.results = []
            consolidated_data = {
                'text_blocks': [],
                'tables': [],
                'numbers': [],
                'all_text': []
            }
            
            for idx, image_path in enumerate(image_paths, 1):
                logger.info(f"Processing image {idx}/{len(image_paths)}: {image_path}")
                
                # OCR extraction
                ocr_result = self.ocr_engine.extract_structured_text(image_path)
                
                if ocr_result['status'] == 'success':
                    # Extract tables
                    table_result = self.table_extractor.detect_table_structure(ocr_result['text'])
                    table_data = self.table_extractor.extract_table_from_text(ocr_result['text'])
                    
                    # Extract numbers
                    numbers = self.table_extractor.extract_numbers_and_amounts(ocr_result['text'])
                    
                    # Key-value pairs
                    kv_pairs = self.table_extractor.extract_key_value_pairs(ocr_result['text'])
                    
                    # Store individual result
                    result = {
                        'image': Path(image_path).name,
                        'text': ocr_result['text'],
                        'table_detected': table_result['has_table_structure'],
                        'table_data': table_data,
                        'numbers': numbers,
                        'key_values': kv_pairs,
                        'confidence': ocr_result.get('confidence', 0)
                    }
                    
                    self.results.append(result)
                    
                    # Consolidate data
                    consolidated_data['text_blocks'].append({
                        'image': Path(image_path).name,
                        'text': ocr_result['text']
                    })
                    
                    if table_data:
                        consolidated_data['tables'].extend(table_data)
                    
                    consolidated_data['numbers'].extend(numbers)
                    consolidated_data['all_text'].append(ocr_result['text'])
                else:
                    logger.warning(f"Failed to process {image_path}: {ocr_result.get('error')}")
            
            return {
                'status': 'success',
                'total_images': len(image_paths),
                'processed_images': len(self.results),
                'individual_results': self.results,
                'consolidated_data': consolidated_data
            }
            
        except Exception as e:
            logger.error(f"Batch processing failed: {str(e)}")
            return {
                'status': 'error',
                'error': str(e)
            }
    
    def generate_consolidated_report(self, output_format: str = 'excel', 
                                    output_path: str = None) -> bool:
        """
        Generate consolidated report from all processed images
        
        Args:
            output_format: Format to generate ('excel', 'word', 'pdf')
            output_path: Path where to save the report
            
        Returns:
            True if successful, False otherwise
        """
        try:
            if not self.results:
                logger.warning("No processed images to report on")
                return False
            
            # Prepare consolidated data
            consolidated = {
                'tables': [],
                'text': '\n\n'.join([
                    f"--- {r['image']} ---\n{r['text']}"
                    for r in self.results
                ])
            }
            
            # Collect all tables
            for result in self.results:
                if result['table_data']:
                    consolidated['tables'].extend(result['table_data'])
            
            # Generate report
            if output_format == 'excel':
                return self.doc_generator.create_excel(
                    consolidated,
                    output_path or 'report.xlsx',
                    f'Reporte de {len(self.results)} imagen(es)'
                )
            elif output_format == 'word':
                return self.doc_generator.create_word(
                    consolidated,
                    output_path or 'report.docx',
                    f'Reporte de {len(self.results)} imagen(es)'
                )
            elif output_format == 'pdf':
                return self.doc_generator.create_pdf(
                    consolidated,
                    output_path or 'report.pdf',
                    f'Reporte de {len(self.results)} imagen(es)'
                )
            else:
                logger.error(f"Unsupported format: {output_format}")
                return False
            
        except Exception as e:
            logger.error(f"Report generation failed: {str(e)}")
            return False
    
    def get_summary(self) -> Dict[str, Any]:
        """Get summary of batch processing results"""
        if not self.results:
            return {'total_images': 0, 'summary': 'No images processed'}
        
        total_text = sum(len(r['text']) for r in self.results)
        total_tables = sum(len(r['table_data']) for r in self.results)
        total_numbers = sum(len(r['numbers']) for r in self.results)
        avg_confidence = sum(r['confidence'] for r in self.results) / len(self.results)
        
        return {
            'total_images': len(self.results),
            'total_characters': total_text,
            'total_tables_detected': total_tables,
            'total_numbers_extracted': total_numbers,
            'average_confidence': round(avg_confidence, 2),
            'images': [Path(r['image']).name for r in self.results]
        }
