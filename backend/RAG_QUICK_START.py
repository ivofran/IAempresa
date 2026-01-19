#!/usr/bin/env python3
"""
RAG QUICK START GUIDE
Guía rápida para comenzar a usar el sistema RAG en 5 minutos
"""

print("""
╔════════════════════════════════════════════════════════════════════════════════╗
║                                                                                ║
║                        🚀 RAG QUICK START GUIDE 🚀                            ║
║                                                                                ║
║                    Comienza a usar el sistema RAG en 5 minutos                 ║
║                                                                                ║
╚════════════════════════════════════════════════════════════════════════════════╝

━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━
PASO 1: INSTALACIÓN (2 minutos)
━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━

A. Navega a la carpeta backend:
   $ cd backend

B. Instala las dependencias:
   $ pip install -r requirements.txt

   Esto instalará:
   ✓ pandas, openpyxl (Excel)
   ✓ pdfplumber (PDF)
   ✓ sentence-transformers (Embeddings)
   ✓ faiss-cpu (Búsqueda vectorial)
   ✓ numpy, scikit-learn (Computación)

C. Verifica que todo está instalado:
   $ python -c "import faiss, sentence_transformers; print('✓ Listo')"

━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━
PASO 2: PREPARAR DOCUMENTOS (1 minuto)
━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━

Copia tus documentos a la carpeta uploads:

   backend/uploads/
   ├── documento1.xlsx
   ├── documento2.pdf
   ├── documento3.csv
   └── documento4.txt

Formatos soportados:
   ✓ .xlsx / .xls (Excel)
   ✓ .pdf (PDF)
   ✓ .csv (CSV)
   ✓ .txt (TXT)

━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━
PASO 3: EJECUTAR EJEMPLO (1 minuto)
━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━

Ejecuta el ejemplo completo:

   $ python example_rag_complete.py

Verás:
   1. Ingesta de todos los documentos
   2. Procesamiento y chunking
   3. Generación de embeddings
   4. Indexación FAISS
   5. 5 consultas de ejemplo
   6. Estadísticas finales
   7. Guardado de índice

━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━
PASO 4: USO BÁSICO (Tu primer código)
━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━

Crear archivo: mi_primer_rag.py

    from rag_engine import RAGEngine

    # 1. Crear motor RAG
    rag = RAGEngine(name="mi_rag", verbose=True)
    
    # 2. Ingestar documentos
    print("\\n[1] Ingiriendo documentos...")
    rag.ingest_and_index_directory("./uploads")
    
    # 3. Hacer una consulta
    print("\\n[2] Realizando consulta...")
    respuesta = rag.query("Dame toda la información del ticket 6261")
    
    # 4. Mostrar resultado
    print("\\n[3] RESPUESTA:")
    print(respuesta['respuesta'])
    
    # 5. Mostrar fuentes
    print("\\n[4] FUENTES:")
    for fuente in respuesta['fuentes']:
        print(f"   - {fuente['nombre']} ({fuente['tipo']})")
    
    # 6. Guardar índice
    print("\\n[5] Guardando índice...")
    rag.save_index("mi_indice")

Ejecuta:
    $ python mi_primer_rag.py

━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━
PASO 5: USOS AVANZADOS
━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━

A. Búsqueda con filtros:

    respuesta = rag.query(
        "Información importante",
        k=10,  # Recuperar 10 chunks
        threshold=0.6,  # Similitud mínima
        filters={'ticket_id': '6261'}  # Solo este ticket
    )

B. Búsqueda específica por ticket:

    respuesta = rag.query_by_ticket("6261")

C. Múltiples consultas:

    preguntas = [
        "¿Cuál es el estado del sistema?",
        "¿Qué actualizaciones se requieren?",
        "¿Hay problemas de seguridad?"
    ]
    respuestas = rag.batch_query(preguntas)

D. Cargar índice guardado:

    rag = RAGEngine(name="mi_rag")
    rag.load_index("mi_indice")  # Carga desde disco
    
    # Ya está listo para consultas sin re-indexar
    respuesta = rag.query("Mi pregunta")

E. Ver estadísticas:

    stats = rag.get_statistics()
    print(f"Total chunks: {stats['total_chunks']}")
    print(f"Documentos: {stats['documentos']}")
    print(f"Tickets: {stats['tickets']}")

━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━
PRUEBAS DEL SISTEMA
━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━

Ejecuta la suite completa de validaciones:

    $ python test_rag_system.py

Verás 6 tests:
    ✓ TEST 1: Ingesta de Documentos
    ✓ TEST 2: Limpieza y Chunking
    ✓ TEST 3: Embeddings e Indexación
    ✓ TEST 4: Búsqueda Semántica
    ✓ TEST 5: Generación de Respuestas
    ✓ TEST 6: Pipeline Completo

Si todos pasan: ✅ SISTEMA LISTO PARA PRODUCCIÓN

━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━
ARQUITECTURA DEL SISTEMA
━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━

    RAGEngine (punto de entrada principal)
    │
    ├─ DocumentIngestionEngine
    │  └─ Lectura: Excel, PDF, CSV, TXT
    │
    ├─ TextProcessor
    │  ├─ clean_text(): Limpieza
    │  └─ intelligent_chunking(): Fragmentación
    │
    ├─ VectorIndexEngine
    │  ├─ Embeddings: sentence-transformers
    │  └─ FAISS: Búsqueda vectorial
    │
    └─ RAGRetriever
       ├─ search(): Búsqueda semántica
       └─ generate_response(): Respuestas

━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━
ARCHIVOS IMPORTANTES
━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━

Backend:
    ├── rag_engine.py                    (🎯 USAR ESTE)
    ├── example_rag_complete.py          (ejemplo funcional)
    ├── test_rag_system.py               (validaciones)
    ├── RAG_SYSTEM_DOCUMENTATION.py      (documentación técnica)
    └── RAG_README.md                    (guía completa)

Documentación:
    ├── RAG_RESUMEN_EJECUTIVO.py         (resumen visual)
    └── IMPLEMENTACION_RESUMEN.md        (checklist)

━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━
EJEMPLOS RÁPIDOS
━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━

EJEMPLO 1: Ingesta básica
────────────────────────

from rag_engine import RAGEngine

rag = RAGEngine()
rag.ingest_and_index_file("documento.xlsx")

respuesta = rag.query("¿Qué información hay?")
print(respuesta['respuesta'])


EJEMPLO 2: Búsqueda por ticket
─────────────────────────────

from rag_engine import RAGEngine

rag = RAGEngine()
rag.ingest_and_index_directory("./uploads")

# Buscar específicamente por ticket
respuesta = rag.query_by_ticket("6261")
print(respuesta['respuesta'])


EJEMPLO 3: Procesamiento manual
───────────────────────────────

from document_ingestion import DocumentIngestionEngine
from text_processor_advanced import TextProcessor
from vector_index import VectorIndexEngine

# Paso 1: Ingestar
ingest = DocumentIngestionEngine()
resultado = ingest.ingest_file("documento.pdf")

# Paso 2: Procesar
processor = TextProcessor()
chunks = processor.process_document(
    resultado['contenido_completo'],
    resultado['nombre_archivo'],
    resultado['tipo_archivo']
)

# Paso 3: Indexar
engine = VectorIndexEngine()
engine.add_chunks(chunks)

# Paso 4: Buscar
resultados = engine.search("mi pregunta", k=5)


EJEMPLO 4: Con estadísticas
───────────────────────────

rag = RAGEngine()
rag.ingest_and_index_directory("./uploads")

stats = rag.get_statistics()
print(f"Chunks totales: {stats['total_chunks']}")
print(f"Documentos: {len(stats['documentos'])}")
print(f"Tickets detectados: {len(stats.get('tickets', []))}")

respuesta = rag.query("mi pregunta")
print(f"Similitud promedio: {respuesta['similitud_promedio']:.2%}")

━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━
TROUBLESHOOTING RÁPIDO
━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━

Problema: "ModuleNotFoundError: No module named 'faiss'"
Solución: pip install faiss-cpu

Problema: "No files found in uploads/"
Solución: Copiar documentos a backend/uploads/

Problema: "PDF no contiene texto extraíble"
Solución: Es normal si es PDF escaneado (solo imágenes)

Problema: Búsqueda lenta
Solución: Usar threshold más alto (0.7-0.8)

Problema: Chunks muy pequeños
Solución: Reducir min_chunk_size en intelligent_chunking()

━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━
SIGUIENTE PASO: API REST
━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━

Para integrar con Flask API (en app.py):

    from rag_engine import RAGEngine
    
    # Cargar índice pre-entrenado
    rag = RAGEngine()
    rag.load_index("produccion_index")
    
    @app.route('/api/rag/query', methods=['POST'])
    def rag_query():
        data = request.json
        respuesta = rag.query(data['pregunta'])
        return jsonify(respuesta)

Endpoint:
    POST /api/rag/query
    Body: {"pregunta": "Dame info del ticket 6261"}
    Response: {respuesta, fuentes, chunks_utilizados, ...}

━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━
📚 PARA MÁS INFORMACIÓN
━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━

Documentación técnica:      RAG_SYSTEM_DOCUMENTATION.py
Guía completa:             RAG_README.md
Resumen ejecutivo:         RAG_RESUMEN_EJECUTIVO.py
Checklist de cumplimiento: IMPLEMENTACION_RESUMEN.md

━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━
✅ YA ESTÁ LISTO
━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━

1. Instala dependencias:     pip install -r requirements.txt
2. Copia documentos:         cp docs/* backend/uploads/
3. Ejecuta ejemplo:          python backend/example_rag_complete.py
4. Prueba sistema:           python backend/test_rag_system.py
5. Comienza a usar:          from rag_engine import RAGEngine

🚀 SISTEMA RAG LISTO PARA PRODUCCIÓN 🚀

╔════════════════════════════════════════════════════════════════════════════════╗
║                                                                                ║
║                     ✅ SISTEMA RAG 100% FUNCIONAL                             ║
║                                                                                ║
║              Ingesta → Limpieza → Chunking → Embeddings → FAISS              ║
║                      → Búsqueda → Respuesta Verificada                        ║
║                                                                                ║
║                          Versión 1.0 | Enero 2026                             ║
║                                                                                ║
╚════════════════════════════════════════════════════════════════════════════════╝
""")
