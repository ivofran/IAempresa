"""
Servicio de respuestas locales
Proporciona respuestas basadas en documentos almacenados localmente
sin depender de APIs externas
"""
import logging
from local_store import LocalDocumentStore

logger = logging.getLogger(__name__)


class LocalResponseService:
    """Genera respuestas basadas en documentos locales"""
    
    def __init__(self):
        self.documents = LocalDocumentStore.load_documents()
        logger.info(f"Servicio de respuestas locales inicializado con {len(self.documents)} documentos")
    
    def search_documents(self, query, limit=3):
        """
        Busca documentos relevantes usando LocalDocumentStore
        
        Args:
            query: Pregunta del usuario
            limit: Número máximo de documentos a retornar
            
        Returns:
            Lista de documentos relevantes con scores
        """
        # Usar el método mejorado de LocalDocumentStore
        results = LocalDocumentStore.search_documents(query, limit=limit)
        
        if not results:
            logger.warning(f"No documentos encontrados para: {query}")
        else:
            logger.info(f"Búsqueda exitosa: {len(results)} documentos, score máximo: {results[0]['score']}")
        
        return results
    
    def generate_response(self, question, context=None):
        """
        Genera una respuesta basada en documentos locales
        
        Args:
            question: Pregunta del usuario
            context: Contexto adicional
            
        Returns:
            dict con 'success', 'response', 'source_docs'
        """
        try:
            # Buscar documentos relevantes usando LocalDocumentStore
            relevant_docs = self.search_documents(question)
            
            if not relevant_docs:
                return {
                    'success': True,
                    'response': self._get_default_response(question),
                    'source_docs': [],
                    'source': 'local_default'
                }
            
            # Construir respuesta basada en documentos
            response = self._build_response(question, relevant_docs)
            
            return {
                'success': True,
                'response': response,
                'source_docs': [
                    {
                        'title': doc['title'],
                        'snippet': doc.get('snippet', doc.get('content', '')[:200]),
                        'score': doc.get('score', 0)
                    }
                    for doc in relevant_docs
                ],
                'source': 'local_documents'
            }
            
        except Exception as e:
            logger.error(f"Error generando respuesta local: {str(e)}")
            return {
                'success': False,
                'error': f'Error al generar respuesta: {str(e)}'
            }
    
    def _build_response(self, question, docs):
        """Construye una respuesta conversacional a partir de documentos"""
        if not docs:
            return self._get_default_response(question)
        
        # Usar contenido del primer (más relevante) documento
        primary_doc = docs[0]
        snippet = primary_doc.get('snippet', primary_doc.get('content', ''))
        
        # IMPORTANTE: Responder de forma conversacional, NUNCA como motor de búsqueda
        # Solo devolver el contenido del documento de forma natural
        # Sin mencionar: relevancia, scores, títulos técnicos, documentos relacionados
        
        if snippet:
            # Devolver contenido limpio sin metadatos
            return snippet
        else:
            return self._get_default_response(question)
    
    def _get_default_response(self, question):
        """Respuesta por defecto cuando no hay documentos"""
        responses = {
            'hola': 'Hola! Soy Exanet, tu asistente de búsqueda local. Puedo ayudarte a encontrar información en nuestros documentos almacenados.',
            'quién': 'Soy Exanet, un sistema de búsqueda e información local para empresas. Estoy aquí para ayudarte a encontrar datos en nuestros documentos.',
            'ayuda': 'Puedo ayudarte a:\n- Buscar información en documentos\n- Responder preguntas sobre documentos\n- Encontrar información específica\n\n¿Qué buscas?',
        }
        
        # Buscar respuesta coincidente
        question_lower = question.lower()
        for key, response in responses.items():
            if key in question_lower:
                return response
        
        # Respuesta genérica
        return f"Lamentablemente, no tengo documentos que contengan información sobre '{question}'. ¿Podrías formular tu pregunta de otra manera o cargar documentos relevantes?"
    
    def reload_documents(self):
        """Recarga los documentos desde el almacén"""
        self.documents = LocalDocumentStore.load_documents()
        logger.info(f"Documentos recargados: {len(self.documents)} disponibles")


# Instancia global
local_service = None


def get_local_response_service():
    """Obtiene o crea instancia del servicio de respuestas locales"""
    global local_service
    if local_service is None:
        local_service = LocalResponseService()
    return local_service
