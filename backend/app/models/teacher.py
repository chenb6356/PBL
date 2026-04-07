from app import db
from datetime import datetime
import re


class Teacher(db.Model):
    __tablename__ = 'teachers'
    
    id = db.Column(db.Integer, primary_key=True)
    name = db.Column(db.String(100), nullable=False, index=True)
    email = db.Column(db.String(100), unique=True, nullable=False, index=True)
    phone = db.Column(db.String(20))
    department = db.Column(db.String(100))
    title = db.Column(db.String(50))
    bio = db.Column(db.Text)
    user_id = db.Column(db.Integer, db.ForeignKey('users.id', ondelete='SET NULL'), nullable=True, unique=True, index=True)
    created_at = db.Column(db.DateTime, default=datetime.utcnow)
    updated_at = db.Column(db.DateTime, default=datetime.utcnow, onupdate=datetime.utcnow)
    
    # Relationships
    courses = db.relationship('Course', back_populates='teacher')
    user = db.relationship('User', back_populates='teacher_profile', uselist=False)
    
    @staticmethod
    def validate_email(email):
        """
        Validate email format.
        
        Args:
            email (str): Email to validate
            
        Returns:
            bool: True if valid, False otherwise
        """
        if not email or len(email) > 100:
            return False
        pattern = r'^[a-zA-Z0-9._%+-]+@[a-zA-Z0-9.-]+\.[a-zA-Z]{2,}$'
        return bool(re.match(pattern, email))
    
    @staticmethod
    def validate_name(name):
        """
        Validate teacher name.
        
        Args:
            name (str): Name to validate
            
        Returns:
            bool: True if valid, False otherwise
        """
        if not name or len(name) > 100:
            return False
        return True
    
    def to_dict(self, include_courses=False, include_user=False):
        """
        Convert teacher object to dictionary.
        
        Args:
            include_courses (bool): Whether to include course list
            include_user (bool): Whether to include user account info
            
        Returns:
            dict: Teacher data
        """
        data = {
            'id': self.id,
            'name': self.name,
            'email': self.email,
            'phone': self.phone,
            'department': self.department,
            'title': self.title,
            'bio': self.bio,
            'user_id': self.user_id,
            'created_at': self.created_at.isoformat() if self.created_at else None,
            'updated_at': self.updated_at.isoformat() if self.updated_at else None
        }
        
        if include_courses:
            data['courses'] = [course.to_dict() for course in self.courses]
        
        if include_user and self.user:
            data['user'] = self.user.to_dict()
        
        return data
    
    def __repr__(self):
        return f'<Teacher {self.name}>'
