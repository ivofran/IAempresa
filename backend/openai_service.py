"""
OpenAI Integration Service
Handles AI-powered responses to user questions
"""
import os
import logging
from openai import OpenAI

logger = logging.getLogger(__name__)


class OpenAIService:
    """Service for handling OpenAI API requests"""
    
    def __init__(self):
        self.api_key = os.getenv('OPENAI_API_KEY')
        self.model = os.getenv('OPENAI_MODEL', 'gpt-3.5-turbo')
        self.client = None
        
        if self.api_key:
            try:
                self.client = OpenAI(api_key=self.api_key)
                logger.info("✅ OpenAI service initialized")
            except Exception as e:
                logger.error(f"Failed to initialize OpenAI: {e}")
        else:
            logger.warning(" OPENAI_API_KEY not set. AI responses will not be available")
    
    def is_available(self):
        """Check if OpenAI service is available"""
        return self.client is not None
    
    def ask(self, question, context=None):
        """
        Ask OpenAI a question and get a response
        
        Args:
            question: The user's question
            context: Optional context from local documents
            
        Returns:
            dict with 'success', 'response', and optionally 'error'
        """
        if not self.is_available():
            return {
                'success': False,
                'error': 'OpenAI API not configured. Please set OPENAI_API_KEY environment variable.'
            }
        
        try:
            # Build system message
            system_message = "Eres un asistente útil que responde preguntas en español. Proporciona respuestas claras, concisas y precisas."
            
            if context:
                system_message += f"\n\nContexto de documentos locales:\n{context}\n\nUsa este contexto para responder si es relevante."
            
            # Call OpenAI
            response = self.client.chat.completions.create(
                model=self.model,
                messages=[
                    {
                        "role": "system",
                        "content": system_message
                    },
                    {
                        "role": "user",
                        "content": question
                    }
                ],
                temperature=0.7,
                max_tokens=1000 
            )
            
            answer = response.choices[0].message.content
            
            return {
                'success': True,
                'response': answer,
                'model': self.model
            }
            
        except Exception as e:
            logger.error(f"OpenAI API error: {str(e)}")
            return {
                'success': False,
                'error': f'Error al consultar OpenAI: {str(e)}'
            }


# Create global instance
openai_service = None

def get_openai_service():
    """Get or create OpenAI service instance"""
    global openai_service
    if openai_service is None:
        openai_service = OpenAIService()
    return openai_service
