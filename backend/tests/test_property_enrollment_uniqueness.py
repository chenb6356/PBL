"""
Property-based tests for enrollment uniqueness.

Feature: online-course-selection, Property 9: 选课唯一性
对于任何学生和课程组合，学生只能选择该课程一次，重复选课应该被拒绝
Validates: Requirements 5.3
"""
import pytest
from hypothesis import given, strategies as st, settings
from app.models.user import User
from app.models.course import Course
from app.models.enrollment import Enrollment
from app import db
from sqlalchemy.exc import IntegrityError


@settings(max_examples=100, deadline=None)
@given(
    username=st.text(min_size=3, max_size=20, alphabet=st.characters(whitelist_categories=('Lu', 'Ll', 'Nd'), whitelist_characters='_')),
    email_local=st.text(min_size=3, max_size=20, alphabet=st.characters(whitelist_categories=('Lu', 'Ll', 'Nd'))),
    password=st.text(min_size=6, max_size=20),
    course_code=st.text(min_size=3, max_size=10, alphabet=st.characters(whitelist_categories=('Lu', 'Nd'))),
    course_name=st.text(min_size=1, max_size=50),
    credits=st.integers(min_value=1, max_value=10),
    capacity=st.integers(min_value=1, max_value=100)
)
def test_property_enrollment_uniqueness(app, username, email_local, password, course_code, course_name, credits, capacity):
    """
    Feature: online-course-selection, Property 9: 选课唯一性
    
    For any student and course combination, the student can only enroll in 
    that course once. Duplicate enrollments should be rejected.
    """
    with app.app_context():
        email = f"{email_local}@example.com"
        
        # Create a student user
        user = User(username=username, email=email, role='student')
        user.set_password(password)
        db.session.add(user)
        db.session.commit()
        
        try:
            # Create a course
            course = Course(
                code=course_code,
                name=course_name,
                credits=credits,
                capacity=capacity,
                status='active'
            )
            db.session.add(course)
            db.session.commit()
            
            # First enrollment should succeed
            enrollment1 = Enrollment(user_id=user.id, course_id=course.id, status='enrolled')
            db.session.add(enrollment1)
            db.session.commit()
            
            # Verify first enrollment exists
            assert Enrollment.query.filter_by(user_id=user.id, course_id=course.id).count() == 1
            
            # Property: check_duplicate should return True for existing enrollment
            assert Enrollment.check_duplicate(user.id, course.id) == True
            
            # Property: Attempting to create a second enrollment should violate unique constraint
            enrollment2 = Enrollment(user_id=user.id, course_id=course.id, status='enrolled')
            db.session.add(enrollment2)
            
            # This should raise an IntegrityError due to unique constraint
            with pytest.raises(IntegrityError):
                db.session.commit()
            
            db.session.rollback()
            
        finally:
            # Cleanup: delete course (which cascades to enrollments) and user
            try:
                db.session.delete(course)
                db.session.delete(user)
                db.session.commit()
            except:
                db.session.rollback()
