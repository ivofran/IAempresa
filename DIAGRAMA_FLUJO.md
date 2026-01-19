# 📊 Diagrama de Flujo - Cómo Funciona el Sistema

## Arquitectura General

```
┌─────────────────────────────────────────────────────────────┐
│                    NAVEGADOR (USUARIO)                      │
│                  http://localhost:8000                       │
│          ┌──────────────────────────────────────┐            │
│          │     INTERFAZ WEB (HTML/CSS/JS)       │            │
│          │  - Chat interface                    │            │
│          │  - Upload button (📎)                │            │
│          │  - Search/message input              │            │
│          └──────────────────────────────────────┘            │
└─────────────────────────────────────────────────────────────┘
                           │ HTTP
                           │ JSON
                           ▼
┌─────────────────────────────────────────────────────────────┐
│              BACKEND (FLASK SERVER)                         │
│          http://localhost:5000                              │
│                                                             │
│  ┌────────────────────────────────────────────────┐         │
│  │  Flask Routes (app.py)                         │         │
│  │  - POST /api/upload      → Upload files       │         │
│  │  - POST /api/search      → Search documents   │         │
│  │  - GET  /api/documents   → List documents     │         │
│  │  - GET  /api/stats       → System stats       │         │
│  └────────────────────────────────────────────────┘         │
│                           │                                 │
│          ┌────────────────┼────────────────┐                │
│          ▼                ▼                ▼                │
│  ┌──────────────┐  ┌──────────────┐  ┌──────────────┐      │
│  │ FileProcessor│  │ LocalDocument│  │ GoogleSearch │      │
│  │ - Extract    │  │ Store        │  │ Service      │      │
│  │   text from  │  │ - JSON store │  │ - Web search │      │
│  │   files      │  │ - Search     │  └──────────────┘      │
│  │ - Support 15+│  │ - Full-text  │                        │
│  │   formats    │  │   search     │                        │
│  └──────────────┘  └──────────────┘                        │
│          │                │                                 │
│          └────────────────┼────────────────┐                │
│                           ▼                ▼                │
│              ┌──────────────────────────────┐               │
│              │  documents_store.json        │               │
│              │  (Local persistence)         │               │
│              │  - All documents             │               │
│              │  - Searchable content        │               │
│              │  - Metadata                  │               │
│              └──────────────────────────────┘               │
└─────────────────────────────────────────────────────────────┘
```

## Flujo de Upload (Subir Archivo)

```
                    USER INTERACTION
                          │
                          ▼
        ┌──────────────────────────────────────┐
        │  Click on 📎 button in web interface │
        └──────────────────────────────────────┘
                          │
                          ▼
        ┌──────────────────────────────────────┐
        │  Select file from computer           │
        │  (Supports 15+ formats)              │
        └──────────────────────────────────────┘
                          │
                          ▼
        ┌──────────────────────────────────────┐
        │  JavaScript (frontend/script.js):    │
        │  - Create FormData with file         │
        │  - POST to /api/upload               │
        │  - Show progress bar                 │
        └──────────────────────────────────────┘
                          │
                          ▼ HTTP POST (FormData)
        ┌──────────────────────────────────────┐
        │  Backend: POST /api/upload           │
        │  app.py (line ~110)                  │
        └──────────────────────────────────────┘
                          │
                          ▼
        ┌──────────────────────────────────────┐
        │  FileProcessor.process_file()        │
        │  file_processor.py                   │
        │                                      │
        │  Choose processor based on type:    │
        │  - PDF  → PyPDF2                    │
        │  - DOCX → python-docx               │
        │  - XLSX → openpyxl                  │
        │  - PPTX → python-pptx               │
        │  - TXT  → read directly             │
        │  - CSV  → pandas/csv module         │
        │  - etc.                             │
        └──────────────────────────────────────┘
                          │
                          ▼ (success, content, title, error)
        ┌──────────────────────────────────────┐
        │  LocalDocumentStore.add_document()   │
        │  local_store.py                      │
        │                                      │
        │  1. Load existing docs from JSON    │
        │  2. Create new document object:     │
        │     - id: auto-increment            │
        │     - title: extracted filename     │
        │     - content: extracted text       │
        │     - source_type: 'user_upload'    │
        │     - created_at: timestamp         │
        │  3. Append to documents list        │
        │  4. Save to documents_store.json    │
        └──────────────────────────────────────┘
                          │
                          ▼ JSON saved to disk
        ┌──────────────────────────────────────┐
        │  backend/documents_store.json        │
        │  (File system storage)               │
        │                                      │
        │  [                                   │
        │    {                                 │
        │      "id": 1,                       │
        │      "title": "Document Name",      │
        │      "content": "Full extracted...", │
        │      "source_type": "user_upload",  │
        │      "created_at": "2024-01-01..."  │
        │    }                                 │
        │  ]                                   │
        └──────────────────────────────────────┘
                          │
                          ▼ JSON response with 201 status
        ┌──────────────────────────────────────┐
        │  Frontend: Show success message      │
        │  - Display ✓ next to filename       │
        │  - Update stats (document count)    │
        │  - Add system message to chat       │
        └──────────────────────────────────────┘
```

