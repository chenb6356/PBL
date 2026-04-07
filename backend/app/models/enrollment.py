from app import db
from datetime import datetime


class Enrollment(db.Model):
    __tablename__ = 'enrollments'
    
    id = db.Column(db.Integer, primary_key=True)
    user_id = db.Column(db.Integer, db.ForeignKey('users.id', ondelete='CASCADE'), nullable=False)
    course_id = db.Column(db.Integer, db.ForeignKey('courses.id', ondelete='CASCADE'), nullable=False)
    enrolled_at = db.Column(db.DateTime, default=datetime.utcnow)
    status = db.Column(db.Enum('enrolled', 'dropped', 'completed', name='enrollment_status'), default='enrolled')
    grade = db.Column(db.String(5))
    
    # Relationships
    user = db.relationship('User', back_populates='enrollments')
    course = db.relationship('Course', back_populates='enrollments')
    
    # Unique constraint - ensures a student can only enroll in a course once
    __table_args__ = (
        db.UniqueConstraint('user_id', 'course_id', name='unique_enrollment'),
        db.Index('idx_user', 'user_id'),
        db.Index('idx_course', 'course_id'),
        db.Index('idx_status', 'status'),
    )
    
    @staticmethod
    def check_duplicate(user_id, course_id):
        """
        Check if an enrollment already exists for a user and course.
        
        Args:
            user_id (int): User ID
            course_id (int): Course ID
            
        Returns:
            bool: True if enrollment exists, False otherwise
        """
        existing = Enrollment.query.filter_by(
            user_id=user_id,
            course_id=course_id
        ).first()
        return existing is not None
    
    def to_dict(self, include_user=False, include_course=False):
        """
        Convert enrollment object to dictionary.
        
        Args:
            include_user (bool): Whether to include user details
            include_course (bool): Whether to include course details
            
        Returns:
            dict: Enrollment data
        """
        data = {
            'id': self.id,
            'user_id': self.user_id,
            'course_id': self.course_id,
            'enrolled_at': self.enrolled_at.isoformat() if self.enrolled_at else None,
            'status': self.status,
            'grade': self.grade
        }
        
        if include_user and self.user:
            data['user'] = self.user.to_dict()
        
        if include_course and self.course:
            data['course'] = self.course.to_dict()
        
        return data
    
    def __repr__(self):
        return f'<Enrollment user_id={self.user_id} course_id={self.course_id}>'
