"""
RAG Pipeline Processor

Responsable de:
1. Procesar documentos como CONTEXTO INTERNO para el LLM
2. Generar respuestas limpias sin metadata
3. Post-procesar respuestas para eliminar artefactos (relevancia, puntos, etc)
4. Separar answer de documents metadata

FLUJO CORRECTO:
documents (retrieved) -> concatenar como contexto -> LLM -> procesar respuesta -> 
answer (limpio) + documents (para descarga)
"""

import logging
import re

logger = logging.getLogger(__name__)


class RAGProcessor:
    """Procesador para el pipeline RAG completo"""
    
    @staticmethod
    def build_context(documents: list) -> str:
        """
        Construir contexto INTERNO para el LLM a partir de documentos
        
        IMPORTANTE: Este contexto es SOLO para el LLM, NUNCA se muestra al usuario
        
        Args:
            documents: Lista de documentos con id, title, content
            
        Returns:
            str: Contexto formateado para el prompt del LLM
        """
        if not documents:
            return None
        
        context_parts = []
        for doc in documents:
            title = doc.get('title', 'Documento')
            content = doc.get('content', '')[:1500]  # Limitar para tokens
            
            # Formato PURO para contexto - sin metadata, sin formato visual
            context_parts.append(f"[Documento: {title}]\n{content}")
        
        return "\n\n".join(context_parts)
    
    @staticmethod
    def clean_response(response_text: str) -> str:
        """
        Post-procesar respuesta del LLM para eliminar artefactos
        
        ELIMINA:
        - Patrones "Relevancia: X puntos"
        - Palabras clave: "documentos relacionados", "según el documento"
        - Markdown innecesario
        - Formatos técnicos de búsqueda
        
        Args:
            response_text: Texto crudo del LLM
            
        Returns:
            str: Texto limpio, conversacional
        """
        if not response_text:
            return ""
        
        text = response_text.strip()
        
        # REGLA 1: Eliminar patrones de relevancia
        # ❌ "**Relevancia: 15 puntos**"
        # ❌ "Relevancia: 15 puntos"
        text = re.sub(r'\*?\*?Relevancia:\s*\d+\s*puntos\*?\*?', '', text, flags=re.IGNORECASE)
        
        # REGLA 2: Eliminar secciones "Documentos relacionados"
        # ❌ "**Documentos relacionados:**"
        text = re.sub(
            r'\n?\*?\*?Documentos\s+relacionados:\*?\*?\n*(?:[-•]\s*.*\n)*',
            '',
            text,
            flags=re.IGNORECASE
        )
        
        # REGLA 3: Eliminar "Según el documento"
        # ❌ "Según el documento X:"
        text = re.sub(r'Según\s+el\s+documento[^:]*:\s*', '', text, flags=re.IGNORECASE)
        
        # REGLA 4: Eliminar menciones de PDFs/archivos
        # ❌ "El PDF dice que"
        # ❌ "El archivo menciona"
        text = re.sub(r'El\s+(PDF|archivo|documento).*?(?:dice|menciona|indica)\s+que\s*', '', text, flags=re.IGNORECASE)
        
        # REGLA 5: Eliminar markdown excesivo para enlaces internos
        # ❌ "**[Título] (Score: 15)**"
        text = re.sub(r'\*?\*?\[.*?\]\s*\(.*?Score.*?\)\*?\*?', '', text)
        
        # REGLA 6: Limpiar múltiples espacios
        text = re.sub(r'\n\s*\n\s*\n+', '\n\n', text)
        
        # REGLA 7: Limpiar referencias técnicas
        # ❌ "document_id: 123"
        # ❌ "file_path: /..."
        text = re.sub(r'(document_id|file_path|doc_id):\s*[^\n]+\n?', '', text)
        
        # REGLA 8: Eliminar asteriscos de formatos técnicos incompletos
        # Si quedan asteriscos desparejados después de limpiar
        text = re.sub(r'^\*+\s+', '', text, flags=re.MULTILINE)
        text = re.sub(r'\s+\*+$', '', text, flags=re.MULTILINE)
        
        return text.strip()
    
    @staticmethod
    def extract_documents_metadata(documents: list) -> list:
        """
        Extraer solo metadata PARA DESCARGA del documento
        
        NUNCA se incluye en la respuesta conversacional
        
        Returns:
            Lista de: {id, name, download_url}
        """
        if not documents:
            return []
        
        result = []
        for doc in documents:
            result.append({
                'id': doc.get('id'),
                'name': doc.get('title', 'Documento'),
                'download_url': f'/api/documents/{doc.get("id")}/download'
            })
        
        return result
    
    @staticmethod
    def validate_response(answer: str) -> bool:
        """
        Validar que la respuesta no contiene artefactos de búsqueda
        
        Retorna False si encuentra:
        - "Relevancia"
        - "Documentos relacionados"
        - "Según el documento"
        - "El PDF"
        - Patrones de puntuación
        """
        forbidden_patterns = [
            r'Relevancia',
            r'Documentos\s+relacionados',
            r'Según\s+el\s+documento',
            r'El\s+PDF',
            r'puntos\)',
            r'\*\*\[',  # Markdown técnico
        ]
        
        for pattern in forbidden_patterns:
            if re.search(pattern, answer, re.IGNORECASE):
                logger.warning(f"⚠️ Respuesta contiene patrón prohibido: {pattern}")
                return False
        
        return True


def generate_answer(question: str, retrieved_docs: list, ai_service) -> dict:
    """
    FUNCIÓN PRINCIPAL DEL RAG
    
    Toma:
    - question: Pregunta del usuario
    - retrieved_docs: Documentos encontrados por búsqueda
    - ai_service: Servicio de IA (Gemini)
    
    Devuelve:
    {
        "answer": "respuesta limpia sin metadata",
        "documents": [
            {"id": "...", "name": "...", "download_url": "..."}
        ]
    }
    
    NUNCA devuelve:
    - scores
    - relevancia
    - metadata técnica
    - referencias a documentos
    """
    try:
        # PASO 1: Construir contexto INTERNO
        # Este contexto es SOLO para el LLM, NUNCA va al usuario
        context = RAGProcessor.build_context(retrieved_docs)
        
        # PASO 2: Llamar al LLM con contexto
        result = ai_service.ask(question, context=context)
        
        if not result.get('success'):
            return {
                'success': False,
                'error': result.get('error', 'Error desconocido')
            }
        
        # PASO 3: Extraer respuesta cruda del LLM
        raw_answer = result.get('response', '').strip()
        
        # PASO 4: LIMPIAR la respuesta (post-procesamiento)
        clean_answer = RAGProcessor.clean_response(raw_answer)
        
        # PASO 5: VALIDAR que no tiene artefactos
        if not RAGProcessor.validate_response(clean_answer):
            logger.warning("⚠️ Respuesta falló validación - contiene metadata de búsqueda")
            # No fallar, solo advertir. La respuesta sigue siendo útil.
        
        # PASO 6: Extraer metadata de documentos SOLO para descarga
        documents_metadata = RAGProcessor.extract_documents_metadata(retrieved_docs)
        
        # PASO 7: Devolver respuesta limpia + documentos para descarga
        return {
            'success': True,
            'answer': clean_answer,  # ✅ SOLO respuesta conversacional
            'documents': documents_metadata,  # ✅ SOLO para descargar
            'source': 'ai'
        }
        
    except Exception as e:
        logger.error(f"❌ Error en RAG pipeline: {str(e)}")
        return {
            'success': False,
            'error': f'Error procesando respuesta: {str(e)}'
        }
