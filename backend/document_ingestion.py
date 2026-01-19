"""
MÓDULO DE INGESTA DE DOCUMENTOS
Sistema completo para lectura de múltiples formatos de archivo.
Soporta: Excel, PDF, CSV, TXT
"""

import os
import re
from datetime import datetime
from pathlib import Path
from typing import List, Dict, Any, Optional, Tuple
import pandas as pd
import pdfplumber
from io import StringIO


class DocumentIngestionEngine:
    """Motor principal de ingesta de documentos."""
    
    def __init__(self, verbose: bool = True):
        """
        Inicializa el motor de ingesta.
        
        Args:
            verbose: Si True, imprime información de procesamiento
        """
        self.verbose = verbose
        self.supported_formats = {'.xlsx', '.xls', '.pdf', '.csv', '.txt'}
        self.extraction_results = []
        
    def ingest_file(self, file_path: str) -> Dict[str, Any]:
        """
        Ingesta un archivo y extrae su contenido.
        
        Args:
            file_path: Ruta completa al archivo
            
        Returns:
            Diccionario con contenido, metadatos y estadísticas
        """
        path = Path(file_path)
        
        if not path.exists():
            raise FileNotFoundError(f"Archivo no encontrado: {file_path}")
        
        if path.suffix.lower() not in self.supported_formats:
            raise ValueError(f"Formato no soportado: {path.suffix}")
        
        self._print(f"\n{'='*80}")
        self._print(f"INICIANDO INGESTA: {path.name}")
        self._print(f"{'='*80}")
        
        # Enrutar según tipo de archivo
        if path.suffix.lower() in {'.xlsx', '.xls'}:
            result = self._ingest_excel(file_path)
        elif path.suffix.lower() == '.pdf':
            result = self._ingest_pdf(file_path)
        elif path.suffix.lower() == '.csv':
            result = self._ingest_csv(file_path)
        elif path.suffix.lower() == '.txt':
            result = self._ingest_txt(file_path)
        
        result['fecha_ingesta'] = datetime.now().isoformat()
        self.extraction_results.append(result)
        
        return result
    
    def _ingest_excel(self, file_path: str) -> Dict[str, Any]:
        """Ingesta archivos Excel (.xlsx, .xls)."""
        path = Path(file_path)
        self._print(f"Tipo: EXCEL | Codificación: UTF-8")
        
        try:
            excel_file = pd.ExcelFile(file_path)
            sheets_data = []
            total_content = ""
            total_rows = 0
            total_cells = 0
            
            self._print(f"Hojas detectadas: {excel_file.sheet_names}")
            
            for sheet_name in excel_file.sheet_names:
                df = pd.read_excel(file_path, sheet_name=sheet_name)
                
                # Convertir DataFrame a texto estructurado
                sheet_content = self._dataframe_to_text(df, sheet_name)
                sheets_data.append({
                    'nombre_hoja': sheet_name,
                    'filas': len(df),
                    'columnas': len(df.columns),
                    'contenido': sheet_content
                })
                
                total_content += f"\n--- HOJA: {sheet_name} ---\n{sheet_content}\n"
                total_rows += len(df)
                total_cells += len(df) * len(df.columns)
            
            # Mostrar primeros 3000 caracteres
            preview = total_content[:3000]
            self._print(f"\n[CONTENIDO EXTRAÍDO - PRIMEROS 3000 CARACTERES]")
            self._print(preview)
            self._print(f"\n[...RESTO OMITIDO...]")
            
            result = {
                'nombre_archivo': path.name,
                'tipo_archivo': 'excel',
                'hojas': sheets_data,
                'contenido_completo': total_content,
                'estadisticas': {
                    'num_hojas': len(excel_file.sheet_names),
                    'total_filas': total_rows,
                    'total_celdas': total_cells,
                    'longitud_texto': len(total_content)
                }
            }
            
            self._print(f"\n✓ EXCEL procesado exitosamente")
            self._print(f"  Hojas: {len(excel_file.sheet_names)} | Filas: {total_rows} | Celdas: {total_cells}")
            
            return result
            
        except Exception as e:
            self._print(f"✗ Error ingesta Excel: {str(e)}")
            raise
    
    def _dataframe_to_text(self, df: pd.DataFrame, sheet_name: str) -> str:
        """Convierte DataFrame a texto estruturado."""
        lines = []
        lines.append(f"HOJA: {sheet_name}")
        lines.append(f"Estructura: {len(df)} filas x {len(df.columns)} columnas")
        lines.append("-" * 80)
        
        # Encabezados
        headers = [str(col) for col in df.columns]
        lines.append("ENCABEZADOS: " + " | ".join(headers))
        lines.append("-" * 80)
        
        # Contenido por fila
        for idx, row in df.iterrows():
            row_num = idx + 1  # 1-indexed
            row_text = f"[FILA {row_num}]: "
            row_items = []
            
            for col, value in row.items():
                if pd.notna(value):
                    row_items.append(f"{col}={value}")
            
            row_text += " | ".join(row_items)
            lines.append(row_text)
        
        return "\n".join(lines)
    
    def _ingest_pdf(self, file_path: str) -> Dict[str, Any]:
        """Ingesta archivos PDF extrayendo texto."""
        path = Path(file_path)
        self._print(f"Tipo: PDF | Extracción: Texto real")
        
        try:
            total_content = ""
            pages_info = []
            has_text = False
            
            with pdfplumber.open(file_path) as pdf:
                self._print(f"Total de páginas: {len(pdf.pages)}")
                
                for page_num, page in enumerate(pdf.pages, 1):
                    try:
                        text = page.extract_text()
                        
                        if text and text.strip():
                            has_text = True
                            pages_info.append({
                                'numero_pagina': page_num,
                                'longitud_texto': len(text),
                                'contiene_texto': True
                            })
                            total_content += f"\n--- PÁGINA {page_num} ---\n{text}\n"
                        else:
                            pages_info.append({
                                'numero_pagina': page_num,
                                'longitud_texto': 0,
                                'contiene_texto': False
                            })
                            total_content += f"\n--- PÁGINA {page_num} ---\n[SIN TEXTO EXTRAÍBLE]\n"
                    
                    except Exception as e:
                        self._print(f"  Advertencia en página {page_num}: {str(e)}")
                        pages_info.append({
                            'numero_pagina': page_num,
                            'error': str(e)
                        })
            
            if not has_text:
                self._print("⚠ ADVERTENCIA: El PDF no contiene texto extraíble (posibles imágenes escaneadas)")
            
            # Mostrar primeros 3000 caracteres
            preview = total_content[:3000]
            self._print(f"\n[CONTENIDO EXTRAÍDO - PRIMEROS 3000 CARACTERES]")
            self._print(preview)
            self._print(f"\n[...RESTO OMITIDO...]")
            
            result = {
                'nombre_archivo': path.name,
                'tipo_archivo': 'pdf',
                'contenido_completo': total_content,
                'paginas': pages_info,
                'estadisticas': {
                    'total_paginas': len(pdf.pages),
                    'paginas_con_texto': sum(1 for p in pages_info if p.get('contiene_texto', False)),
                    'longitud_texto': len(total_content),
                    'tiene_texto_extraible': has_text
                }
            }
            
            self._print(f"\n✓ PDF procesado exitosamente")
            self._print(f"  Páginas: {len(pdf.pages)} | Con texto: {result['estadisticas']['paginas_con_texto']}")
            
            return result
            
        except Exception as e:
            self._print(f"✗ Error ingesta PDF: {str(e)}")
            raise
    
    def _ingest_csv(self, file_path: str) -> Dict[str, Any]:
        """Ingesta archivos CSV."""
        path = Path(file_path)
        self._print(f"Tipo: CSV | Codificación: UTF-8")
        
        try:
            df = pd.read_csv(file_path, encoding='utf-8')
            
            # Convertir a texto
            content = self._dataframe_to_text(df, "CSV")
            
            # Mostrar primeros 3000 caracteres
            preview = content[:3000]
            self._print(f"\n[CONTENIDO EXTRAÍDO - PRIMEROS 3000 CARACTERES]")
            self._print(preview)
            self._print(f"\n[...RESTO OMITIDO...]")
            
            result = {
                'nombre_archivo': path.name,
                'tipo_archivo': 'csv',
                'contenido_completo': content,
                'estadisticas': {
                    'num_filas': len(df),
                    'num_columnas': len(df.columns),
                    'columnas': list(df.columns),
                    'longitud_texto': len(content)
                }
            }
            
            self._print(f"\n✓ CSV procesado exitosamente")
            self._print(f"  Filas: {len(df)} | Columnas: {len(df.columns)}")
            
            return result
            
        except Exception as e:
            self._print(f"✗ Error ingesta CSV: {str(e)}")
            raise
    
    def _ingest_txt(self, file_path: str) -> Dict[str, Any]:
        """Ingesta archivos TXT."""
        path = Path(file_path)
        self._print(f"Tipo: TXT | Codificación: UTF-8")
        
        try:
            with open(file_path, 'r', encoding='utf-8') as f:
                content = f.read()
            
            # Mostrar primeros 3000 caracteres
            preview = content[:3000]
            self._print(f"\n[CONTENIDO EXTRAÍDO - PRIMEROS 3000 CARACTERES]")
            self._print(preview)
            self._print(f"\n[...RESTO OMITIDO...]")
            
            result = {
                'nombre_archivo': path.name,
                'tipo_archivo': 'txt',
                'contenido_completo': content,
                'estadisticas': {
                    'longitud_texto': len(content),
                    'num_lineas': len(content.split('\n'))
                }
            }
            
            self._print(f"\n✓ TXT procesado exitosamente")
            self._print(f"  Caracteres: {len(content)} | Líneas: {result['estadisticas']['num_lineas']}")
            
            return result
            
        except Exception as e:
            self._print(f"✗ Error ingesta TXT: {str(e)}")
            raise
    
    def ingest_directory(self, directory_path: str) -> List[Dict[str, Any]]:
        """
        Ingesta todos los documentos de un directorio.
        
        Args:
            directory_path: Ruta del directorio
            
        Returns:
            Lista de resultados de ingesta
        """
        path = Path(directory_path)
        if not path.is_dir():
            raise NotADirectoryError(f"No es un directorio: {directory_path}")
        
        results = []
        for file_path in path.glob('*'):
            if file_path.suffix.lower() in self.supported_formats:
                try:
                    result = self.ingest_file(str(file_path))
                    results.append(result)
                except Exception as e:
                    self._print(f"✗ Error procesando {file_path.name}: {str(e)}")
        
        return results
    
    def _print(self, message: str) -> None:
        """Imprime mensaje si verbose está activado."""
        if self.verbose:
            print(message)
    
    def get_results_summary(self) -> Dict[str, Any]:
        """Retorna resumen de todas las ingestas realizadas."""
        return {
            'total_archivos': len(self.extraction_results),
            'archivos': [
                {
                    'nombre': r['nombre_archivo'],
                    'tipo': r['tipo_archivo'],
                    'tamaño_caracteres': r['estadisticas'].get('longitud_texto', 0)
                }
                for r in self.extraction_results
            ],
            'timestamp': datetime.now().isoformat()
        }


def main():
    """Función principal para pruebas."""
    engine = DocumentIngestionEngine(verbose=True)
    
    # Ejemplo: Ingestar un archivo de la carpeta uploads
    uploads_dir = Path("./uploads")
    
    if not uploads_dir.exists():
        print(f"Directorio {uploads_dir} no encontrado")
        return
    
    # Buscar el primer archivo
    sample_file = None
    for ext in ['.xlsx', '.pdf', '.txt', '.csv']:
        files = list(uploads_dir.glob(f'*{ext}'))
        if files:
            sample_file = str(files[0])
            break
    
    if sample_file:
        result = engine.ingest_file(sample_file)
        print("\n" + "="*80)
        print("RESULTADO DE LA INGESTA:")
        print("="*80)
        print(f"Archivo: {result['nombre_archivo']}")
        print(f"Tipo: {result['tipo_archivo']}")
        print(f"Estadísticas: {result['estadisticas']}")
    else:
        print("No hay archivos soportados en la carpeta uploads")


if __name__ == "__main__":
    main()
