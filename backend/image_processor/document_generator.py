"""Document Generator - Create Excel, Word, and PDF from extracted data"""

import pandas as pd
from openpyxl import Workbook
from openpyxl.styles import Font, PatternFill, Alignment, Border, Side
from docx import Document
from docx.shared import Inches, Pt, RGBColor
from reportlab.lib.pagesizes import letter
from reportlab.lib.styles import getSampleStyleSheet, ParagraphStyle
from reportlab.lib.units import inch
from reportlab.platypus import SimpleDocTemplate, Paragraph, Spacer, Table, TableStyle, PageBreak
from reportlab.lib import colors
import logging
from pathlib import Path
from datetime import datetime

logger = logging.getLogger(__name__)


class DocumentGenerator:
    """Generate Excel, Word, and PDF documents from extracted data"""
    
    @staticmethod
    def create_excel(data: dict, output_path: str, title: str = "Documento") -> bool:
        """
        Create Excel file from extracted data
        
        Args:
            data: Dictionary with extracted data (can include tables, text, etc.)
            output_path: Path where to save the Excel file
            title: Document title
            
        Returns:
            True if successful, False otherwise
        """
        try:
            wb = Workbook()
            ws = wb.active
            ws.title = "Datos"
            
            # Add title
            ws['A1'] = title
            ws['A1'].font = Font(size=14, bold=True, color="FFFFFF")
            ws['A1'].fill = PatternFill(start_color="1F4E78", end_color="1F4E78", fill_type="solid")
            ws.merge_cells('A1:D1')
            
            # Add metadata
            row = 3
            ws[f'A{row}'] = "Fecha de generación:"
            ws[f'B{row}'] = datetime.now().strftime("%d/%m/%Y %H:%M:%S")
            
            # Add tables if provided
            if 'tables' in data and data['tables']:
                row = 5
                for idx, table in enumerate(data['tables']):
                    ws[f'A{row}'] = f"Tabla {idx + 1}"
                    ws[f'A{row}'].font = Font(bold=True, size=12)
                    row += 1
                    
                    # Convert to DataFrame if needed
                    if isinstance(table, list):
                        df = pd.DataFrame(table[1:], columns=table[0] if table else [])
                    else:
                        df = table
                    
                    # Write DataFrame to Excel
                    for r_idx, r in enumerate(df.values, start=row):
                        for c_idx, val in enumerate(r, start=1):
                            ws.cell(row=r_idx, column=c_idx, value=val)
                    
                    row = row + len(df) + 2
            
            # Add text content
            if 'text' in data and data['text']:
                row = max(row, 5) if 'tables' not in data else row
                ws[f'A{row}'] = "Contenido Extraído"
                ws[f'A{row}'].font = Font(bold=True, size=12)
                row += 1
                
                # Wrap text
                for line in data['text'].split('\n')[:20]:  # Limit to 20 lines
                    ws[f'A{row}'] = line
                    ws[f'A{row}'].alignment = Alignment(wrap_text=True)
                    row += 1
            
            # Auto-adjust column widths
            for column in ws.columns:
                max_length = 0
                column_letter = column[0].column_letter
                for cell in column:
                    try:
                        if cell.value:
                            max_length = max(max_length, len(str(cell.value)))
                    except:
                        pass
                ws.column_dimensions[column_letter].width = min(max_length + 2, 50)
            
            wb.save(output_path)
            logger.info(f"Excel file created: {output_path}")
            return True
            
        except Exception as e:
            logger.error(f"Excel generation failed: {str(e)}")
            return False
    
    @staticmethod
    def create_word(data: dict, output_path: str, title: str = "Documento") -> bool:
        """
        Create Word document from extracted data
        
        Args:
            data: Dictionary with extracted data
            output_path: Path where to save the Word file
            title: Document title
            
        Returns:
            True if successful, False otherwise
        """
        try:
            doc = Document()
            
            # Add title
            title_para = doc.add_heading(title, level=1)
            title_para.alignment = 1  # Center alignment
            
            # Add metadata
            meta_para = doc.add_paragraph()
            meta_para.add_run(f"Generado: {datetime.now().strftime('%d/%m/%Y %H:%M:%S')}").italic = True
            
            doc.add_paragraph()  # Separator
            
            # Add extracted text
            if 'text' in data and data['text']:
                doc.add_heading('Contenido Extraído', level=2)
                for line in data['text'].split('\n'):
                    if line.strip():
                        doc.add_paragraph(line)
            
            # Add tables
            if 'tables' in data and data['tables']:
                doc.add_paragraph()  # Separator
                doc.add_heading('Tablas Detectadas', level=2)
                
                for idx, table_data in enumerate(data['tables']):
                    doc.add_paragraph(f"Tabla {idx + 1}:", style='Heading 3')
                    
                    if isinstance(table_data, list) and table_data:
                        # Create Word table
                        table = doc.add_table(rows=1, cols=len(table_data[0]))
                        table.style = 'Light Grid Accent 1'
                        
                        # Add header
                        header_cells = table.rows[0].cells
                        for cell_idx, header in enumerate(table_data[0]):
                            header_cells[cell_idx].text = str(header)
                        
                        # Add data rows
                        for row_data in table_data[1:]:
                            row_cells = table.add_row().cells
                            for cell_idx, cell_value in enumerate(row_data):
                                if cell_idx < len(row_cells):
                                    row_cells[cell_idx].text = str(cell_value)
                    
                    doc.add_paragraph()  # Separator
            
            doc.save(output_path)
            logger.info(f"Word document created: {output_path}")
            return True
            
        except Exception as e:
            logger.error(f"Word generation failed: {str(e)}")
            return False
    
    @staticmethod
    def create_pdf(data: dict, output_path: str, title: str = "Documento") -> bool:
        """
        Create PDF from extracted data
        
        Args:
            data: Dictionary with extracted data
            output_path: Path where to save the PDF file
            title: Document title
            
        Returns:
            True if successful, False otherwise
        """
        try:
            doc = SimpleDocTemplate(output_path, pagesize=letter)
            elements = []
            
            # Styles
            styles = getSampleStyleSheet()
            title_style = ParagraphStyle(
                'CustomTitle',
                parent=styles['Heading1'],
                fontSize=24,
                textColor=colors.HexColor('#1F4E78'),
                spaceAfter=30,
                alignment=1  # Center
            )
            
            # Add title
            elements.append(Paragraph(title, title_style))
            
            # Add metadata
            meta_text = f"<i>Generado: {datetime.now().strftime('%d/%m/%Y %H:%M:%S')}</i>"
            elements.append(Paragraph(meta_text, styles['Normal']))
            elements.append(Spacer(1, 0.3 * inch))
            
            # Add text content
            if 'text' in data and data['text']:
                elements.append(Paragraph("Contenido Extraído", styles['Heading2']))
                text_content = data['text'][:2000]  # Limit to 2000 chars
                for line in text_content.split('\n'):
                    if line.strip():
                        elements.append(Paragraph(line, styles['Normal']))
                elements.append(Spacer(1, 0.2 * inch))
            
            # Add tables
            if 'tables' in data and data['tables']:
                elements.append(Paragraph("Tablas Detectadas", styles['Heading2']))
                
                for idx, table_data in enumerate(data['tables']):
                    elements.append(Paragraph(f"Tabla {idx + 1}", styles['Heading3']))
                    
                    if isinstance(table_data, list) and table_data:
                        # Limit table size for PDF
                        limited_table = table_data[:11]  # Header + 10 rows
                        
                        table = Table(limited_table)
                        table.setStyle(TableStyle([
                            ('BACKGROUND', (0, 0), (-1, 0), colors.HexColor('#1F4E78')),
                            ('TEXTCOLOR', (0, 0), (-1, 0), colors.whitesmoke),
                            ('ALIGN', (0, 0), (-1, -1), 'CENTER'),
                            ('FONTNAME', (0, 0), (-1, 0), 'Helvetica-Bold'),
                            ('FONTSIZE', (0, 0), (-1, 0), 10),
                            ('BOTTOMPADDING', (0, 0), (-1, 0), 12),
                            ('BACKGROUND', (0, 1), (-1, -1), colors.beige),
                            ('GRID', (0, 0), (-1, -1), 1, colors.black)
                        ]))
                        
                        elements.append(table)
                    
                    elements.append(Spacer(1, 0.2 * inch))
            
            doc.build(elements)
            logger.info(f"PDF created: {output_path}")
            return True
            
        except Exception as e:
            logger.error(f"PDF generation failed: {str(e)}")
            return False
    
    @staticmethod
    def get_supported_formats() -> list:
        """Return list of supported output formats"""
        return ['excel', 'word', 'pdf']
