#!/usr/bin/env python3
"""
EJEMPLO PRÁCTICO COMPLETO DEL SISTEMA RAG
Demostración funcional con datos reales de la carpeta uploads/

Uso:
    python example_rag_complete.py

Resultado:
    - Ingesta de todos los documentos
    - Indexación automática
    - Consultas de ejemplo
    - Respuestas estructuradas
    - Estadísticas finales
"""

import sys
from pathlib import Path

# Agregar al path
sys.path.insert(0, str(Path(__file__).parent))

from rag_engine import RAGEngine


def print_section(title: str):
    """Imprime un título de sección."""
    print("\n" + "="*80)
    print(f" {title}")
    print("="*80)


def print_response(response: dict):
    """Imprime una respuesta estructurada."""
    print(f"\n📋 PREGUNTA:")
    print(f"   {response['pregunta']}")
    
    print(f"\n💡 RESPUESTA:")
    print(response['respuesta'])
    
    print(f"\n📊 ESTADÍSTICAS:")
    print(f"   - Chunks utilizados: {response['chunks_utilizados']}")
    print(f"   - Similitud promedio: {response.get('similitud_promedio', 0):.2%}")
    
    print(f"\n📁 FUENTES:")
    for fuente in response['fuentes']:
        print(f"   - {fuente['nombre']} ({fuente['tipo']})")
        print(f"     Chunks utilizados: {fuente['chunks_utilizados']}")


