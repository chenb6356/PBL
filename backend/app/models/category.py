from app import db
from datetime import datetime


class CourseCategory(db.Model):
    __tablename__ = 'course_categories'
    
    id = db.Column(db.Integer, primary_key=True)
    name = db.Column(db.String(100), nullable=False, index=True)
    description = db.Column(db.Text)
    created_at = db.Column(db.DateTime, default=datetime.utcnow)
    updated_at = db.Column(db.DateTime, default=datetime.utcnow, onupdate=datetime.utcnow)
    
    # Relationships
    courses = db.relationship('Course', back_populates='category')
    
    @staticmethod
    def validate_name(name):
        """
        Validate category name.
        
        Args:
            name (str): Category name to validate
            
        Returns:
            bool: True if valid, False otherwise
        """
        if not name or len(name) > 100:
            return False
        return True
    
    def to_dict(self):
        """
        Convert category object to dictionary.
        
        Returns:
            dict: Category data
        """
        return {
            'id': self.id,
            'name': self.name,
            'description': self.description,
            'created_at': self.created_at.isoformat() if self.created_at else None,
            'updated_at': self.updated_at.isoformat() if self.updated_at else None
        }
    
    def __repr__(self):
        return f'<CourseCategory {self.name}>'
