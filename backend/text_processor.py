"""
TEXT PROCESSOR - Limpieza, Chunking y Procesamiento de Texto
===========================================================

Módulo responsable de:
- Limpiar texto extraído
- Detectar información importante (tickets, etc.)
- Dividir en chunks inteligentes con solapamiento
- Preservar metadatos
"""

import re
import logging
from datetime import datetime
from typing import List, Dict, Tuple

logger = logging.getLogger(__name__)


class TextProcessor:
    """Procesa y prepara texto para embeddings"""
    
    # Patrones de detección
    TICKET_PATTERN = r'[Tt]icket\s+(\d+)|#(\d+)'
    METADATA_PATTERNS = {
        'date': r'\d{4}-\d{2}-\d{2}|\d{2}/\d{2}/\d{4}',
        'email': r'[\w\.-]+@[\w\.-]+',
        'phone': r'\+?\d{1,3}[-.\s]?\d{3}[-.\s]?\d{3}[-.\s]?\d{4}'
    }
    
    @staticmethod
    def clean_text(text: str) -> str:
        """
        Limpiar texto preservando estructura y semántica
        
        Procesos:
        - Elimina saltos de línea excesivos
        - Elimina tabulaciones
        - Elimina espacios duplicados
        - Preserva párrafos
        
        Args:
            text: Texto crudo a limpiar
            
        Returns:
            Texto limpio
        """
        if not text:
            return ""
        
        # 1. Normalizar saltos de línea (máximo 2 consecutivos)
        text = re.sub(r'\n{3,}', '\n\n', text)
        
        # 2. Eliminar tabulaciones y reemplazar con espacios
        text = text.replace('\t', ' ')
        
        # 3. Eliminar espacios múltiples pero preservar párrafos
        text = re.sub(r' {2,}', ' ', text)
        
        # 4. Limpiar espacios al inicio y final de líneas
        lines = [line.strip() for line in text.split('\n')]
        text = '\n'.join(lines)
        
        # 5. Eliminar líneas vacías excesivas
        while '\n\n\n' in text:
            text = text.replace('\n\n\n', '\n\n')
        
        return text.strip()
    
    @staticmethod
    def detect_tickets(text: str) -> List[str]:
        """
        Detectar IDs de tickets en el texto
        
        Formatos soportados:
        - Ticket 6261
        - ticket 6261
        - #6261
        
        Args:
            text: Texto donde buscar tickets
            
        Returns:
            Lista de IDs de tickets encontrados
        """
        matches = re.findall(TextProcessor.TICKET_PATTERN, text)
        tickets = []
        
        for match in matches:
            # match es una tupla (number1, number2) del regex alternativo
            ticket_id = match[0] if match[0] else match[1]
            if ticket_id:
                tickets.append(ticket_id)
        
        return list(set(tickets))  # Eliminar duplicados
    
    @staticmethod
    def extract_metadata(text: str, filename: str, file_type: str, row_num: int = None) -> Dict:
        """
        Extraer metadatos del texto
        
        Args:
            text: Texto a analizar
            filename: Nombre del archivo
            file_type: Tipo de archivo (xlsx, pdf, csv, txt)
            row_num: Número de fila (para Excel)
            
        Returns:
            Diccionario con metadatos
        """
        metadata = {
            'nombre_archivo': filename,
            'tipo_archivo': file_type,
            'fecha_ingesta': datetime.now().isoformat(),
            'tickets': TextProcessor.detect_tickets(text),
            'fila_excel': row_num
        }
        
        # Detectar emails
        emails = re.findall(TextProcessor.METADATA_PATTERNS['email'], text)
        if emails:
            metadata['emails'] = list(set(emails))
        
        # Detectar teléfonos
        phones = re.findall(TextProcessor.METADATA_PATTERNS['phone'], text)
        if phones:
            metadata['telefonos'] = list(set(phones))
        
        # Detectar fechas
        dates = re.findall(TextProcessor.METADATA_PATTERNS['date'], text)
        if dates:
            metadata['fechas'] = list(set(dates))
        
        return metadata
    
    @staticmethod
    def chunk_text(
        text: str,
        chunk_size: int = 700,
        overlap: int = 100,
        filename: str = "documento",
        file_type: str = "txt",
        row_num: int = None
    ) -> List[Dict]:
        """
        Dividir texto en chunks con solapamiento
        
        Características:
        - Tamaño: 600-800 caracteres (defecto 700)
        - Solapamiento: 100 caracteres
        - No corta palabras a la mitad
        - Preserva metadatos
        
        Args:
            text: Texto a dividir
            chunk_size: Tamaño máximo del chunk (default 700)
            overlap: Caracteres de solapamiento (default 100)
            filename: Nombre del archivo fuente
            file_type: Tipo de archivo
            row_num: Número de fila (para Excel)
            
        Returns:
            Lista de chunks con metadatos
        """
        if not text or len(text.strip()) == 0:
            return []
        
        # Limpiar primero
        text = TextProcessor.clean_text(text)
        
        chunks = []
        start = 0
        chunk_num = 0
        
        while start < len(text):
            # Calcular fin del chunk
            end = min(start + chunk_size, len(text))
            
            # Si no es el final del texto, buscar último espacio para no cortar palabras
            if end < len(text):
                # Buscar hacia atrás para encontrar un espacio
                last_space = text.rfind(' ', start, end)
                if last_space != -1:
                    end = last_space
            
            # Extraer chunk
            chunk_text = text[start:end].strip()
            
            if chunk_text:  # Solo si tiene contenido
                chunk_num += 1
                
                # Crear metadatos para este chunk
                metadata = TextProcessor.extract_metadata(
                    chunk_text,
                    filename,
                    file_type,
                    row_num
                )
                metadata['chunk_id'] = f"{filename.split('.')[0]}_chunk_{chunk_num}"
                metadata['chunk_numero'] = chunk_num
                metadata['caracteres'] = len(chunk_text)
                
                chunks.append({
                    'texto': chunk_text,
                    'metadatos': metadata,
                    'chunk_id': metadata['chunk_id']
                })
            
            # Avanzar con solapamiento
            start = end - overlap if end < len(text) else end
        
        logger.info(f"✅ Chunking: '{filename}' dividido en {len(chunks)} chunks")
        return chunks
    
    @staticmethod
    def batch_process_files(
        file_data_list: List[Tuple[str, str, str]]
    ) -> List[Dict]:
        """
        Procesar múltiples archivos en lote
        
        Args:
            file_data_list: Lista de tuplas (nombre, tipo, texto)
            
        Returns:
            Lista de chunks de todos los archivos
        """
        all_chunks = []
        
        for filename, file_type, text in file_data_list:
            chunks = TextProcessor.chunk_text(
                text,
                filename=filename,
                file_type=file_type
            )
            all_chunks.extend(chunks)
        
        logger.info(f"✅ Procesamiento en lote: {len(file_data_list)} archivos → {len(all_chunks)} chunks")
        return all_chunks
