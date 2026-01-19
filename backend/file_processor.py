import os
import mimetypes
import base64
from werkzeug.utils import secure_filename

class FileProcessor:
    """Process and extract text from different file types
    
    ✅ UPDATED: Now supports image files (JPG, PNG, JPEG) for Gemini Vision API
    """
    
    # ✅ UPDATED: Added jpg, jpeg, png to supported formats
    ALLOWED_EXTENSIONS = {'txt', 'pdf', 'doc', 'docx', 'csv', 'md', 'xls', 'xlsx', 'ppt', 'pptx', 'log', 'json', 'xml', 'html', 'htm', 'jpg', 'jpeg', 'png'}
    MAX_FILE_SIZE = 10 * 1024 * 1024  # 10MB
    UPLOAD_FOLDER = 'uploads'
    
    # ✅ NEW: Image MIME types for Gemini Vision API
    IMAGE_EXTENSIONS = {'jpg', 'jpeg', 'png'}
    IMAGE_MIME_TYPES = {
        'jpg': 'image/jpeg',
        'jpeg': 'image/jpeg',
        'png': 'image/png'
    }
    
    @staticmethod
    def get_upload_folder():
        """Create and return upload folder path"""
        if not os.path.exists(FileProcessor.UPLOAD_FOLDER):
            os.makedirs(FileProcessor.UPLOAD_FOLDER)
        return FileProcessor.UPLOAD_FOLDER
    
    @staticmethod
    def allowed_file(filename):
        """Check if file extension is allowed"""
        return '.' in filename and filename.rsplit('.', 1)[1].lower() in FileProcessor.ALLOWED_EXTENSIONS
    
    @staticmethod
    def process_file(file):
        """
        Process uploaded file and extract text
        Returns: (success: bool, content: str, title: str, error: str)
        """
        try:
            # Check file size
            file.seek(0, os.SEEK_END)
            file_size = file.tell()
            file.seek(0)
            
            if file_size > FileProcessor.MAX_FILE_SIZE:
                return False, '', '', f'File too large. Max size: {FileProcessor.MAX_FILE_SIZE / 1024 / 1024:.0f}MB'
            
            filename = secure_filename(file.filename)
            if not FileProcessor.allowed_file(filename):
                return False, '', '', f'File type not allowed. Allowed: {", ".join(FileProcessor.ALLOWED_EXTENSIONS)}'
            
            # Get file extension
            file_ext = filename.rsplit('.', 1)[1].lower()
            
            # Process based on file type
            if file_ext in ['txt', 'md', 'log', 'json', 'xml', 'html', 'htm']:
                content = FileProcessor._process_text(file)
            elif file_ext == 'csv':
                content = FileProcessor._process_csv(file)
            elif file_ext == 'pdf':
                content = FileProcessor._process_pdf(file)
            elif file_ext in ['doc', 'docx']:
                content = FileProcessor._process_docx(file)
            elif file_ext in ['xls', 'xlsx']:
                content = FileProcessor._process_excel(file)
            elif file_ext in ['ppt', 'pptx']:
                content = FileProcessor._process_pptx(file)
            else:
                return False, '', '', f'File type {file_ext} not supported'
            
            if not content or len(content.strip()) == 0:
                return False, '', '', 'File is empty or could not be read'
            
            # Create title from filename
            title = filename.rsplit('.', 1)[0]
            
            return True, content, title, None
            
        except Exception as e:
            return False, '', '', f'Error processing file: {str(e)}'
    
    @staticmethod
    def _process_text(file):
        """Extract text from text files"""
        try:
            content = file.read().decode('utf-8', errors='replace')
            return content
        except Exception as e:
            raise Exception(f'Error reading text file: {str(e)}')
    
    @staticmethod
    def _process_csv(file):
        """Extract text from CSV files"""
        try:
            import csv
            import io
            
            content = file.read().decode('utf-8', errors='replace')
            reader = csv.DictReader(io.StringIO(content))
            
            text_content = []
            for i, row in enumerate(reader):
                row_text = ' | '.join([f'{k}: {v}' for k, v in row.items()])
                text_content.append(row_text)
            
            return '\n'.join(text_content[:100])  # Limit to first 100 rows
        except Exception as e:
            raise Exception(f'Error reading CSV file: {str(e)}')
    
    @staticmethod
    def _process_pdf(file):
        """Extract text from PDF files"""
        try:
            try:
                import PyPDF2
                pdf_reader = PyPDF2.PdfReader(file)
                text = []
                for page in pdf_reader.pages[:20]:  # Limit to first 20 pages
                    text.append(page.extract_text())
                return '\n'.join(text)
            except ImportError:
                # Fallback if PyPDF2 not available
                return 'PDF support requires PyPDF2 library'
        except Exception as e:
            raise Exception(f'Error reading PDF file: {str(e)}')
    
    @staticmethod
    def _process_docx(file):
        """Extract text from DOCX files"""
        try:
            try:
                import docx
                doc = docx.Document(file)
                text = []
                for para in doc.paragraphs:
                    if para.text.strip():
                        text.append(para.text)
                return '\n'.join(text)
            except ImportError:
                # Fallback if python-docx not available
                return 'DOCX support requires python-docx library'
        except Exception as e:
            raise Exception(f'Error reading DOCX file: {str(e)}')
    
    @staticmethod
    def _process_excel(file):
        """Extract text from Excel files"""
        try:
            try:
                import openpyxl
                workbook = openpyxl.load_workbook(file)
                text = []
                for sheet in workbook.sheetnames[:5]:  # Limit to first 5 sheets
                    ws = workbook[sheet]
                    text.append(f"\n=== Sheet: {sheet} ===\n")
                    row_count = 0
                    for row in ws.iter_rows(values_only=True):  # Convert iterator to list
                        if row_count >= 100:  # Limit to first 100 rows
                            break
                        row_text = ' | '.join([str(cell) if cell is not None else '' for cell in row])
                        if row_text.strip():
                            text.append(row_text)
                        row_count += 1
                return '\n'.join(text)
            except ImportError:
                try:
                    import xlrd
                    workbook = xlrd.open_workbook(file_contents=file.read())
                    text = []
                    for sheet in workbook.sheets()[:5]:
                        text.append(f"\n=== Sheet: {sheet.name} ===\n")
                        for row in range(min(100, sheet.nrows)):
                            row_text = ' | '.join([str(sheet.cell(row, col).value) for col in range(sheet.ncols)])
                            if row_text.strip():
                                text.append(row_text)
                    return '\n'.join(text)
                except ImportError:
                    return 'Excel support requires openpyxl or xlrd library'
        except Exception as e:
            raise Exception(f'Error reading Excel file: {str(e)}')
    
    @staticmethod
    def _process_pptx(file):
        """Extract text from PowerPoint files"""
        try:
            try:
                from pptx import Presentation
                prs = Presentation(file)
                text = []
                for slide_num, slide in enumerate(prs.slides[:20]):  # Limit to first 20 slides
                    text.append(f"\n=== Slide {slide_num + 1} ===\n")
                    for shape in slide.shapes:
                        if hasattr(shape, "text"):
                            if shape.text.strip():
                                text.append(shape.text)
                return '\n'.join(text)
            except ImportError:
                return 'PowerPoint support requires python-pptx library'
        except Exception as e:
            raise Exception(f'Error reading PowerPoint file: {str(e)}')
