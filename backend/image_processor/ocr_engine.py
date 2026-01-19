"""OCR Engine - Text and structure extraction from images"""

import pytesseract
from PIL import Image
import logging
from pathlib import Path

logger = logging.getLogger(__name__)


class OCREngine:
    """Extract text and metadata from images using Tesseract OCR"""
    
    @staticmethod
    def extract_text(image_path: str) -> dict:
        """
        Extract text from image using OCR
        
        Args:
            image_path: Path to image file
            
        Returns:
            dict with extracted text and metadata
        """
        try:
            image = Image.open(image_path)
            
            # Extract text
            text = pytesseract.image_to_string(image)
            
            # Get image dimensions
            width, height = image.size
            
            # Extract data with confidence
            data = pytesseract.image_to_data(image, output_type=pytesseract.Output.DICT)
            
            # Calculate confidence
            confidences = [int(c) for c in data['conf'] if int(c) > 0]
            avg_confidence = sum(confidences) / len(confidences) if confidences else 0
            
            return {
                'status': 'success',
                'text': text.strip(),
                'confidence': round(avg_confidence, 2),
                'image_size': {'width': width, 'height': height},
                'words_count': len(text.split()),
                'language': 'es'  # Asume español por defecto
            }
            
        except Exception as e:
            logger.error(f"OCR extraction failed: {str(e)}")
            return {
                'status': 'error',
                'error': str(e),
                'text': None
            }
    
    @staticmethod
    def extract_lines(image_path: str) -> dict:
        """
        Extract lines and text boxes from image
        
        Args:
            image_path: Path to image file
            
        Returns:
            dict with text boxes and coordinates
        """
        try:
            image = Image.open(image_path)
            data = pytesseract.image_to_data(image, output_type=pytesseract.Output.DICT)
            
            text_boxes = []
            for i in range(len(data['text'])):
                if int(data['conf'][i]) > 30:  # Only high confidence
                    text_boxes.append({
                        'text': data['text'][i],
                        'confidence': int(data['conf'][i]),
                        'bbox': {
                            'x': int(data['left'][i]),
                            'y': int(data['top'][i]),
                            'width': int(data['width'][i]),
                            'height': int(data['height'][i])
                        }
                    })
            
            return {
                'status': 'success',
                'text_boxes': text_boxes,
                'total_boxes': len(text_boxes)
            }
            
        except Exception as e:
            logger.error(f"Line extraction failed: {str(e)}")
            return {
                'status': 'error',
                'error': str(e)
            }
    
    @staticmethod
    def extract_structured_text(image_path: str) -> dict:
        """
        Extract text organized by lines and paragraphs
        
        Args:
            image_path: Path to image file
            
        Returns:
            dict with structured text
        """
        try:
            image = Image.open(image_path)
            text = pytesseract.image_to_string(image)
            
            # Organize by lines
            lines = [line.strip() for line in text.split('\n') if line.strip()]
            
            # Organize by paragraphs (separated by blank lines)
            paragraphs = []
            current_paragraph = []
            
            for line in lines:
                if line:
                    current_paragraph.append(line)
                else:
                    if current_paragraph:
                        paragraphs.append('\n'.join(current_paragraph))
                        current_paragraph = []
            
            if current_paragraph:
                paragraphs.append('\n'.join(current_paragraph))
            
            return {
                'status': 'success',
                'text': text.strip(),
                'lines': lines,
                'paragraphs': paragraphs,
                'total_lines': len(lines),
                'total_paragraphs': len(paragraphs)
            }
            
        except Exception as e:
            logger.error(f"Structured text extraction failed: {str(e)}")
            return {
                'status': 'error',
                'error': str(e)
            }
