"""
SISTEMA RAG COMPLETO
Motor principal que integra: ingesta, procesamiento, indexación y recuperación.
"""

import json
from pathlib import Path
from typing import List, Dict, Any, Optional
from datetime import datetime

from document_ingestion import DocumentIngestionEngine
from text_processor_advanced import TextProcessor
from vector_index import VectorIndexEngine
from rag_retrieval import RAGRetriever


class RAGEngine:
    """Motor RAG integrado completo para producción."""
    
    def __init__(
        self,
        name: str = "default_rag",
        model_name: str = "all-MiniLM-L6-v2",
        index_dir: str = "./vector_indices",
        verbose: bool = True
    ):
        """
        Inicializa el motor RAG completo.
        
        Args:
            name: Nombre del motor RAG
            model_name: Modelo de embeddings
            index_dir: Directorio de índices
            verbose: Si True, imprime información
        """
        self.name = name
        self.verbose = verbose
        
        self._print(f"\n{'='*80}")
        self._print(f"INICIALIZANDO SISTEMA RAG: {name}")
        self._print(f"{'='*80}")
        
        # Componentes
        self.ingestion_engine = DocumentIngestionEngine(verbose=verbose)
        self.text_processor = TextProcessor(verbose=verbose)
        self.vector_engine = VectorIndexEngine(
            model_name=model_name,
            index_dir=index_dir,
            verbose=verbose
        )
        self.retriever = RAGRetriever(
            vector_engine=self.vector_engine,
            model_name=model_name,
            verbose=verbose
        )
        
        # Estado
        self.ingested_documents = []
        self.processed_chunks = []
        self.indexed_count = 0
        self.index_loaded = False
        
        self._print(f"✓ Motor RAG inicializado correctamente")
    
    def ingest_and_index_file(self, file_path: str) -> Dict[str, Any]:
        """
        Pipeline completo: ingesta + procesamiento + indexación.
        
        Args:
            file_path: Ruta al archivo
            
        Returns:
            Resumen de procesamiento
        """
        self._print(f"\n{'='*80}")
        self._print(f"PIPELINE COMPLETO: {Path(file_path).name}")
        self._print(f"{'='*80}")
        
        # 1. INGESTA
        self._print(f"\n[FASE 1: INGESTA]")
        ingested = self.ingestion_engine.ingest_file(file_path)
        self.ingested_documents.append(ingested)
        
        # 2. PROCESAMIENTO (limpieza + chunking)
        self._print(f"\n[FASE 2: PROCESAMIENTO]")
        
        # Para Excel, procesar cada hoja
        if ingested['tipo_archivo'] == 'excel':
            chunks = []
            for hoja_info in ingested['hojas']:
                sheet_chunks = self.text_processor.process_document(
                    text=hoja_info['contenido'],
                    nombre_archivo=ingested['nombre_archivo'],
                    tipo_archivo='excel',
                    fuente=f"Hoja: {hoja_info['nombre_hoja']}",
                    fecha_ingesta=ingested['fecha_ingesta']
                )
                chunks.extend(sheet_chunks)
        else:
            # Para otros formatos
            chunks = self.text_processor.process_document(
                text=ingested['contenido_completo'],
                nombre_archivo=ingested['nombre_archivo'],
                tipo_archivo=ingested['tipo_archivo'],
                fecha_ingesta=ingested['fecha_ingesta']
            )
        
        self.processed_chunks.extend(chunks)
        
        # 3. INDEXACIÓN
        self._print(f"\n[FASE 3: INDEXACIÓN VECTORIAL]")
        indexed = self.vector_engine.add_chunks(chunks)
        self.indexed_count += indexed
        
        summary = {
            'archivo': ingested['nombre_archivo'],
            'tipo': ingested['tipo_archivo'],
            'tamaño_texto': ingested['estadisticas'].get('longitud_texto', 0),
            'chunks_generados': len(chunks),
            'chunks_indexados': indexed,
            'timestamp': datetime.now().isoformat()
        }
        
        self._print(f"\n✓ PIPELINE COMPLETADO")
        self._print(f"  Chunks generados: {len(chunks)}")
        self._print(f"  Chunks indexados: {indexed}")
        
        return summary
    
    def ingest_and_index_directory(self, directory_path: str) -> List[Dict[str, Any]]:
        """
        Ingesta y indexa todos los archivos de un directorio.
        
        Args:
            directory_path: Ruta del directorio
            
        Returns:
            Lista de resúmenes de procesamiento
        """
        path = Path(directory_path)
        summaries = []
        
        for file_path in sorted(path.glob('*')):
            if file_path.suffix.lower() in {'.xlsx', '.xls', '.pdf', '.csv', '.txt'}:
                try:
                    summary = self.ingest_and_index_file(str(file_path))
                    summaries.append(summary)
                except Exception as e:
                    self._print(f"✗ Error procesando {file_path.name}: {str(e)}")
        
        return summaries
    
    def query(
        self,
        pregunta: str,
        k: int = 5,
        threshold: float = 0.5,
        filters: Optional[Dict[str, Any]] = None
    ) -> Dict[str, Any]:
        """
        Realiza una consulta al sistema RAG.
        
        Args:
            pregunta: Pregunta del usuario
            k: Chunks a recuperar
            threshold: Umbral de similitud
            filters: Filtros por metadatos
            
        Returns:
            Respuesta estructurada
        """
        if self.indexed_count == 0:
            return {
                'pregunta': pregunta,
                'respuesta': 'El sistema RAG no tiene documentos indexados. Agrega documentos primero.',
                'chunks_utilizados': 0,
                'fuentes': []
            }
        
        return self.retriever.query(
            pregunta=pregunta,
            k=k,
            threshold=threshold,
            filters=filters
        )
    
    def query_by_ticket(self, ticket_id: str, k: int = 10) -> Dict[str, Any]:
        """
        Busca toda la información relacionada con un ticket específico.
        
        Args:
            ticket_id: ID del ticket
            k: Chunks a recuperar
            
        Returns:
            Respuesta completa sobre el ticket
        """
        self._print(f"\n{'='*80}")
        self._print(f"BÚSQUEDA POR TICKET: {ticket_id}")
        self._print(f"{'='*80}")
        
        return self.retriever.query(
            pregunta=f"Información del Ticket {ticket_id}",
            k=k,
            threshold=0.3,
            filters={'ticket_id': ticket_id}
        )
    
    def batch_query(self, preguntas: List[str], k: int = 5) -> List[Dict[str, Any]]:
        """
        Procesa múltiples preguntas.
        
        Args:
            preguntas: Lista de preguntas
            k: Chunks por pregunta
            
        Returns:
            Lista de respuestas
        """
        return self.retriever.batch_query(preguntas, k=k)
    
    def save_index(self, name: Optional[str] = None) -> str:
        """
        Guarda el índice FAISS en disco.
        
        Args:
            name: Nombre personalizado
            
        Returns:
            Ruta del archivo guardado
        """
        index_name = name or self.name
        return self.vector_engine.save_index(index_name)
    
    def load_index(self, name: str) -> bool:
        """
        Carga un índice FAISS desde disco.
        
        Args:
            name: Nombre del índice
            
        Returns:
            True si se cargó correctamente
        """
        success = self.vector_engine.load_index(name)
        if success:
            self.index_loaded = True
        return success
    
    def get_statistics(self) -> Dict[str, Any]:
        """Retorna estadísticas del sistema."""
        stats = self.vector_engine.get_statistics()
        stats['motor_rag'] = self.name
        stats['total_documentos_procesados'] = len(self.ingested_documents)
        stats['total_chunks_procesados'] = len(self.processed_chunks)
        stats['indice_cargado'] = self.index_loaded
        
        return stats
    
    def export_statistics_json(self, output_path: str) -> None:
        """Exporta estadísticas a archivo JSON."""
        stats = self.get_statistics()
        stats['timestamp'] = datetime.now().isoformat()
        
        with open(output_path, 'w', encoding='utf-8') as f:
            json.dump(stats, f, ensure_ascii=False, indent=2)
        
        self._print(f"✓ Estadísticas exportadas: {output_path}")
    
    def _print(self, message: str) -> None:
        """Imprime mensaje si verbose está activado."""
        if self.verbose:
            print(message)


