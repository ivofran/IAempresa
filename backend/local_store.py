import json
import os
import logging
from datetime import datetime
from pathlib import Path

logger = logging.getLogger(__name__)

class LocalDocumentStore:
    """Store documents locally in JSON when PostgreSQL is not available"""
    
    # Store in backend directory
    STORE_DIR = os.path.dirname(os.path.abspath(__file__))
    STORE_FILE = os.path.join(STORE_DIR, 'documents_store.json')
    
    @staticmethod
    def load_documents():
        """Load all documents from local store"""
        try:
            if not os.path.exists(LocalDocumentStore.STORE_FILE):
                logger.info(f"Document store not found at {LocalDocumentStore.STORE_FILE}, creating new")
                return []
            
            with open(LocalDocumentStore.STORE_FILE, 'r', encoding='utf-8') as f:
                docs = json.load(f)
                logger.debug(f"Loaded {len(docs)} documents from store")
                return docs
        except json.JSONDecodeError as e:
            logger.error(f"Invalid JSON in document store: {e}")
            return []
        except Exception as e:
            logger.error(f"Error loading documents: {e}")
            return []
    
    @staticmethod
    def save_documents(documents):
        """Save documents to local store"""
        try:
            # Ensure directory exists
            os.makedirs(os.path.dirname(LocalDocumentStore.STORE_FILE), exist_ok=True)
            
            with open(LocalDocumentStore.STORE_FILE, 'w', encoding='utf-8') as f:
                json.dump(documents, f, ensure_ascii=False, indent=2)
            
            logger.info(f"Saved {len(documents)} documents to {LocalDocumentStore.STORE_FILE}")
            return True
        except Exception as e:
            logger.error(f"Error saving documents: {e}")
            return False
    
    @staticmethod
    def add_document(title, content, file_path, source_type='user_upload'):
        """Add a new document to the store"""
        documents = LocalDocumentStore.load_documents()
        
        # Create document object
        doc = {
            'id': len(documents) + 1,
            'title': title,
            'content': content,
            'file_path': file_path,
            'source_type': source_type,
            'created_at': datetime.utcnow().isoformat(),
            'indexed': True
        }
        
        documents.append(doc)
        
        if LocalDocumentStore.save_documents(documents):
            return doc
        return None
    
    @staticmethod
    def search_documents(query, limit=10):
        """
        Search documents by query with intelligent regex and scoring system.
        
        Mejoras:
        - Regex que respeta IPs (192.168.1.1), MACs (AA:BB:CC:DD:EE:FF), rutas
        - Sistema de puntuación: título=10 puntos, contenido=5 puntos
        - Filtra palabras comunes pero respeta números
        - Devuelve snippets alrededor de coincidencias
        - Ordena por relevancia
        """
        import re
        
        documents = LocalDocumentStore.load_documents()
        query_lower = query.lower()
        
        # Regex mejorado que respeta:
        # - Direcciones IP (192.168.1.1)
        # - MAC Addresses (AA:BB:CC:DD:EE:FF)
        # - Rutas de archivo (C:\ruta\archivo)
        # - Palabras con números (IPv4, TCP/IP, etc)
        token_pattern = r'(?:[0-9]{1,3}\.[0-9]{1,3}\.[0-9]{1,3}\.[0-9]{1,3}|[0-9A-Fa-f]{2}(?::[0-9A-Fa-f]{2}){5}|[A-Za-z0-9._/\-\\]+|[0-9]+)'
        query_words = re.findall(token_pattern, query_lower)
        
        # Palabras comunes a ignorar (pero NUNCA ignorar números o tokens con dígitos)
        stop_words = {'el', 'la', 'de', 'y', 'o', 'a', 'en', 'por', 'para', 'con', 'sin', 
                      'que', 'es', 'un', 'una', 'los', 'las', 'del', 'al', 'como', 'o',
                      'es', 'es', 'son', 'está', 'están', 'hacer', 'hacer', 'hago'}
        
        # Filtrar stop words, pero NUNCA ignorar tokens que contengan dígitos
        significant_words = [w for w in query_words 
                            if (w not in stop_words and len(w) > 2) or any(c.isdigit() for c in w)]
        
        # Si solo quedan stop words, usar todos los query_words
        if not significant_words:
            significant_words = query_words
        
        results = []
        
        for doc in documents:
            doc_title = doc.get('title', '').lower()
            doc_content = doc.get('content', '').lower()
            combined = doc_title + ' ' + doc_content
            
            total_score = 0
            match_positions = []  # Para extraer snippets después
            
            # Calcular puntuación para cada palabra significativa
            for word in significant_words:
                # Buscar en título (10 puntos)
                if word in doc_title:
                    total_score += 10
                    title_idx = doc_title.find(word)
                    if title_idx != -1:
                        match_positions.append(('title', title_idx, word))
                
                # Buscar en contenido (5 puntos)
                if word in doc_content:
                    total_score += 5
                    # Encontrar todas las ocurrencias
                    start = 0
                    while True:
                        idx = doc_content.find(word, start)
                        if idx == -1:
                            break
                        match_positions.append(('content', idx, word))
                        start = idx + 1
            
            # Solo incluir si hay coincidencias
            if total_score > 0:
                # Extraer snippet alrededor de la primera coincidencia
                snippet = LocalDocumentStore._extract_snippet(doc['content'], match_positions)
                
                results.append({
                    'id': doc['id'],
                    'title': doc['title'],
                    'snippet': snippet,
                    'source_type': doc.get('source_type', 'unknown'),
                    'created_at': doc.get('created_at', ''),
                    'score': total_score,
                    'match_count': len(significant_words)
                })
        
        # Ordenar por puntuación (descendente)
        results.sort(key=lambda x: (-x['score'], -x['match_count']))
        
        logger.info(f"Búsqueda '{query}': encontrados {len(results)} documentos, "
                   f"palabras significativas: {significant_words}")
        
        return results[:limit]
    
    @staticmethod
    def _extract_snippet(content, match_positions, context_chars=100):
        """
        Extrae un snippet de texto alrededor de una coincidencia.
        
        Args:
            content: Contenido completo del documento
            match_positions: Lista de (tipo, índice, palabra) de coincidencias
            context_chars: Caracteres de contexto antes y después
            
        Returns:
            String con el snippet
        """
        if not match_positions or not content:
            return content[:250] + ('...' if len(content) > 250 else '')
        
        # Usar la primera coincidencia
        _, first_match_idx, first_word = match_positions[0]
        
        # Calcular inicio y fin del snippet
        start = max(0, first_match_idx - context_chars)
        end = min(len(content), first_match_idx + len(first_word) + context_chars)
        
        snippet = content[start:end]
        
        # Agregar puntos suspensivos si no es el inicio/fin
        if start > 0:
            snippet = '...' + snippet
        if end < len(content):
            snippet = snippet + '...'
        
        return snippet
    
    @staticmethod
    def get_all_documents(limit=20, offset=0):
        """Get all documents with pagination"""
        documents = LocalDocumentStore.load_documents()
        return documents[offset:offset+limit]
    
    @staticmethod
    def get_document_count():
        """Get total count of documents"""
        documents = LocalDocumentStore.load_documents()
        return len(documents)
    
    @staticmethod
    def get_document_by_id(doc_id):
        """Get a specific document"""
        documents = LocalDocumentStore.load_documents()
        for doc in documents:
            if doc['id'] == doc_id:
                return doc
        return None
    
    @staticmethod
    def delete_document(doc_id):
        """Delete a document"""
        documents = LocalDocumentStore.load_documents()
        documents = [doc for doc in documents if doc['id'] != doc_id]
        return LocalDocumentStore.save_documents(documents)
