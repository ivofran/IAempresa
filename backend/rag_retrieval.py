"""
MÓDULO DE RECUPERACIÓN Y GENERACIÓN RAG
Búsqueda semántica avanzada y construcción de respuestas estructuradas.
"""

from typing import List, Dict, Any, Optional
from datetime import datetime
import json

from vector_index import VectorIndexEngine


class RAGRetriever:
    """Sistema completo de recuperación y generación RAG."""
    
    def __init__(
        self,
        vector_engine: VectorIndexEngine,
        model_name: str = "all-MiniLM-L6-v2",
        verbose: bool = True
    ):
        """
        Inicializa el sistema RAG.
        
        Args:
            vector_engine: Instancia de VectorIndexEngine
            model_name: Modelo de embeddings
            verbose: Si True, imprime información
        """
        self.vector_engine = vector_engine
        self.model_name = model_name
        self.verbose = verbose
        
        # Prompt del sistema
        self.system_prompt = """Responde únicamente usando la información contenida en los documentos proporcionados.
Si la información solicitada no existe en los documentos, indícalo explícitamente sin inventar.
Estructura las respuestas de forma clara con listas, campos y títulos cuando sea apropiado."""
    
    def search(
        self,
        query: str,
        k: int = 5,
        threshold: float = 0.5,
        filters: Optional[Dict[str, Any]] = None
    ) -> List[Dict[str, Any]]:
        """
        Búsqueda semántica con filtros opcionales.
        
        Args:
            query: Pregunta o búsqueda
            k: Número de resultados
            threshold: Umbral de similitud
            filters: Filtros por metadatos (ej: {'ticket_id': '6261'})
            
        Returns:
            Lista de chunks más relevantes
        """
        self._print(f"\n{'='*80}")
        self._print(f"BÚSQUEDA RAG")
        self._print(f"{'='*80}")
        self._print(f"Query: {query}")
        
        results = self.vector_engine.search(
            query=query,
            k=k,
            threshold=threshold,
            filters=filters
        )
        
        return results
    
    def generate_response(
        self,
        query: str,
        chunks: List[Dict[str, Any]],
        include_sources: bool = True
    ) -> Dict[str, Any]:
        """
        Genera respuesta estructurada a partir de chunks relevantes.
        
        Especificaciones:
        - Respuesta construida ÚNICAMENTE con información de chunks
        - Nunca inventa información
        - Estructura: listas, campos, títulos
        - Indica explícitamente si no hay información
        
        Args:
            query: Pregunta original
            chunks: Chunks relevantes encontrados
            include_sources: Si True, incluye referencias a fuentes
            
        Returns:
            Diccionario con respuesta estructurada
        """
        self._print(f"\n[GENERACIÓN DE RESPUESTA]")
        self._print(f"Chunks relevantes: {len(chunks)}")
        
        if not chunks:
            return {
                'pregunta': query,
                'respuesta': 'La información solicitada no se encuentra en los documentos disponibles.',
                'chunks_utilizados': 0,
                'fuentes': [],
                'estructura': 'sin_informacion'
            }
        
        # Agrupar chunks por ticket_id si existen
        chunks_por_ticket = self._agrupar_por_ticket(chunks)
        
        # Compilar respuesta
        respuesta_text = self._compilar_respuesta(query, chunks, chunks_por_ticket)
        
        # Fuentes
        fuentes = self._extraer_fuentes(chunks) if include_sources else []
        
        response = {
            'pregunta': query,
            'respuesta': respuesta_text,
            'chunks_utilizados': len(chunks),
            'similitud_promedio': sum(c['similitud'] for c in chunks) / len(chunks) if chunks else 0,
            'fuentes': fuentes,
            'timestamp': datetime.now().isoformat()
        }
        
        self._print(f"✓ Respuesta generada")
        self._print(f"  Chunks utilizados: {len(chunks)}")
        self._print(f"  Similitud promedio: {response['similitud_promedio']:.2%}")
        
        return response
    
    def query(
        self,
        pregunta: str,
        k: int = 5,
        threshold: float = 0.5,
        filters: Optional[Dict[str, Any]] = None
    ) -> Dict[str, Any]:
        """
        Pipeline completo: búsqueda + generación de respuesta.
        
        Args:
            pregunta: Pregunta del usuario
            k: Número de chunks a recuperar
            threshold: Umbral de similitud
            filters: Filtros (ej: {'ticket_id': '6261'})
            
        Returns:
            Respuesta completa estructurada
        """
        # Búsqueda
        chunks = self.search(pregunta, k=k, threshold=threshold, filters=filters)
        
        # Generación
        response = self.generate_response(pregunta, chunks)
        
        return response
    
    def _agrupar_por_ticket(self, chunks: List[Dict[str, Any]]) -> Dict[str, List[Dict]]:
        """Agrupa chunks por ticket_id."""
        grouped = {}
        
        for chunk in chunks:
            ticket = chunk.get('ticket_id', 'sin_ticket')
            if ticket not in grouped:
                grouped[ticket] = []
            grouped[ticket].append(chunk)
        
        return grouped
    
    def _compilar_respuesta(
        self,
        query: str,
        chunks: List[Dict[str, Any]],
        chunks_por_ticket: Dict[str, List[Dict]]
    ) -> str:
        """Compila la respuesta estructurada."""
        lines = []
        
        # Detectar si la query es sobre un ticket específico
        is_ticket_query = any(
            str(ticket).isdigit() 
            for ticket in chunks_por_ticket.keys() 
            if ticket != 'sin_ticket'
        )
        
        if is_ticket_query and len(chunks_por_ticket) > 1:
            # Si hay múltiples tickets, mostrar por ticket
            return self._compilar_por_tickets(chunks_por_ticket)
        else:
            # Compilación general
            return self._compilar_general(chunks)
    
    def _compilar_por_tickets(self, chunks_por_ticket: Dict[str, List[Dict]]) -> str:
        """Compila respuesta organizada por tickets."""
        lines = []
        
        for ticket, chunks in chunks_por_ticket.items():
            if ticket != 'sin_ticket':
                lines.append(f"\n## Ticket {ticket}")
            else:
                lines.append(f"\n## Información General")
            
            # Agrupar por archivo dentro del ticket
            por_archivo = {}
            for chunk in chunks:
                archivo = chunk['nombre_archivo']
                if archivo not in por_archivo:
                    por_archivo[archivo] = []
                por_archivo[archivo].append(chunk)
            
            # Mostrar por archivo
            for archivo, chunks_archivo in por_archivo.items():
                lines.append(f"\n### Fuente: {archivo}")
                
                # Mostrar contenido de chunks
                for chunk in chunks_archivo:
                    lines.append(f"\n- {chunk['contenido']}")
        
        return "\n".join(lines)
    
    def _compilar_general(self, chunks: List[Dict[str, Any]]) -> str:
        """Compila respuesta general."""
        lines = []
        
        # Agrupar por archivo
        por_archivo = {}
        for chunk in chunks:
            archivo = chunk['nombre_archivo']
            if archivo not in por_archivo:
                por_archivo[archivo] = []
            por_archivo[archivo].append(chunk)
        
        # Resumen introductorio
        lines.append(f"Se encontraron {len(chunks)} fragmentos relevantes:")
        
        # Mostrar por archivo
        for archivo, chunks_archivo in por_archivo.items():
            lines.append(f"\n### De: {archivo}")
            
            for idx, chunk in enumerate(chunks_archivo, 1):
                similitud_pct = chunk['similitud'] * 100
                lines.append(f"\n**Resultado {idx}** (Similitud: {similitud_pct:.1f}%)")
                lines.append(f"  {chunk['contenido']}")
        
        # Resumen final
        if len(chunks) > 0:
            lines.append(f"\n---")
            lines.append(f"Total de información relevante encontrada: {len(chunks)} fragmentos de {len(set(c['nombre_archivo'] for c in chunks))} documentos")
        
        return "\n".join(lines)
    
    def _extraer_fuentes(self, chunks: List[Dict[str, Any]]) -> List[Dict[str, Any]]:
        """Extrae metadatos de fuentes."""
        fuentes = {}
        
        for chunk in chunks:
            clave = (chunk['nombre_archivo'], chunk['tipo_archivo'])
            if clave not in fuentes:
                fuentes[clave] = {
                    'nombre': chunk['nombre_archivo'],
                    'tipo': chunk['tipo_archivo'],
                    'chunks_utilizados': 0,
                    'fecha_ingesta': chunk['fecha_ingesta']
                }
            fuentes[clave]['chunks_utilizados'] += 1
        
        return list(fuentes.values())
    
    def batch_query(self, preguntas: List[str], k: int = 5) -> List[Dict[str, Any]]:
        """
        Procesa múltiples preguntas.
        
        Args:
            preguntas: Lista de preguntas
            k: Chunks por pregunta
            
        Returns:
            Lista de respuestas
        """
        self._print(f"\n[PROCESAMIENTO BATCH]")
        self._print(f"Preguntas a procesar: {len(preguntas)}")
        
        respuestas = []
        for i, pregunta in enumerate(preguntas, 1):
            self._print(f"  [{i}/{len(preguntas)}] {pregunta}")
            respuesta = self.query(pregunta, k=k)
            respuestas.append(respuesta)
        
        return respuestas
    
    def _print(self, message: str) -> None:
        """Imprime mensaje si verbose está activado."""
        if self.verbose:
            print(message)