## Flujo de Search (Buscar)

```
                    USER INTERACTION
                          │
                          ▼
        ┌──────────────────────────────────────┐
        │  Type query in message input         │
        │  Press ENTER to search               │
        └──────────────────────────────────────┘
                          │
                          ▼
        ┌──────────────────────────────────────┐
        │  JavaScript (frontend/script.js):    │
        │  - Get query text                    │
        │  - Add user message to chat          │
        │  - POST to /api/search               │
        │  - Show loading indicator            │
        └──────────────────────────────────────┘
                          │
                          ▼ HTTP POST (JSON: {query, user_id})
        ┌──────────────────────────────────────┐
        │  Backend: POST /api/search           │
        │  app.py (line ~54)                   │
        └──────────────────────────────────────┘
                          │
                ┌─────────┴─────────┐
                │                   │
                ▼                   ▼
    ┌──────────────────────┐  ┌──────────────────┐
    │ Local Search         │  │ Google Search    │
    │                      │  │                  │
    │ LocalDocumentStore   │  │ GoogleSearchAPI  │
    │ .search_documents()  │  │ .search()        │
    │ local_store.py       │  │ google_search.py │
    │                      │  │                  │
    │ 1. Load docs.json    │  │ 1. Query API     │
    │ 2. For each doc:     │  │ 2. Parse results │
    │    - Search in title │  │ 3. Extract      │
    │    - Search in content   │    snippets     │
    │ 3. If match found:   │  │ 4. Return list   │
    │    - Extract snippet │  │                  │
    │    - Return metadata │  │                  │
    │ 4. Sort by relevance │  │                  │
    │ 5. Limit to 10 docs  │  │                  │
    └──────────────────────┘  └──────────────────┘
                │                   │
                └─────────┬─────────┘
                          │
                          ▼
        ┌──────────────────────────────────────┐
        │  Combine Results                     │
        │  {                                   │
        │    "query": "search term",          │
        │    "local_results": [...],          │
        │    "google_results": [...],         │
        │    "total_results": 15              │
        │  }                                   │
        └──────────────────────────────────────┘
                          │
                          ▼ JSON response with 200 status
        ┌──────────────────────────────────────┐
        │  Frontend: Display Results           │
        │  - Show local results first          │
        │  - Show google results second        │
        │  - Add bot message with results      │
        │  - Format snippets with highlights   │
        └──────────────────────────────────────┘
```

## Almacenamiento de Datos

