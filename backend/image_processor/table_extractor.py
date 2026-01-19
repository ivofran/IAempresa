"""Table Extractor - Extract tables and structured data from images"""

import pandas as pd
import re
import logging
from PIL import Image
from typing import List, Dict, Any

logger = logging.getLogger(__name__)


class TableExtractor:
    """Extract tables and structured data from images"""
    
    @staticmethod
    def extract_table_from_text(text: str) -> List[List[str]]:
        """
        Extract table-like structures from text (rows separated by newlines, cells by multiple spaces)
        
        Args:
            text: Extracted text from image
            
        Returns:
            List of rows, where each row is a list of cells
        """
        try:
            lines = [line.strip() for line in text.split('\n') if line.strip()]
            
            table = []
            for line in lines:
                # Split by multiple spaces or tabs
                cells = re.split(r'\s{2,}|\t', line)
                if len(cells) > 1:
                    table.append([cell.strip() for cell in cells])
            
            return table if table else []
            
        except Exception as e:
            logger.error(f"Table extraction failed: {str(e)}")
            return []
    
    @staticmethod
    def detect_table_structure(text: str) -> dict:
        """
        Detect if text contains table structure and extract it
        
        Args:
            text: Extracted text from image
            
        Returns:
            dict with table structure information
        """
        try:
            lines = text.split('\n')
            
            # Look for table indicators
            has_headers = False
            has_separators = False
            has_aligned_columns = False
            
            # Check for header-like patterns
            if lines and any(word in lines[0].lower() for word in ['total', 'cantidad', 'precio', 'descripción']):
                has_headers = True
            
            # Check for separator lines (dashes, equals)
            for line in lines:
                if re.match(r'^[\-=\s]+$', line):
                    has_separators = True
            
            # Check for aligned columns
            for line in lines:
                if re.match(r'\w+\s{2,}\w+', line):
                    has_aligned_columns = True
            
            return {
                'has_table_structure': has_headers or has_separators or has_aligned_columns,
                'has_headers': has_headers,
                'has_separators': has_separators,
                'has_aligned_columns': has_aligned_columns,
                'estimated_rows': len([l for l in lines if l.strip()]),
                'text': text
            }
            
        except Exception as e:
            logger.error(f"Table structure detection failed: {str(e)}")
            return {'has_table_structure': False, 'error': str(e)}
    
    @staticmethod
    def extract_key_value_pairs(text: str) -> Dict[str, str]:
        """
        Extract key-value pairs from invoice/receipt-like documents
        
        Args:
            text: Extracted text from image
            
        Returns:
            dict with key-value pairs
        """
        try:
            pairs = {}
            lines = [line.strip() for line in text.split('\n') if line.strip()]
            
            for line in lines:
                # Look for patterns like "Key: Value" or "Key Value"
                if ':' in line:
                    key, value = line.split(':', 1)
                    pairs[key.strip()] = value.strip()
                elif re.match(r'(\w+[\s\w]*)\s{2,}([\d\w\.\s]+)', line):
                    match = re.match(r'(\w+[\s\w]*)\s{2,}([\d\w\.\s]+)', line)
                    if match:
                        pairs[match.group(1).strip()] = match.group(2).strip()
            
            return pairs
            
        except Exception as e:
            logger.error(f"Key-value extraction failed: {str(e)}")
            return {}
    
    @staticmethod
    def extract_numbers_and_amounts(text: str) -> List[Dict[str, str]]:
        """
        Extract numbers, amounts, and currency values from text
        
        Args:
            text: Extracted text from image
            
        Returns:
            list of detected numbers and amounts
        """
        try:
            results = []
            
            # Patterns for different types of numbers
            patterns = {
                'currency': r'[\$€£¥]\s?[\d,\.]+',
                'percentage': r'[\d,\.]+\%',
                'quantity': r'(?:Cantidad|Qty|Cant|Unidades)[\s:]*(\d+[\d,\.]*)',
                'total': r'(?:Total|TOTAL|Subtotal|SUBTOTAL)[\s:]*[\$€£¥]?([\d,\.]+)',
                'date': r'\d{1,2}[/-]\d{1,2}[/-]\d{2,4}'
            }
            
            for pattern_type, pattern in patterns.items():
                matches = re.finditer(pattern, text, re.IGNORECASE)
                for match in matches:
                    results.append({
                        'type': pattern_type,
                        'value': match.group(0),
                        'position': match.start()
                    })
            
            return results
            
        except Exception as e:
            logger.error(f"Number extraction failed: {str(e)}")
            return []
    
    @staticmethod
    def to_dataframe(table: List[List[str]]) -> pd.DataFrame:
        """
        Convert extracted table to pandas DataFrame
        
        Args:
            table: List of rows
            
        Returns:
            pandas DataFrame
        """
        try:
            if not table:
                return pd.DataFrame()
            
            # Use first row as header if it looks like headers
            if len(table) > 1:
                df = pd.DataFrame(table[1:], columns=table[0])
            else:
                df = pd.DataFrame(table)
            
            return df
            
        except Exception as e:
            logger.error(f"DataFrame conversion failed: {str(e)}")
            return pd.DataFrame()
