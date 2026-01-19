"""
MÓDULO DE INDEXACIÓN VECTORIAL
Gestión de embeddings semánticos, FAISS y almacenamiento de índices.
"""

import json
import pickle
import numpy as np
from pathlib import Path
from typing import List, Dict, Any, Optional, Tuple
from datetime import datetime

try:
    import faiss
    FAISS_AVAILABLE = True
except ImportError:
    FAISS_AVAILABLE = False

from sentence_transformers import SentenceTransformer

from text_processor_advanced import TextChunk


class VectorIndexEngine:
    """Motor de indexación vectorial con FAISS."""
    
    def __init__(
        self,
        model_name: str = "all-MiniLM-L6-v2",
        index_dir: str = "./vector_indices",
        verbose: bool = True
    ):
        """
        Inicializa el motor de indexación vectorial.
        
        Args:
            model_name: Modelo de sentence-transformers a usar
            index_dir: Directorio para almacenar índices
            verbose: Si True, imprime información
        """
        if not FAISS_AVAILABLE:
            raise ImportError("FAISS no está instalado. Instala: pip install faiss-cpu")
        
        self.verbose = verbose
        self.model_name = model_name
        self.index_dir = Path(index_dir)
        self.index_dir.mkdir(parents=True, exist_ok=True)
        
        # Cargar modelo de embeddings
        self._print(f"Cargando modelo de embeddings: {model_name}...")
        self.model = SentenceTransformer(model_name)
        self.embedding_dim = self.model.get_sentence_embedding_dimension()
        self._print(f"✓ Modelo cargado. Dimensión de embeddings: {self.embedding_dim}")
        
        # Índices y metadatos
        self.index: Optional[faiss.IndexFlatL2] = None
        self.chunks_metadata: List[Dict[str, Any]] = []
        self.index_name = "rag_index"
    
    def add_chunks(self, chunks: List[TextChunk]) -> int:
        """
        Agrega chunks al índice con embeddings.
        
        Especificaciones:
        - Genera embeddings semánticos para cada chunk
        - Almacena metadatos por chunk
        - Indexa individualmente (no documentos completos)
        
        Args:
            chunks: Lista de TextChunk a indexar
            
        Returns:
            Cantidad de chunks indexados
        """
        if not chunks:
            self._print("⚠ No hay chunks para indexar")
            return 0
        
        self._print(f"\n[INDEXACIÓN DE CHUNKS]")
        self._print(f"Procesando {len(chunks)} chunks...")
        
        # Extraer contenido para embeddings
        contents = [chunk.contenido for chunk in chunks]
        
        # Generar embeddings
        self._print("Generando embeddings semánticos...")
        embeddings = self.model.encode(contents, show_progress_bar=True)
        embeddings = embeddings.astype('float32')
        
        self._print(f"Shape de embeddings: {embeddings.shape}")
        
        # Crear o extender índice FAISS
        if self.index is None:
            self.index = faiss.IndexFlatL2(self.embedding_dim)
            self._print("Nuevo índice FAISS creado")
        
        # Agregar embeddings al índice
        self.index.add(embeddings)
        
        # Almacenar metadatos
        for chunk in chunks:
            metadata = chunk.to_dict()
            # No almacenar el contenido completo en metadatos (ahorra espacio)
            metadata['contenido'] = metadata['contenido'][:200] + "..."
            self.chunks_metadata.append(metadata)
        
        self._print(f"✓ {len(chunks)} chunks indexados")
        self._print(f"  Total de chunks en índice: {len(self.chunks_metadata)}")
        self._print(f"  Tamaño del índice: {self.index.ntotal} vectores")
        
        return len(chunks)
    
    def search(
        self,
        query: str,
        k: int = 5,
        threshold: float = 0.7,
        filters: Optional[Dict[str, Any]] = None
    ) -> List[Dict[str, Any]]:
        """
        Búsqueda semántica en el índice.
        
        Args:
            query: Texto de búsqueda
            k: Número de resultados a retornar
            threshold: Umbral de similitud (0-1)
            filters: Filtros por metadatos (ej: {'ticket_id': '6261'})
            
        Returns:
            Lista de resultados con chunks y puntuaciones
        """
        if self.index is None or len(self.chunks_metadata) == 0:
            raise ValueError("Índice vacío. Agrega chunks primero.")
        
        self._print(f"\n[BÚSQUEDA SEMÁNTICA]")
        self._print(f"Query: '{query}'")
        if filters:
            self._print(f"Filtros: {filters}")
        
        # Generar embedding de la query
        query_embedding = self.model.encode([query])
        query_embedding = query_embedding.astype('float32')
        
        # Búsqueda en FAISS
        distances, indices = self.index.search(query_embedding, min(k * 2, self.index.ntotal))
        distances = distances[0]
        indices = indices[0]
        
        # Convertir distancias L2 a similitud
        # L2 distance = sqrt(sum((a-b)^2))
        # similarity = 1 / (1 + distance)
        similarities = 1.0 / (1.0 + distances)
        
        results = []
        for idx, similarity in zip(indices, similarities):
            if similarity < threshold:
                continue
            
            metadata = self.chunks_metadata[idx]
            
            # Aplicar filtros
            if filters:
                skip = False
                for filter_key, filter_value in filters.items():
                    if metadata.get(filter_key) != filter_value:
                        skip = True
                        break
                if skip:
                    continue
            
            # Recuperar contenido completo
            chunk = self._get_chunk_content(idx)
            
            results.append({
                'indice': int(idx),
                'similitud': float(similarity),
                'chunk_id': metadata['chunk_id'],
                'nombre_archivo': metadata['nombre_archivo'],
                'tipo_archivo': metadata['tipo_archivo'],
                'ticket_id': metadata.get('ticket_id'),
                'numero_chunk': metadata['numero_chunk'],
                'total_chunks': metadata['total_chunks'],
                'contenido': chunk,
                'longitud': metadata['longitud'],
                'fuente': metadata.get('fuente', ''),
                'fecha_ingesta': metadata['fecha_ingesta']
            })
        
        self._print(f"✓ Encontrados {len(results)} resultados relevantes")
        
        return sorted(results, key=lambda x: x['similitud'], reverse=True)[:k]
    
    def _get_chunk_content(self, idx: int) -> str:
        """Obtiene el contenido completo de un chunk."""
        # Por ahora retornar preview del metadata
        # En producción, este sería recuperado de un almacenamiento persistente
        return self.chunks_metadata[idx]['contenido']
    
    def save_index(self, name: Optional[str] = None) -> str:
        """
        Guarda el índice FAISS y metadatos en disco.
        
        Args:
            name: Nombre personalizado del índice
            
        Returns:
            Ruta del archivo guardado
        """
        if self.index is None:
            raise ValueError("No hay índice para guardar")
        
        index_name = name or self.index_name
        index_path = self.index_dir / f"{index_name}.index"
        metadata_path = self.index_dir / f"{index_name}_metadata.json"
        
        self._print(f"\n[GUARDANDO ÍNDICE]")
        self._print(f"Ubicación: {self.index_dir}")
        
        # Guardar índice FAISS
        faiss.write_index(self.index, str(index_path))
        self._print(f"✓ Índice guardado: {index_path.name}")
        
        # Guardar metadatos
        with open(metadata_path, 'w', encoding='utf-8') as f:
            json.dump({
                'chunks_metadata': self.chunks_metadata,
                'timestamp': datetime.now().isoformat(),
                'total_chunks': len(self.chunks_metadata),
                'embedding_model': self.model_name,
                'embedding_dim': self.embedding_dim
            }, f, ensure_ascii=False, indent=2)
        
        self._print(f"✓ Metadatos guardados: {metadata_path.name}")
        self._print(f"  Total de chunks indexados: {len(self.chunks_metadata)}")
        
        return str(index_path)
    
    def load_index(self, name: str) -> bool:
        """
        Carga un índice FAISS y metadatos desde disco.
        
        Args:
            name: Nombre del índice a cargar
            
        Returns:
            True si se cargó exitosamente
        """
        index_path = self.index_dir / f"{name}.index"
        metadata_path = self.index_dir / f"{name}_metadata.json"
        
        if not index_path.exists() or not metadata_path.exists():
            self._print(f"✗ Índice no encontrado: {name}")
            return False
        
        self._print(f"[CARGANDO ÍNDICE]")
        
        try:
            # Cargar índice FAISS
            self.index = faiss.read_index(str(index_path))
            self._print(f"✓ Índice cargado: {index_path.name}")
            
            # Cargar metadatos
            with open(metadata_path, 'r', encoding='utf-8') as f:
                data = json.load(f)
            
            self.chunks_metadata = data['chunks_metadata']
            self.embedding_model = data['embedding_model']
            self._print(f"✓ Metadatos cargados: {metadata_path.name}")
            self._print(f"  Total de chunks: {data['total_chunks']}")
            
            return True
            
        except Exception as e:
            self._print(f"✗ Error cargando índice: {str(e)}")
            return False
    
    def get_statistics(self) -> Dict[str, Any]:
        """Retorna estadísticas del índice."""
        if self.index is None:
            return {'estado': 'vacío'}
        
        files = set(m['nombre_archivo'] for m in self.chunks_metadata)
        tickets = set(m.get('ticket_id') for m in self.chunks_metadata if m.get('ticket_id'))
        
        return {
            'total_chunks': self.index.ntotal,
            'total_documentos': len(files),
            'documentos': list(files),
            'tickets_detectados': len(tickets),
            'tickets': list(tickets),
            'embedding_model': self.model_name,
            'embedding_dim': self.embedding_dim,
            'timestamp': datetime.now().isoformat()
        }
    
    def _print(self, message: str) -> None:
        """Imprime mensaje si verbose está activado."""
        if self.verbose:
            print(message)


