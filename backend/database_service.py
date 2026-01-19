import logging
from typing import List, Optional, Dict
from sqlalchemy import or_, func
from models import Document, SearchHistory, DocumentIndex, db

logger = logging.getLogger(__name__)

class DatabaseService:
    """Service for database operations"""
    
    @staticmethod
    def add_document(title: str, content: str, file_path: Optional[str] = None, 
                    source_type: str = 'web') -> Optional[Document]:
        """Add a new document to the database"""
        try:
            document = Document(
                title=title,
                content=content,
                file_path=file_path,
                source_type=source_type
            )
            db.session.add(document)
            db.session.commit()
            logger.info(f"Document added: {title}")
            return document
        except Exception as e:
            db.session.rollback()
            logger.error(f"Error adding document: {str(e)}")
            return None
    
    @staticmethod
    def search_documents(query: str, limit: int = 10) -> List[Dict]:
        """
        Search documents in local database
        Searches in title and content using pattern matching
        """
        try:
            documents = Document.query.filter(
                or_(
                    Document.title.ilike(f'%{query}%'),
                    Document.content.ilike(f'%{query}%')
                )
            ).limit(limit).all()
            
            results = [doc.to_dict() for doc in documents]
            logger.info(f"Local search completed: {query} - {len(results)} results")
            return results
        except Exception as e:
            logger.error(f"Error searching documents: {str(e)}")
            return []
    
    @staticmethod
    def add_search_history(user_id: str, query: str, results_count: int = 0) -> Optional[SearchHistory]:
        """Log search query to history"""
        try:
            history = SearchHistory(
                user_id=user_id,
                query=query,
                results_count=results_count
            )
            db.session.add(history)
            db.session.commit()
            return history
        except Exception as e:
            db.session.rollback()
            logger.error(f"Error adding search history: {str(e)}")
            return None
    
    @staticmethod
    def get_search_history(user_id: str, limit: int = 50) -> List[Dict]:
        """Get search history for a user"""
        try:
            history = SearchHistory.query.filter_by(user_id=user_id).order_by(
                SearchHistory.created_at.desc()
            ).limit(limit).all()
            return [h.to_dict() for h in history]
        except Exception as e:
            logger.error(f"Error getting search history: {str(e)}")
            return []
    
    @staticmethod
    def get_all_documents(limit: int = 100, offset: int = 0) -> List[Dict]:
        """Get all documents with pagination"""
        try:
            documents = Document.query.limit(limit).offset(offset).all()
            return [doc.to_dict() for doc in documents]
        except Exception as e:
            logger.error(f"Error getting documents: {str(e)}")
            return []
    
    @staticmethod
    def get_document_by_id(document_id: int) -> Optional[Dict]:
        """Get a specific document by ID"""
        try:
            document = Document.query.get(document_id)
            return document.to_dict() if document else None
        except Exception as e:
            logger.error(f"Error getting document: {str(e)}")
            return None
    
    @staticmethod
    def delete_document(document_id: int) -> bool:
        """Delete a document by ID"""
        try:
            document = Document.query.get(document_id)
            if document:
                db.session.delete(document)
                db.session.commit()
                logger.info(f"Document deleted: {document_id}")
                return True
            return False
        except Exception as e:
            db.session.rollback()
            logger.error(f"Error deleting document: {str(e)}")
            return False
    
    @staticmethod
    def update_document(document_id: int, title: str = None, 
                       content: str = None) -> Optional[Dict]:
        """Update a document"""
        try:
            document = Document.query.get(document_id)
            if document:
                if title:
                    document.title = title
                if content:
                    document.content = content
                db.session.commit()
                logger.info(f"Document updated: {document_id}")
                return document.to_dict()
            return None
        except Exception as e:
            db.session.rollback()
            logger.error(f"Error updating document: {str(e)}")
            return None
    
    @staticmethod
    def get_documents_count() -> int:
        """Get total count of documents in database"""
        try:
            return Document.query.count()
        except Exception as e:
            logger.error(f"Error getting documents count: {str(e)}")
            return 0