def main():
    """Función principal para pruebas."""
    # Crear chunks de prueba
    from text_processor_advanced import TextChunk
    from vector_index import VectorIndexEngine
    
    chunks = [
        TextChunk(
            contenido="El Ticket 6261 requiere mantenimiento urgente del servidor de producción.",
            chunk_id="doc1_chunk_0",
            nombre_archivo="tickets.txt",
            tipo_archivo="txt",
            numero_chunk=0,
            total_chunks=2,
            longitud=75,
            ticket_id="6261"
        ),
        TextChunk(
            contenido="Se debe actualizar la base de datos a la versión 14.5 para corregir vulnerabilidades.",
            chunk_id="doc1_chunk_1",
            nombre_archivo="tickets.txt",
            tipo_archivo="txt",
            numero_chunk=1,
            total_chunks=2,
            longitud=85,
            ticket_id="6261"
        ),
        TextChunk(
            contenido="El sistema de respaldo está funcionando correctamente sin problemas identificados.",
            chunk_id="doc2_chunk_0",
            nombre_archivo="reporte_sistema.txt",
            tipo_archivo="txt",
            numero_chunk=0,
            total_chunks=1,
            longitud=85
        )
    ]
    
    # Crear engine
    vector_engine = VectorIndexEngine(verbose=True)
    vector_engine.add_chunks(chunks)
    
    # Crear retriever
    retriever = RAGRetriever(vector_engine, verbose=True)
    
    # Prueba 1: Query sobre ticket 6261
    print("\n" + "="*80)
    print("TEST 1: Consulta sobre Ticket 6261")
    print("="*80)
    
    response1 = retriever.query("Dame toda la información del ticket 6261")
    print("\nRESPUESTA:")
    print(response1['respuesta'])
    
    # Prueba 2: Query sobre sistema de respaldo
    print("\n" + "="*80)
    print("TEST 2: Consulta sobre sistema de respaldo")
    print("="*80)
    
    response2 = retriever.query("¿Cómo está el sistema de respaldo?")
    print("\nRESPUESTA:")
    print(response2['respuesta'])
    
    # Prueba 3: Query sin información
    print("\n" + "="*80)
    print("TEST 3: Consulta sin información disponible")
    print("="*80)
    
    response3 = retriever.query("¿Cuál es el precio del producto X?", threshold=0.9)
    print("\nRESPUESTA:")
    print(response3['respuesta'])


if __name__ == "__main__":
    main()