def main():
    """Función principal de demostración."""
    
    print_section("INICIALIZANDO SISTEMA RAG")
    print("Sistema: Retrieval Augmented Generation")
    print("Versión: Production-Ready 1.0")
    print("Componentes: Ingesta | Limpieza | Chunking | Embeddings | FAISS | Búsqueda")
    
    # Crear motor RAG
    rag = RAGEngine(
        name="ejemplo_completo_2026",
        model_name="all-MiniLM-L6-v2",
        verbose=True
    )
    
    # Verificar si hay documentos
    uploads_dir = Path("./uploads")
    
    if not uploads_dir.exists():
        print_section("ERROR: DIRECTORIO NO ENCONTRADO")
        print(f"No existe la carpeta: {uploads_dir.absolute()}")
        print("\nCreando ejemplo con datos de demostración...")
        
        # Usar datos de demostración
        from text_processor_advanced import TextChunk
        
        demo_chunks = [
            TextChunk(
                contenido="""Ticket 6261: Sistema de producción requiere actualización urgente.
                Descripción: El servidor principal presenta vulnerabilidades de seguridad críticas.
                Prioridad: ALTA - Requiere atención inmediata.
                Estimado de tiempo: 4 horas de mantenimiento.""",
                chunk_id="demo_chunk_0",
                nombre_archivo="tickets_demo.txt",
                tipo_archivo="txt",
                numero_chunk=0,
                total_chunks=2,
                longitud=250,
                ticket_id="6261"
            ),
            TextChunk(
                contenido="""Acciones requeridas:
                1. Realizar respaldo completo de base de datos
                2. Actualizar sistema operativo a versión 8.2.1
                3. Aplicar patches de seguridad críticos
                4. Realizar pruebas de funcionamiento
                Responsable: Equipo de DevOps""",
                chunk_id="demo_chunk_1",
                nombre_archivo="tickets_demo.txt",
                tipo_archivo="txt",
                numero_chunk=1,
                total_chunks=2,
                longitud=200,
                ticket_id="6261"
            ),
            TextChunk(
                contenido="""El sistema de respaldo automático está funcionando correctamente.
                Última ejecución: 14/01/2026 02:00 AM
                Volumen respaldado: 2.3 TB
                Integridad verificada: 99.99%
                Estado: HEALTHY (sin errores)""",
                chunk_id="demo_chunk_2",
                nombre_archivo="reporte_sistema.txt",
                tipo_archivo="txt",
                numero_chunk=0,
                total_chunks=1,
                longitud=200
            )
        ]
        
        print("\n[INDEXANDO DATOS DE DEMOSTRACIÓN]")
        rag.vector_engine.add_chunks(demo_chunks)
        rag.indexed_count = len(demo_chunks)
        print(f"✓ {len(demo_chunks)} chunks indexados")
    
    else:
        # Ingestar documentos reales
        print_section("FASE 1: INGESTA DE DOCUMENTOS")
        print(f"Carpeta: {uploads_dir.absolute()}")
        
        summaries = rag.ingest_and_index_directory(str(uploads_dir))
        
        if not summaries:
            print("⚠ No se encontraron archivos soportados en la carpeta")
            return
        
        print_section("RESUMEN DE INGESTIÓN")
        
        total_chunks = 0
        for summary in summaries:
            print(f"\n✓ {summary['archivo']}")
            print(f"  Tipo: {summary['tipo']}")
            print(f"  Tamaño: {summary['tamaño_texto']} caracteres")
            print(f"  Chunks generados: {summary['chunks_generados']}")
            total_chunks += summary['chunks_generados']
        
        print(f"\n📊 TOTALES:")
        print(f"  Documentos: {len(summaries)}")
        print(f"  Chunks indexados: {total_chunks}")
    
    # ========================================================================
    # REALIZAR CONSULTAS DE EJEMPLO
    # ========================================================================
    
    print_section("FASE 2: CONSULTAS DE BÚSQUEDA SEMÁNTICA")
    
    # Consulta 1: Sobre ticket 6261
    print("\n[CONSULTA 1] Información del Ticket 6261")
    response1 = rag.query(
        "Dame toda la información del ticket 6261",
        k=5,
        threshold=0.4
    )
    print_response(response1)
    
    # Consulta 2: Búsqueda general
    print("\n" + "-"*80)
    print("\n[CONSULTA 2] Información sobre actualizaciones de sistemas")
    response2 = rag.query(
        "¿Qué actualizaciones se requieren?",
        k=5,
        threshold=0.4
    )
    print_response(response2)
    
    # Consulta 3: Sobre estado del sistema
    print("\n" + "-"*80)
    print("\n[CONSULTA 3] Estado actual del sistema de respaldo")
    response3 = rag.query(
        "¿Cómo está el sistema de respaldo?",
        k=3,
        threshold=0.4
    )
    print_response(response3)
    
    # Consulta 4: Búsqueda sin información
    print("\n" + "-"*80)
    print("\n[CONSULTA 4] Consulta sin información disponible")
    response4 = rag.query(
        "¿Cuál es el precio de las licencias?",
        k=5,
        threshold=0.8
    )
    print_response(response4)
    
    # Consulta 5: Búsqueda por ticket específico
    print("\n" + "-"*80)
    print("\n[CONSULTA 5] Búsqueda especializada por ticket")
    
    stats = rag.get_statistics()
    if stats.get('tickets'):
        ticket = stats['tickets'][0]
        response5 = rag.query_by_ticket(ticket, k=10)
        print_response(response5)
    else:
        print("No hay tickets detectados en los documentos")
    
    # ========================================================================
    # ESTADÍSTICAS FINALES
    # ========================================================================
    
    print_section("ESTADÍSTICAS FINALES DEL SISTEMA")
    
    stats = rag.get_statistics()
    
    print(f"\n📊 ÍNDICE VECTORIAL:")
    print(f"   Total de chunks: {stats.get('total_chunks', 0)}")
    print(f"   Total de documentos: {stats.get('total_documentos', 0)}")
    print(f"   Modelo de embeddings: {stats.get('embedding_model', 'N/A')}")
    print(f"   Dimensiones: {stats.get('embedding_dim', 0)}D")
    
    if stats.get('documentos'):
        print(f"\n📄 DOCUMENTOS PROCESADOS:")
        for doc in stats['documentos'][:10]:  # Mostrar máximo 10
            print(f"   - {doc}")
        if len(stats['documentos']) > 10:
            print(f"   ... y {len(stats['documentos']) - 10} más")
    
    if stats.get('tickets'):
        print(f"\n🎫 TICKETS DETECTADOS ({len(stats['tickets'])}):")
        for ticket in stats['tickets'][:10]:  # Mostrar máximo 10
            print(f"   - Ticket {ticket}")
        if len(stats['tickets']) > 10:
            print(f"   ... y {len(stats['tickets']) - 10} más")
    
    # ========================================================================
    # GUARDAR ÍNDICE
    # ========================================================================
    
    print_section("GUARDANDO ÍNDICE EN DISCO")
    
    index_path = rag.save_index("ejemplo_completo_index")
    print(f"✓ Índice guardado en: {index_path}")
    
    # Exportar estadísticas
    rag.export_statistics_json("rag_statistics_example.json")
    print(f"✓ Estadísticas exportadas: rag_statistics_example.json")
    
    # ========================================================================
    # DEMOSTRACIÓN DE CARGA
    # ========================================================================
    
    print_section("DEMOSTRACIÓN: CARGANDO ÍNDICE GUARDADO")
    
    # Crear nuevo motor y cargar índice
    rag_nuevo = RAGEngine(name="loaded_rag", verbose=False)
    
    if rag_nuevo.load_index("ejemplo_completo_index"):
        print("✓ Índice cargado correctamente")
        
        # Hacer una consulta con índice cargado
        print("\nRealizing consulta con índice cargado...")
        response = rag_nuevo.query("información del ticket 6261", k=3)
        print(f"✓ Consulta exitosa: {response['chunks_utilizados']} chunks encontrados")
    else:
        print("✗ Error cargando índice")
    
    # ========================================================================
    # INFORMACIÓN FINAL
    # ========================================================================
    
    print_section("✅ DEMOSTRACIÓN COMPLETADA")
    
    print("""
El sistema RAG ha demostrado:

✓ INGESTA:        Lectura de múltiples formatos (Excel, PDF, CSV, TXT)
✓ PROCESAMIENTO:  Limpieza inteligente y chunking con solapamiento
✓ EMBEDDINGS:     Vectorización semántica de fragmentos
✓ INDEXACIÓN:     Almacenamiento en FAISS + metadatos
✓ BÚSQUEDA:       Recuperación semántica con filtros
✓ RESPUESTA:      Compilación de respuestas estructuradas
✓ PERSISTENCIA:   Guardado y carga de índices
✓ VALIDACIÓN:     Solo información de documentos (sin alucinaciones)

PRÓXIMOS PASOS:

1. Integración con API REST (endpoints en Flask)
2. Interfaz web para consultas
3. Mejora con modelos LLM (GPT, Claude)
4. Escalado a millones de chunks
5. Reranking avanzado
6. Búsqueda híbrida (BM25 + semántica)

Para más información, ver: RAG_SYSTEM_DOCUMENTATION.py
    """)


if __name__ == "__main__":
    main()
