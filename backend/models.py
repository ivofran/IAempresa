from flask_sqlalchemy import SQLAlchemy
from datetime import datetime

db = SQLAlchemy()

class Document(db.Model):
    """Document model for storing indexed documents"""
    __tablename__ = 'documents'
    
    id = db.Column(db.Integer, primary_key=True)
    title = db.Column(db.String(255), nullable=False)
    content = db.Column(db.Text, nullable=False)
    file_path = db.Column(db.String(500))
    source_type = db.Column(db.String(50), default='web')  # web, file, pdf, etc
    created_at = db.Column(db.DateTime, default=datetime.utcnow)
    updated_at = db.Column(db.DateTime, default=datetime.utcnow, onupdate=datetime.utcnow)
    indexed = db.Column(db.Boolean, default=False)
    
    # Relationship
    index = db.relationship('DocumentIndex', backref='document', lazy=True, cascade='all, delete-orphan')
    
    def to_dict(self):
        return {
            'id': self.id,
            'title': self.title,
            'content': self.content[:500] + '...' if len(self.content) > 500 else self.content,
            'file_path': self.file_path,
            'source_type': self.source_type,
            'created_at': self.created_at.isoformat(),
            'indexed': self.indexed
        }

class SearchHistory(db.Model):
    """Track search queries and results"""
    __tablename__ = 'search_history'
    
    id = db.Column(db.Integer, primary_key=True)
    user_id = db.Column(db.String(100))
    query = db.Column(db.Text, nullable=False)
    results_count = db.Column(db.Integer)
    created_at = db.Column(db.DateTime, default=datetime.utcnow)
    
    def to_dict(self):
        return {
            'id': self.id,
            'user_id': self.user_id,
            'query': self.query,
            'results_count': self.results_count,
            'created_at': self.created_at.isoformat()
        }

class DocumentIndex(db.Model):
    """Index for full-text search optimization"""
    __tablename__ = 'document_index'
    
    id = db.Column(db.Integer, primary_key=True)
    document_id = db.Column(db.Integer, db.ForeignKey('documents.id'), nullable=False)
    keywords = db.Column(db.Text)
    created_at = db.Column(db.DateTime, default=datetime.utcnow)
    
    def to_dict(self):
        return {
            'id': self.id,
            'document_id': self.document_id,
            'keywords': self.keywords,
            'created_at': self.created_at.isoformat()
        }