def main():
    """Función principal para pruebas."""
    # Crear chunks de prueba
    from text_processor_advanced import TextChunk
    
    chunks = [
        TextChunk(
            contenido="El Ticket 6261 es sobre el mantenimiento del servidor principal de producción.",
            chunk_id="doc1_chunk_0",
            nombre_archivo="tickets.txt",
            tipo_archivo="txt",
            numero_chunk=0,
            total_chunks=1,
            longitud=75,
            ticket_id="6261"
        ),
        TextChunk(
            contenido="Se requiere actualización urgente del software de base de datos.",
            chunk_id="doc1_chunk_1",
            nombre_archivo="tickets.txt",
            tipo_archivo="txt",
            numero_chunk=1,
            total_chunks=1,
            longitud=65,
            ticket_id="6261"
        ),
        TextChunk(
            contenido="El sistema está funcionando correctamente sin problemas identificados.",
            chunk_id="doc2_chunk_0",
            nombre_archivo="reporte.txt",
            tipo_archivo="txt",
            numero_chunk=0,
            total_chunks=1,
            longitud=67
        )
    ]
    
    # Crear índice
    engine = VectorIndexEngine(verbose=True)
    
    # Agregar chunks
    engine.add_chunks(chunks)
    
    # Buscar
    print("\n" + "="*80)
    print("PRUEBA DE BÚSQUEDA")
    print("="*80)
    
    query = "informacion del ticket 6261"
    results = engine.search(query, k=2)
    
    for i, result in enumerate(results, 1):
        print(f"\nResultado {i}:")
        print(f"  Similitud: {result['similitud']:.2%}")
        print(f"  Archivo: {result['nombre_archivo']}")
        print(f"  Ticket: {result['ticket_id']}")
        print(f"  Contenido: {result['contenido'][:100]}...")
    
    # Guardar índice
    engine.save_index("test_index")
    
    # Estadísticas
    print("\n" + "="*80)
    print("ESTADÍSTICAS")
    print("="*80)
    stats = engine.get_statistics()
    for key, value in stats.items():
        print(f"{key}: {value}")


if __name__ == "__main__":
    main()