```
┌────────────────────────────────────────────────────────┐
│            documents_store.json                        │
│         (JSON File Storage)                            │
│                                                        │
│ Location: backend/documents_store.json                │
│ Format: UTF-8 JSON array                             │
│ Encoding: UTF-8 with proper support for español      │
│                                                        │
│ Example structure:                                    │
│ ┌──────────────────────────────────────────────────┐ │
│ │ [                                                │ │
│ │   {                                              │ │
│ │     "id": 1,                                    │ │
│ │     "title": "Documento Importante",            │ │
│ │     "content": "Este es el contenido extraído.."│ │
│ │     "file_path": "documento.pdf",               │ │
│ │     "source_type": "user_upload",               │ │
│ │     "created_at": "2024-01-15T10:30:00",       │ │
│ │     "indexed": true                             │ │
│ │   },                                             │ │
│ │   {                                              │ │
│ │     "id": 2,                                    │ │
│ │     "title": "Otro Archivo",                    │ │
│ │     ...                                          │ │
│ │   }                                              │ │
│ │ ]                                                │ │
│ └──────────────────────────────────────────────────┘ │
│                                                        │
│ Operations:                                           │
│ - load_documents()      → Read from JSON            │
│ - save_documents()      → Write to JSON             │
│ - add_document()        → Append and save           │
│ - search_documents()    → Full-text search          │
│ - delete_document()     → Remove and save           │
│ - get_document_by_id()  → Find specific doc         │
└────────────────────────────────────────────────────────┘
```

## Formatos Soportados

```
┌──────────────────────────────────────────────────────────┐
│  File Format Handling (FileProcessor)                   │
├──────────────────────────────────────────────────────────┤
│                                                          │
│  Texto Plano (text)                                      │
│  ├─ .txt  → read file directly                          │
│  ├─ .md   → read file directly (Markdown)               │
│  ├─ .log  → read file directly (logs)                   │
│  └─ .json → read file (parsed for readability)          │
│                                                          │
│  Documentos (Document)                                   │
│  ├─ .pdf  → PyPDF2 (extract text from 20 pages max)    │
│  ├─ .doc  → python-docx (older Word format)            │
│  └─ .docx → python-docx (modern Word)                  │
│                                                          │
│  Hojas de Cálculo (Spreadsheet)                         │
│  ├─ .xls  → xlrd (older Excel)                         │
│  └─ .xlsx → openpyxl (modern Excel, 100 rows max)      │
│                                                          │
│  Presentaciones (Presentations)                         │
│  ├─ .ppt  → python-pptx (older PowerPoint)             │
│  └─ .pptx → python-pptx (modern PowerPoint)            │
│                                                          │
│  Datos/Código (Data/Code)                               │
│  ├─ .csv  → csv module (parse rows)                    │
│  ├─ .xml  → read as text                               │
│  └─ .html → read as text                               │
│                                                          │
│  Restricciones:                                         │
│  ├─ Max 10MB por archivo                               │
│  ├─ Max 20 páginas para PDF                            │
│  ├─ Max 100 filas para Excel                           │
│  └─ Max 20 diapositivas para PowerPoint                │
│                                                          │
└──────────────────────────────────────────────────────────┘
```

## Estado del Sistema

```
┌──────────────────────────────────────────────────────────┐
│  GET /api/stats                                          │
│                                                          │
│  Response:                                               │
│  {                                                       │
│    "total_documents": 5,      (# uploaded files)        │
│    "google_search_enabled": true,  (API configured)    │
│    "database_available": false     (PostgreSQL not req) │
│  }                                                       │
│                                                          │
│  Note: database_available is always false since we use  │
│  JSON storage (LocalDocumentStore) instead of PostgreSQL│
│                                                          │
└──────────────────────────────────────────────────────────┘
```

---

## Resumen del Flujo General

1. **Usuario sube archivo** → Backend procesa → Guarda en JSON → Stats actualizado
2. **Usuario busca** → Backend busca local JSON + Google → Retorna resultados combinados
3. **Resultados mostrados** → Frontend renderiza en chat interface
4. **Sistema persiste** → Todos los datos guardados en `documents_store.json`

El sistema funciona **sin PostgreSQL** usando almacenamiento local en JSON.
