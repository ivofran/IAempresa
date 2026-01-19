from flask import Flask, request, jsonify, send_file
from flask_cors import CORS
import logging
import os
from config import config
from models import db
from google_search import GoogleSearchService
from database_service import DatabaseService
from file_processor import FileProcessor
from local_store import LocalDocumentStore
from gemini_service import get_gemini_service
from excel_search import ExcelSearchService
from rag_processor import RAGProcessor, generate_answer  # ✅ RAG Pipeline
from image_routes import image_routes  # ✅ Habilitado para permitir subida de imágenes

# Setup logging
logging.basicConfig(level=logging.INFO)
logger = logging.getLogger(__name__)

# Global flag for database availability
db_available = False

def create_app(env='development'):
    """Create and configure Flask application"""
    app = Flask(__name__)
    
    # Load configuration
    app.config.from_object(config[env])
    
    # Configure max file upload size (50MB)
    app.config['MAX_CONTENT_LENGTH'] = 50 * 1024 * 1024
    
    # Initialize database
    db.init_app(app)
    
    # Enable CORS
    CORS(app, resources={r"/api/*": {"origins": "*"}})
    
    # Initialize Google Search Service
    try:
        google_service = GoogleSearchService(
            api_key=app.config.get('GOOGLE_API_KEY'),
            search_engine_id=app.config.get('GOOGLE_SEARCH_ENGINE_ID')
        )
    except Exception as e:
        logger.warning(f"Google Search Service initialization failed: {str(e)}")
        google_service = None
    
    with app.app_context():
        global db_available
        try:
            # Try to create tables, but don't fail if DB is unavailable
            db.create_all()
            db_available = True
            logger.info("Database initialized successfully")
        except Exception as e:
            db_available = False
            logger.warning(f"Database initialization failed: {str(e)}. Continuing without database...")
    
    # ==================== API Routes ====================
    
    @app.route('/api/health', methods=['GET'])
    def health():
        """Health check endpoint"""
        return jsonify({
            'status': 'ok',
            'environment': app.config['FLASK_ENV']
        }), 200
    
    @app.route('/api/logo', methods=['GET'])
    def get_logo():
        """Serve Exanet logo"""
        logo_path = os.path.join(os.path.dirname(__file__), '..', 'frontend', 'img', 'exanet-logo.svg')
        logo_path = os.path.abspath(logo_path)
        if not os.path.exists(logo_path):
            return jsonify({'error': 'Logo not found'}), 404
        return send_file(logo_path, mimetype='image/svg+xml')
    
    @app.route('/api/search', methods=['POST'])
    def search():
        """
        Unified search endpoint combining local documents and Google Search
        Expected JSON: {"query": "search term", "user_id": "optional_user_id"}
        """
        try:
            data = request.get_json()
            query = data.get('query', '').strip()
            user_id = data.get('user_id', 'anonymous')
            
            if not query:
                return jsonify({'error': 'Query cannot be empty'}), 400
            
            # Search in local documents (from uploaded files)
            local_results = LocalDocumentStore.search_documents(query, limit=10)
            
            # Google search if service is available
            google_results = []
            if google_service and google_service.api_key:
                try:
                    google_results = google_service.search(query, num_results=10) or []
                except Exception as e:
                    logger.warning(f"Google search failed: {str(e)}")
            
            # Log search to history (if DB available)
            total_results = len(google_results) + len(local_results)
            if db_available:
                try:
                    DatabaseService.add_search_history(user_id, query, total_results)
                except:
                    pass
            
            response = {
                'query': query,
                'local_results': local_results,
                'google_results': google_results,
                'total_results': total_results,
                'user_id': user_id
            }
            
            return jsonify(response), 200
            
        except Exception as e:
            logger.error(f"Search error: {str(e)}")
            return jsonify({'error': str(e)}), 500
    
    @app.route('/api/upload', methods=['POST'])
    def upload_file():
        """Upload and process file for training"""
        try:
            if 'file' not in request.files:
                return jsonify({'error': 'No file provided'}), 400
            
            file = request.files['file']
            if file.filename == '':
                return jsonify({'error': 'No file selected'}), 400
            
            # Check file type
            if not FileProcessor.allowed_file(file.filename):
                return jsonify({
                    'error': f'File type not allowed. Allowed types: {", ".join(FileProcessor.ALLOWED_EXTENSIONS)}'
                }), 400
            
            # Create uploads directory if it doesn't exist
            uploads_dir = os.path.join(os.path.dirname(__file__), 'uploads')
            os.makedirs(uploads_dir, exist_ok=True)
            
            # Save file to uploads directory
            safe_filename = os.path.basename(file.filename)
            file_save_path = os.path.join(uploads_dir, safe_filename)
            file.save(file_save_path)
            logger.info(f"File saved to: {file_save_path}")
            
            # Process file
            success, content, title, error = FileProcessor.process_file(file)
            
            if not success:
                logger.error(f"File processing error: {error}")
                return jsonify({'error': error}), 400
            
            # Save to local storage (works without PostgreSQL)
            try:
                document = LocalDocumentStore.add_document(
                    title=title,
                    content=content,
                    file_path=file_save_path,  # Store the full path for download
                    source_type='user_upload'
                )
                
                if document:
                    logger.info(f"File saved successfully: {title}")
                    return jsonify({
                        'success': True,
                        'title': title,
                        'document_id': document['id'],
                        'content_length': len(content),
                        'message': f' Archivo "{title}" cargado e indexado exitosamente'
                    }), 201
                else:
                    logger.error("Failed to save document to local store")
                    return jsonify({'error': 'Failed to save document'}), 500
            except Exception as db_error:
                logger.error(f"Storage save failed: {str(db_error)}")
                return jsonify({'error': f'Error saving file: {str(db_error)}'}), 500
        
        except Exception as e:
            logger.error(f"Upload error: {str(e)}")
            return jsonify({'error': f'Upload failed: {str(e)}'}), 500
    
    @app.route('/api/documents', methods=['GET'])
    def get_documents():
        """Get all documents with pagination"""
        try:
            limit = request.args.get('limit', 20, type=int)
            offset = request.args.get('offset', 0, type=int)
            
            # Use local store instead of database
            documents = LocalDocumentStore.get_all_documents(limit=limit, offset=offset)
            count = LocalDocumentStore.get_document_count()
            
            return jsonify({
                'documents': documents,
                'total': count,
                'limit': limit,
                'offset': offset
            }), 200
            
        except Exception as e:
            logger.error(f"Error getting documents: {str(e)}")
            return jsonify({'error': str(e)}), 500
    
    @app.route('/api/documents', methods=['POST'])
    def add_document():
        """Add a new document to the local store"""
        try:
            data = request.get_json()
            title = data.get('title', '').strip()
            content = data.get('content', '').strip()
            file_path = data.get('file_path')
            source_type = data.get('source_type', 'web')
            
            if not title or not content:
                return jsonify({'error': 'Title and content are required'}), 400
            
            document = LocalDocumentStore.add_document(
                title=title,
                content=content,
                file_path=file_path,
                source_type=source_type
            )
            
            if document:
                return jsonify(document), 201
            else:
                return jsonify({'error': 'Failed to add document'}), 500
                
        except Exception as e:
            logger.error(f"Error adding document: {str(e)}")
            return jsonify({'error': str(e)}), 500
    
    @app.route('/api/documents/<int:document_id>', methods=['GET'])
    def get_document(document_id):
        """Get a specific document"""
        try:
            document = LocalDocumentStore.get_document_by_id(document_id)
            if document:
                return jsonify(document), 200
            else:
                return jsonify({'error': 'Document not found'}), 404
        except Exception as e:
            logger.error(f"Error getting document: {str(e)}")
            return jsonify({'error': str(e)}), 500
    
    @app.route('/api/documents/<int:document_id>', methods=['DELETE'])
    def delete_document(document_id):
        """Delete a document"""
        try:
            if LocalDocumentStore.delete_document(document_id):
                return jsonify({'message': 'Document deleted successfully'}), 200
            else:
                return jsonify({'error': 'Document not found'}), 404
        except Exception as e:
            logger.error(f"Error deleting document: {str(e)}")
            return jsonify({'error': str(e)}), 500
    
    @app.route('/api/search-history/<user_id>', methods=['GET'])
    def get_history(user_id):
        """Get search history for a user (requires database)"""
        try:
            # This endpoint requires PostgreSQL for search history
            # For now, we'll return an empty history
            return jsonify({
                'history': [],
                'message': 'Search history not available without database'
            }), 200
        except Exception as e:
            logger.error(f"Error getting history: {str(e)}")
            return jsonify({'error': str(e)}), 500
    
    @app.route('/api/stats', methods=['GET'])
    def get_stats():
        """Get system statistics"""
        try:
            total_documents = LocalDocumentStore.get_document_count()
            return jsonify({
                'total_documents': total_documents,
                'google_search_enabled': bool(google_service and google_service.api_key),
                'database_available': db_available
            }), 200
        except Exception as e:
            logger.error(f"Error getting stats: {str(e)}")
            return jsonify({'error': str(e)}), 500
    
    @app.route('/api/documents/<int:document_id>/download', methods=['GET'])
    def download_document(document_id):
        """Download a document file"""
        try:
            document = LocalDocumentStore.get_document_by_id(document_id)
            if not document:
                return jsonify({'error': 'Document not found'}), 404
            
            file_path = document.get('file_path')
            if not file_path:
                return jsonify({'error': 'No file associated with this document'}), 400
            
            # Check if file exists (try absolute path first, then relative)
            if not os.path.exists(file_path):
                # Try relative to uploads directory
                uploads_dir = os.path.join(os.path.dirname(__file__), 'uploads')
                alt_path = os.path.join(uploads_dir, os.path.basename(file_path))
                if os.path.exists(alt_path):
                    file_path = alt_path
                else:
                    logger.warning(f"File not found: {file_path} (document_id: {document_id})")
                    return jsonify({'error': f'File not found: {file_path}'}), 404
            
            # Send file
            from flask import send_file
            return send_file(
                file_path,
                as_attachment=True,
                download_name=os.path.basename(file_path)
            )
            
        except Exception as e:
            logger.error(f"Error downloading document: {str(e)}")
            return jsonify({'error': str(e)}), 500
    
    @app.route('/api/chat', methods=['POST'])
    def chat():
        """
          RAG CHAT ENDPOINT - ARQUITECTURA CORRECTA
        
        FLUJO:
        1. Recuperar documentos relevantes (búsqueda)
        2. Usar docs SOLO como contexto interno para LLM
        3. LLM genera respuesta natural
        4. Post-procesar para limpiar metadata
        5. Devolver SOLO: {answer, documents}
        
        NUNCA devuelve al frontend:
        - Scores, relevancia, puntos
        - Metadata técnica
        - Referencias a documentos en la respuesta
        
        EL USUARIO SOLO VE:
        - Una respuesta conversacional natural
        - Un panel separado "Documentos disponibles" para descargar
        """
        try:
            data = request.get_json()
            question = data.get('question', '').strip()
            document_ids = data.get('document_ids', [])
            user_id = data.get('user_id', 'anonymous')
            
            if not question:
                return jsonify({'error': 'Question is required'}), 400
            
            # ========================================
            # PASO 1: RECUPERAR DOCUMENTOS RELEVANTES
            # ========================================
            retrieved_documents = []
            
            # Si se especifican documentos, usar esos
            if document_ids and isinstance(document_ids, list):
                for doc_id in document_ids:
                    try:
                        doc = LocalDocumentStore.get_document_by_id(doc_id)
                        if doc:
                            retrieved_documents.append(doc)
                    except Exception as e:
                        logger.warning(f" Error loading doc {doc_id}: {e}")
            
            # Si no hay documentos específicos, buscar automáticamente
            if not retrieved_documents:
                try:
                    search_results = LocalDocumentStore.search_documents(question, limit=3)
                    if search_results:
                        for result in search_results:
                            doc_id = result.get('id')
                            if doc_id:
                                doc = LocalDocumentStore.get_document_by_id(doc_id)
                                if doc:
                                    retrieved_documents.append(doc)
                except Exception as e:
                    logger.warning(f" Error searching documents: {e}")
            
            # ========================================
            # PASO 2: GENERAR RESPUESTA CON RAG
            # ========================================
            # Esta función maneja TODO el pipeline:
            # - Construir contexto interno
            # - Llamar al LLM
            # - Limpiar respuesta (post-procesamiento)
            # - Validar que no tiene metadata
            # - Extraer documentos para descarga
            
            gemini_service = get_gemini_service()
            rag_result = generate_answer(question, retrieved_documents, gemini_service)
            
            if not rag_result.get('success'):
                return jsonify({
                    'error': rag_result.get('error', 'Error generating answer'),
                    'message': 'Please configure GEMINI_API_KEY'
                }), 503
            
            # ========================================
            # PASO 3: DEVOLVER RESPUESTA LIMPIA
            # ========================================
            # IMPORTANTE: Devolver SOLO answer (string) + documents (lista para descargar)
            # Sin metadata, scores, o referencias a búsqueda
            
            return jsonify({
                'success': True,
                'answer': rag_result['answer'],  # Respuesta conversacional limpia
                'documents': rag_result['documents'],  #  Documentos para descargar
                'source': 'ai'
            }), 200
                
        except Exception as e:
            logger.error(f"❌ Chat error: {str(e)}")
            return jsonify({'error': f'Chat failed: {str(e)}'}), 500
    
    @app.route('/api/excel/search', methods=['POST'])
    def search_excel():
        """Search within Excel files"""
        try:
            data = request.get_json()
            search_term = data.get('search_term', '').strip()
            document_id = data.get('document_id')
            sheet_name = data.get('sheet_name')
            
            if not search_term:
                return jsonify({'error': 'Search term is required'}), 400
            
            if not document_id:
                return jsonify({'error': 'Document ID is required'}), 400
            
            # Get document file path
            document = LocalDocumentStore.get_document_by_id(document_id)
            if not document:
                return jsonify({'error': 'Document not found'}), 404
            
            file_path = document.get('file_path')
            if not file_path or not os.path.exists(file_path):
                return jsonify({'error': 'File not found on server'}), 404
            
            # Search in Excel
            results = ExcelSearchService.search_in_excel(file_path, search_term, sheet_name)
            
            if not results:
                return jsonify({
                    'success': True,
                    'results': [],
                    'message': f'No results found for "{search_term}"'
                }), 200
            
            return jsonify({
                'success': True,
                'search_term': search_term,
                'results': results,
                'total_results': len(results)
            }), 200
            
        except Exception as e:
            logger.error(f"Excel search error: {str(e)}")
            return jsonify({'error': f'Search failed: {str(e)}'}), 500
    
    @app.route('/api/excel/<int:document_id>/structure', methods=['GET'])
    def get_excel_structure(document_id):
        """Get Excel file structure (sheets, rows, columns)"""
        try:
            # Get document
            document = LocalDocumentStore.get_document_by_id(document_id)
            if not document:
                return jsonify({'error': 'Document not found'}), 404
            
            file_path = document.get('file_path')
            if not file_path or not os.path.exists(file_path):
                return jsonify({'error': 'File not found on server'}), 404
            
            # Extract structure
            structure = ExcelSearchService.extract_excel_structure(file_path)
            
            if not structure:
                return jsonify({'error': 'Could not read Excel file'}), 400
            
            return jsonify({
                'success': True,
                'document_id': document_id,
                'title': document.get('title'),
                'structure': structure
            }), 200
            
        except Exception as e:
            logger.error(f"Get Excel structure error: {str(e)}")
            return jsonify({'error': f'Failed to get structure: {str(e)}'}), 500
    
    @app.route('/api/excel/<int:document_id>/row/<int:row_num>', methods=['GET'])
    def get_excel_row(document_id, row_num):
        """Get specific row from Excel"""
        try:
            sheet_name = request.args.get('sheet', None)
            
            # Get document
            document = LocalDocumentStore.get_document_by_id(document_id)
            if not document:
                return jsonify({'error': 'Document not found'}), 404
            
            file_path = document.get('file_path')
            if not file_path or not os.path.exists(file_path):
                return jsonify({'error': 'File not found on server'}), 404
            
            if not sheet_name:
                return jsonify({'error': 'Sheet name is required'}), 400
            
            # Get row data
            row_data = ExcelSearchService.get_row(file_path, sheet_name, row_num)
            
            if not row_data:
                return jsonify({'error': f'Row {row_num} not found or empty'}), 404
            
            return jsonify({
                'success': True,
                'sheet': sheet_name,
                'row': row_num,
                'data': row_data
            }), 200
            
        except Exception as e:
            logger.error(f"Get Excel row error: {str(e)}")
            return jsonify({'error': f'Failed to get row: {str(e)}'}), 500
    
    @app.route('/api/excel/<int:document_id>/column/<col_letter>', methods=['GET'])
    def get_excel_column(document_id, col_letter):
        """Get specific column from Excel"""
        try:
            sheet_name = request.args.get('sheet', None)
            
            # Get document
            document = LocalDocumentStore.get_document_by_id(document_id)
            if not document:
                return jsonify({'error': 'Document not found'}), 404
            
            file_path = document.get('file_path')
            if not file_path or not os.path.exists(file_path):
                return jsonify({'error': 'File not found on server'}), 404
            
            if not sheet_name:
                return jsonify({'error': 'Sheet name is required'}), 400
            
            # Get column data
            col_data = ExcelSearchService.get_column(file_path, sheet_name, col_letter.upper())
            
            if not col_data:
                return jsonify({'error': f'Column {col_letter} not found or empty'}), 404
            
            return jsonify({
                'success': True,
                'sheet': sheet_name,
                'column': col_letter.upper(),
                'data': col_data
            }), 200
            
        except Exception as e:
            logger.error(f"Get Excel column error: {str(e)}")
            return jsonify({'error': f'Failed to get column: {str(e)}'}), 500
    
    app.register_blueprint(image_routes)  # ✅ Habilitado para permitir subida de imágenes
    
    return app

if __name__ == '__main__':
    app = create_app(os.getenv('FLASK_ENV', 'development'))
    app.run(
        host=app.config['SERVER_HOST'],
        port=app.config['SERVER_PORT'],
        debug=False  # Desactivar debug mode para evitar reinicio
    )