def main():
    """Función principal: demostración completa."""
    
    print("\n" + "="*80)
    print("DEMOSTRACIÓN COMPLETA DEL SISTEMA RAG")
    print("="*80)
    
    # 1. Crear motor RAG
    rag = RAGEngine(
        name="demo_rag_2026",
        model_name="all-MiniLM-L6-v2",
        verbose=True
    )
    
    # 2. Ingestar directorio
    uploads_dir = Path("./uploads")
    
    if uploads_dir.exists():
        print(f"\n[INGESTA DE DIRECTORIO: {uploads_dir}]")
        summaries = rag.ingest_and_index_directory(str(uploads_dir))
        
        print("\n" + "="*80)
        print("RESUMEN DE INGESTIÓN")
        print("="*80)
        
        for summary in summaries:
            print(f"\n✓ {summary['archivo']}")
            print(f"  Tipo: {summary['tipo']}")
            print(f"  Chunks: {summary['chunks_generados']}")
        
        # 3. Realizar consultas
        print("\n" + "="*80)
        print("PRUEBAS DE CONSULTAS")
        print("="*80)
        
        # Query 1: Genérica
        print("\n[TEST 1] Consulta general")
        response1 = rag.query("¿Cuál es el contenido de los documentos?", k=3)
        print(f"\nPregunta: {response1['pregunta']}")
        print(f"Respuesta:\n{response1['respuesta']}")
        print(f"Chunks utilizados: {response1['chunks_utilizados']}")
        
        # Query 2: Por ticket
        print("\n" + "="*80)
        print("[TEST 2] Búsqueda por ticket")
        stats = rag.get_statistics()
        if stats.get('tickets'):
            ticket = stats['tickets'][0]
            response2 = rag.query_by_ticket(ticket, k=5)
            print(f"\nPregunta: {response2['pregunta']}")
            print(f"Respuesta:\n{response2['respuesta']}")
            print(f"Chunks utilizados: {response2['chunks_utilizados']}")
        
        # 4. Guardar índice
        print("\n" + "="*80)
        print("GUARDANDO ÍNDICE")
        print("="*80)
        index_path = rag.save_index("demo_index")
        print(f"Índice guardado en: {index_path}")
        
        # 5. Estadísticas finales
        print("\n" + "="*80)
        print("ESTADÍSTICAS FINALES")
        print("="*80)
        
        stats = rag.get_statistics()
        for key, value in stats.items():
            if key not in ['documentos', 'tickets']:
                print(f"{key}: {value}")
        
        # Exportar estadísticas
        rag.export_statistics_json("rag_statistics.json")
    
    else:
        print(f"\n✗ Directorio de uploads no encontrado: {uploads_dir}")
        print("Creando datos de demostración...")
        
        # Crear chunks de demostración
        from text_processor_advanced import TextChunk
        
        demo_chunks = [
            TextChunk(
                contenido="Ticket 6261: Sistema de servidor requiere mantenimiento urgente.",
                chunk_id="demo_chunk_0",
                nombre_archivo="demo_tickets.txt",
                tipo_archivo="txt",
                numero_chunk=0,
                total_chunks=2,
                longitud=67,
                ticket_id="6261"
            ),
            TextChunk(
                contenido="Se debe actualizar la base de datos a versión 14.5 para seguridad.",
                chunk_id="demo_chunk_1",
                nombre_archivo="demo_tickets.txt",
                tipo_archivo="txt",
                numero_chunk=1,
                total_chunks=2,
                longitud=73,
                ticket_id="6261"
            )
        ]
        
        rag.vector_engine.add_chunks(demo_chunks)
        rag.indexed_count = len(demo_chunks)
        
        # Realizar consulta
        print("\n" + "="*80)
        print("CONSULTA DE DEMOSTRACIÓN")
        print("="*80)
        
        response = rag.query("Dame toda la información del ticket 6261")
        print(f"\nPregunta: {response['pregunta']}")
        print(f"Respuesta:\n{response['respuesta']}")
        print(f"Chunks utilizados: {response['chunks_utilizados']}")


if __name__ == "__main__":
    main()
