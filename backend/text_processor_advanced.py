"""
MÓDULO AVANZADO DE PROCESAMIENTO DE TEXTO
Limpieza inteligente, chunking con solapamiento y detección de metadatos.
"""

import re
from typing import List, Dict, Any, Tuple, Optional
from datetime import datetime
from dataclasses import dataclass, asdict


@dataclass
class TextChunk:
    """Representa un fragmento de texto con metadatos."""
    contenido: str
    chunk_id: str
    nombre_archivo: str
    tipo_archivo: str
    numero_chunk: int
    total_chunks: int
    longitud: int
    ticket_id: Optional[str] = None
    fila_excel: Optional[int] = None
    fecha_ingesta: str = ""
    fuente: str = ""  # Hoja, página, línea, etc.
    
    def to_dict(self) -> Dict[str, Any]:
        """Convierte chunk a diccionario."""
        return asdict(self)


class TextProcessor:
    """Procesador avanzado de texto."""
    
    def __init__(self, verbose: bool = True):
        """
        Inicializa el procesador de texto.
        
        Args:
            verbose: Si True, imprime información de procesamiento
        """
        self.verbose = verbose
        self.chunk_counter = 0
        
        # Patrones regex para detección de metadatos
        self.ticket_pattern = re.compile(r'(?:Ticket|TICKET|ticket)\s+(\d+)', re.IGNORECASE)
        self.email_pattern = re.compile(r'[\w.-]+@[\w.-]+\.\w+')
        self.phone_pattern = re.compile(r'(?:\+|00)\d{1,3}\s?[\d\s\-]{7,}|\d{3}[\s-]?\d{3}[\s-]?\d{4}')
        self.date_pattern = re.compile(r'\d{1,2}[/-]\d{1,2}[/-]\d{2,4}')
    
    def clean_text(self, text: str) -> str:
        """
        Limpia texto de acuerdo a especificaciones.
        
        Implementa:
        - Eliminación de saltos de línea excesivos
        - Eliminación de tabulaciones
        - Eliminación de espacios duplicados
        - Preservación de información semántica
        
        Args:
            text: Texto a limpiar
            
        Returns:
            Texto limpio
        """
        self._print(f"[LIMPIEZA DE TEXTO]")
        self._print(f"  Texto original: {len(text)} caracteres")
        
        # 1. Normalizar saltos de línea
        # Mantener saltos de línea significativos pero eliminar múltiples
        text = re.sub(r'\n\s*\n+', '\n\n', text)  # Múltiples saltos -> doble salto
        
        # 2. Eliminar tabulaciones -> espacios
        text = text.replace('\t', ' ')
        
        # 3. Eliminar espacios duplicados pero mantener saltos de línea
        text = re.sub(r'[ ]+', ' ', text)
        
        # 4. Eliminar espacios al inicio/fin de líneas
        lines = text.split('\n')
        lines = [line.strip() for line in lines]
        text = '\n'.join(lines)
        
        # 5. Eliminar líneas vacías excesivas (máximo 2 saltos)
        text = re.sub(r'\n\n+', '\n\n', text)
        
        # 6. Limpiar caracteres de control pero mantener estructura
        text = ''.join(char for char in text if ord(char) >= 32 or char in '\n\r\t')
        
        self._print(f"  Texto limpio: {len(text)} caracteres")
        self._print(f"  Reducción: {100 - (len(text)/len(text) if text else 0)*100:.1f}%")
        
        return text.strip()
    
    def intelligent_chunking(
        self,
        text: str,
        min_chunk_size: int = 600,
        max_chunk_size: int = 800,
        overlap: int = 100,
        metadata: Optional[Dict[str, Any]] = None
    ) -> List[TextChunk]:
        """
        Divide texto en fragmentos inteligentes con solapamiento.
        
        Especificaciones:
        - Tamaño: 600-800 caracteres
        - Solapamiento: 100 caracteres
        - Nunca corta palabras a la mitad
        - Mantiene coherencia semántica
        
        Args:
            text: Texto a dividir
            min_chunk_size: Tamaño mínimo de chunk
            max_chunk_size: Tamaño máximo de chunk
            overlap: Caracteres de solapamiento
            metadata: Metadatos adicionales (nombre_archivo, tipo_archivo, etc.)
            
        Returns:
            Lista de TextChunk
        """
        if metadata is None:
            metadata = {}
        
        self._print(f"\n[CHUNKING INTELIGENTE]")
        self._print(f"  Tamaño chunk: {min_chunk_size}-{max_chunk_size} caracteres")
        self._print(f"  Solapamiento: {overlap} caracteres")
        
        chunks = []
        text = self.clean_text(text)
        
        if len(text) < min_chunk_size:
            # Texto muy corto: crear un único chunk
            chunk = TextChunk(
                contenido=text,
                chunk_id=f"{metadata.get('nombre_archivo', 'doc')}_chunk_0",
                nombre_archivo=metadata.get('nombre_archivo', 'sin_nombre'),
                tipo_archivo=metadata.get('tipo_archivo', 'desconocido'),
                numero_chunk=0,
                total_chunks=1,
                longitud=len(text),
                ticket_id=metadata.get('ticket_id'),
                fila_excel=metadata.get('fila_excel'),
                fecha_ingesta=metadata.get('fecha_ingesta', datetime.now().isoformat()),
                fuente=metadata.get('fuente', '')
            )
            chunks.append(chunk)
            self._print(f"  Texto corto: 1 chunk creado ({len(text)} caracteres)")
            return chunks
        
        # Dividir en chunks
        pos = 0
        chunk_num = 0
        
        while pos < len(text):
            # Determinar final del chunk
            chunk_end = min(pos + max_chunk_size, len(text))
            
            # Si no estamos al final y superamos max_chunk_size,
            # retroceder hasta encontrar un espacio
            if chunk_end < len(text):
                # Buscar último espacio antes de max_chunk_size
                last_space = text.rfind(' ', pos + min_chunk_size, chunk_end)
                if last_space > pos + min_chunk_size:
                    chunk_end = last_space + 1
                else:
                    # Buscar último salto de línea
                    last_newline = text.rfind('\n', pos + min_chunk_size, chunk_end)
                    if last_newline > pos + min_chunk_size:
                        chunk_end = last_newline + 1
            
            # Extraer chunk
            chunk_text = text[pos:chunk_end].strip()
            
            if chunk_text:  # No crear chunks vacíos
                # Detectar metadatos especiales
                ticket_id = self._extract_ticket_id(chunk_text)
                
                chunk = TextChunk(
                    contenido=chunk_text,
                    chunk_id=f"{metadata.get('nombre_archivo', 'doc').replace('.', '_')}_chunk_{chunk_num}",
                    nombre_archivo=metadata.get('nombre_archivo', 'sin_nombre'),
                    tipo_archivo=metadata.get('tipo_archivo', 'desconocido'),
                    numero_chunk=chunk_num,
                    total_chunks=-1,  # Se actualiza al final
                    longitud=len(chunk_text),
                    ticket_id=ticket_id or metadata.get('ticket_id'),
                    fila_excel=metadata.get('fila_excel'),
                    fecha_ingesta=metadata.get('fecha_ingesta', datetime.now().isoformat()),
                    fuente=metadata.get('fuente', '')
                )
                chunks.append(chunk)
                chunk_num += 1
            
            # Avanzar posición con solapamiento
            pos = chunk_end - overlap
            if pos <= 0:
                break
        
        # Actualizar total_chunks en todos los chunks
        for chunk in chunks:
            chunk.total_chunks = len(chunks)
        
        self._print(f"  Chunks creados: {len(chunks)}")
        self._print(f"  Tamaño promedio: {sum(c.longitud for c in chunks) / len(chunks) if chunks else 0:.0f} caracteres")
        
        return chunks
    
    def _extract_ticket_id(self, text: str) -> Optional[str]:
        """
        Detecta ticket_id en el texto.
        
        Busca patrones como:
        - "Ticket 6261"
        - "TICKET 6261"
        - "ticket 6261"
        """
        match = self.ticket_pattern.search(text)
        if match:
            return match.group(1)
        return None
    
    def extract_metadata(self, text: str) -> Dict[str, Any]:
        """
        Extrae metadatos del texto.
        
        Detecta:
        - Tickets
        - Emails
        - Teléfonos
        - Fechas
        """
        metadata = {
            'tickets': self.ticket_pattern.findall(text),
            'emails': self.email_pattern.findall(text),
            'telefonos': self.phone_pattern.findall(text),
            'fechas': self.date_pattern.findall(text)
        }
        return {k: v for k, v in metadata.items() if v}
    
    def process_document(
        self,
        text: str,
        nombre_archivo: str,
        tipo_archivo: str,
        **kwargs
    ) -> List[TextChunk]:
        """
        Pipeline completo: limpieza + chunking + metadatos.
        
        Args:
            text: Contenido del documento
            nombre_archivo: Nombre del archivo
            tipo_archivo: Tipo de archivo (excel, pdf, txt, csv)
            **kwargs: Metadatos adicionales
            
        Returns:
            Lista de chunks procesados
        """
        self._print(f"\n{'='*80}")
        self._print(f"PROCESAMIENTO: {nombre_archivo}")
        self._print(f"{'='*80}")
        
        # Limpiar
        clean_text = self.clean_text(text)
        
        # Extraer metadatos globales
        global_metadata = self.extract_metadata(clean_text)
        self._print(f"  Metadatos detectados: {global_metadata}")
        
        # Crear metadata base
        base_metadata = {
            'nombre_archivo': nombre_archivo,
            'tipo_archivo': tipo_archivo,
            'fecha_ingesta': kwargs.get('fecha_ingesta', datetime.now().isoformat()),
            **kwargs
        }
        
        # Chunking
        chunks = self.intelligent_chunking(clean_text, metadata=base_metadata)
        
        self._print(f"\n✓ Documento procesado: {len(chunks)} chunks generados")
        
        return chunks
    
    def _print(self, message: str) -> None:
        """Imprime mensaje si verbose está activado."""
        if self.verbose:
            print(message)


def main():
    """Función principal para pruebas."""
    processor = TextProcessor(verbose=True)
    
    # Texto de prueba
    test_text = """
    Lorem ipsum dolor sit amet, consectetur adipiscing elit.
    
    Ticket 6261: Este es un ticket importante sobre mantenimiento.
    
    El sistema debe procesar información correctamente.
    Contacto: support@example.com
    Teléfono: +34 91 555 1234
    Fecha: 15/01/2026
    
    Información adicional con múltiples    espacios    duplicados.
    
    Varios saltos
    
    
    de línea.
    
    Fin del documento.
    """
    
    # Procesar
    chunks = processor.process_document(
        text=test_text,
        nombre_archivo="documento_prueba.txt",
        tipo_archivo="txt"
    )
    
    print("\n" + "="*80)
    print("CHUNKS GENERADOS:")
    print("="*80)
    
    for chunk in chunks:
        print(f"\nChunk {chunk.numero_chunk + 1}/{chunk.total_chunks}")
        print(f"ID: {chunk.chunk_id}")
        print(f"Longitud: {chunk.longitud}")
        print(f"Ticket: {chunk.ticket_id or 'N/A'}")
        print(f"Contenido preview: {chunk.contenido[:100]}...")


if __name__ == "__main__":
    main()
