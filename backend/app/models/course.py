from app import db
from datetime import datetime


class Course(db.Model):
    __tablename__ = 'courses'
    
    id = db.Column(db.Integer, primary_key=True)
    code = db.Column(db.String(20), unique=True, nullable=False, index=True)
    name = db.Column(db.String(200), nullable=False, index=True)
    description = db.Column(db.Text)
    credits = db.Column(db.Integer, nullable=False)
    capacity = db.Column(db.Integer, nullable=False)
    category_id = db.Column(db.Integer, db.ForeignKey('course_categories.id', ondelete='SET NULL'))
    teacher_id = db.Column(db.Integer, db.ForeignKey('teachers.id', ondelete='SET NULL'))
    schedule = db.Column(db.String(100))
    location = db.Column(db.String(100))
    status = db.Column(db.Enum('active', 'inactive', name='course_status'), default='active')
    created_at = db.Column(db.DateTime, default=datetime.utcnow)
    updated_at = db.Column(db.DateTime, default=datetime.utcnow, onupdate=datetime.utcnow)
    
    # Relationships
    category = db.relationship('CourseCategory', back_populates='courses')
    teacher = db.relationship('Teacher', back_populates='courses')
    enrollments = db.relationship('Enrollment', back_populates='course', cascade='all, delete-orphan')
    
    @staticmethod
    def validate_code(code):
        """
        Validate course code.
        
        Args:
            code (str): Course code to validate
            
        Returns:
            bool: True if valid, False otherwise
        """
        if not code or len(code) > 20:
            return False
        return True
    
    @staticmethod
    def validate_name(name):
        """
        Validate course name.
        
        Args:
            name (str): Course name to validate
            
        Returns:
            bool: True if valid, False otherwise
        """
        if not name or len(name) > 200:
            return False
        return True
    
    @staticmethod
    def validate_credits(credits):
        """
        Validate course credits.
        
        Args:
            credits (int): Credits to validate
            
        Returns:
            bool: True if valid, False otherwise
        """
        if not isinstance(credits, int) or credits <= 0:
            return False
        return True
    
    @staticmethod
    def validate_capacity(capacity):
        """
        Validate course capacity.
        
        Args:
            capacity (int): Capacity to validate
            
        Returns:
            bool: True if valid, False otherwise
        """
        if not isinstance(capacity, int) or capacity <= 0:
            return False
        return True
    
    def get_enrolled_count(self):
        """
        Get the number of students enrolled in this course.
        
        Returns:
            int: Number of enrolled students
        """
        return len([e for e in self.enrollments if e.status == 'enrolled'])
    
    def is_full(self):
        """
        Check if the course is at capacity.
        
        Returns:
            bool: True if course is full, False otherwise
        """
        return self.get_enrolled_count() >= self.capacity
    
    def to_dict(self, include_enrollments=False):
        """
        Convert course object to dictionary.
        
        Args:
            include_enrollments (bool): Whether to include enrollment list
            
        Returns:
            dict: Course data
        """
        data = {
            'id': self.id,
            'code': self.code,
            'name': self.name,
            'description': self.description,
            'credits': self.credits,
            'capacity': self.capacity,
            'category_id': self.category_id,
            'teacher_id': self.teacher_id,
            'schedule': self.schedule,
            'location': self.location,
            'status': self.status,
            'created_at': self.created_at.isoformat() if self.created_at else None,
            'updated_at': self.updated_at.isoformat() if self.updated_at else None,
            'enrolled_count': self.get_enrolled_count()
        }
        
        if self.category:
            data['category'] = self.category.to_dict()
        
        if self.teacher:
            data['teacher'] = self.teacher.to_dict()
        
        if include_enrollments:
            data['enrollments'] = [e.to_dict() for e in self.enrollments]
        
        return data
    
    def __repr__(self):
        return f'<Course {self.code}: {self.name}>'
