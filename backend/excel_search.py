"""
Excel Search Service
Handles structured search within Excel files
"""
import os
import json
import logging
from openpyxl import load_workbook
from openpyxl.utils import get_column_letter

logger = logging.getLogger(__name__)


class ExcelSearchService:
    """Service for searching within Excel files"""
    
    @staticmethod
    def extract_excel_structure(file_path):
        """
        Extract structured data from Excel file
        Returns: dict with sheets and their data
        """
        try:
            if not os.path.exists(file_path):
                return None
            
            workbook = load_workbook(file_path)
            excel_data = {
                'sheets': {},
                'file_path': file_path
            }
            
            for sheet_name in workbook.sheetnames[:10]:  # Limit to first 10 sheets
                ws = workbook[sheet_name]
                sheet_data = {
                    'name': sheet_name,
                    'rows': [],
                    'row_count': ws.max_row,
                    'col_count': ws.max_column
                }
                
                # Extract data from first 1000 rows
                row_idx = 0
                for row in ws.iter_rows(values_only=True):
                    row_idx += 1
                    if row_idx > 1000:
                        break
                    
                    row_data = {
                        'row_num': row_idx,
                        'cells': []
                    }
                    
                    for col_idx, cell_value in enumerate(row, 1):
                        if cell_value is not None:
                            col_letter = get_column_letter(col_idx)
                            row_data['cells'].append({
                                'column': col_letter,
                                'col_num': col_idx,
                                'value': str(cell_value)
                            })
                    
                    if row_data['cells']:  # Only add non-empty rows
                        sheet_data['rows'].append(row_data)
                
                excel_data['sheets'][sheet_name] = sheet_data
            
            return excel_data
            
        except Exception as e:
            logger.error(f"Error extracting Excel structure: {e}")
            return None
    
    @staticmethod
    def search_in_excel(file_path, search_term, sheet_name=None):
        """
        Search for a value in Excel file
        
        Args:
            file_path: Path to Excel file
            search_term: Value to search for (number, text, cell reference like "A5")
            sheet_name: Specific sheet to search in (optional)
            
        Returns:
            List of matches with location info
        """
        try:
            if not os.path.exists(file_path):
                return []
            
            workbook = load_workbook(file_path)
            results = []
            
            # If search_term looks like a cell reference (e.g., "A5", "B10")
            if ExcelSearchService._is_cell_reference(search_term):
                col_letter, row_num = ExcelSearchService._parse_cell_reference(search_term)
                
                sheets_to_search = [sheet_name] if sheet_name else workbook.sheetnames
                
                for sheet in sheets_to_search:
                    if sheet not in workbook.sheetnames:
                        continue
                    ws = workbook[sheet]
                    cell = ws[f'{col_letter}{row_num}']
                    
                    if cell.value is not None:
                        results.append({
                            'sheet': sheet,
                            'cell': f'{col_letter}{row_num}',
                            'value': str(cell.value),
                            'type': 'cell_reference'
                        })
            else:
                # Search for value in all cells
                search_lower = str(search_term).lower()
                sheets_to_search = [sheet_name] if sheet_name else workbook.sheetnames
                
                for sheet in sheets_to_search:
                    if sheet not in workbook.sheetnames:
                        continue
                    ws = workbook[sheet]
                    
                    for row in ws.iter_rows():
                        for cell in row:
                            if cell.value is not None:
                                cell_str = str(cell.value).lower()
                                if search_lower in cell_str:
                                    results.append({
                                        'sheet': sheet,
                                        'cell': cell.coordinate,
                                        'value': str(cell.value),
                                        'row': cell.row,
                                        'column': cell.column,
                                        'type': 'value_match'
                                    })
            
            return results
        
        except Exception as e:
            logger.error(f"Error searching in Excel: {e}")
            return []
    
    @staticmethod
    def _is_cell_reference(term):
        """Check if search term is a cell reference like A5, B10, etc."""
        import re
        pattern = r'^[A-Z]{1,3}\d+$'
        return bool(re.match(pattern, str(term).upper()))
    
    @staticmethod
    def _parse_cell_reference(cell_ref):
        """Parse cell reference into column letter and row number"""
        import re
        match = re.match(r'^([A-Z]+)(\d+)$', str(cell_ref).upper())
        if match:
            return match.group(1), int(match.group(2))
        return None, None
    
    @staticmethod
    def get_row(file_path, sheet_name, row_num):
        """Get all values from a specific row"""
        try:
            if not os.path.exists(file_path):
                return None
            
            workbook = load_workbook(file_path)
            if sheet_name not in workbook.sheetnames:
                return None
            
            ws = workbook[sheet_name]
            row_data = []
            
            for col_idx, cell in enumerate(ws[row_num], 1):
                if cell.value is not None:
                    col_letter = get_column_letter(col_idx)
                    row_data.append({
                        'cell': f'{col_letter}{row_num}',
                        'value': str(cell.value)
                    })
            
            return row_data if row_data else None
        
        except Exception as e:
            logger.error(f"Error getting row: {e}")
            return None
    
    @staticmethod
    def get_column(file_path, sheet_name, col_letter):
        """Get all values from a specific column"""
        try:
            if not os.path.exists(file_path):
                return None
            
            workbook = load_workbook(file_path)
            if sheet_name not in workbook.sheetnames:
                return None
            
            ws = workbook[sheet_name]
            col_data = []
            
            for row_idx, cell in enumerate(ws[col_letter], 1):
                if cell.value is not None:
                    col_data.append({
                        'cell': f'{col_letter}{row_idx}',
                        'row': row_idx,
                        'value': str(cell.value)
                    })
            
            return col_data if col_data else None
        
        except Exception as e:
            logger.error(f"Error getting column: {e}")
            return None
