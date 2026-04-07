"""
Property-based tests for enrollment and drop operations.

Feature: online-course-selection, Property 10: 选课和退课操作
对于任何学生和课程，选课操作应该创建选课记录，退课操作应该删除对应的选课记录
Validates: Requirements 5.2, 5.4
"""
import pytest
from hypothesis import given, strategies as st, settings
from app.models.user import User
from app.models.course import Course
from app.models.enrollment import Enrollment
from app import db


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
def test_property_enrollment_and_drop_operations(app, username, email_local, password, course_code, course_name, credits, capacity):
    """
    Feature: online-course-selection, Property 10: 选课和退课操作
    
    For any student and course, enrollment operation should create an enrollment record,
    and drop operation should delete the corresponding enrollment record.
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
            
            # Property 1: Enrollment operation should create an enrollment record
            initial_count = Enrollment.query.filter_by(user_id=user.id, course_id=course.id).count()
            assert initial_count == 0, "Should start with no enrollments"
            
            # Create enrollment
            enrollment = Enrollment(user_id=user.id, course_id=course.id, status='enrolled')
            db.session.add(enrollment)
            db.session.commit()
            enrollment_id = enrollment.id
            
            # Verify enrollment was created
            after_enroll_count = Enrollment.query.filter_by(user_id=user.id, course_id=course.id).count()
            assert after_enroll_count == 1, "Enrollment should create exactly one record"
            
            # Verify the enrollment exists and has correct data
            created_enrollment = Enrollment.query.get(enrollment_id)
            assert created_enrollment is not None, "Enrollment should exist"
            assert created_enrollment.user_id == user.id, "Enrollment should have correct user_id"
            assert created_enrollment.course_id == course.id, "Enrollment should have correct course_id"
            assert created_enrollment.status == 'enrolled', "Enrollment should have status 'enrolled'"
            
            # Property 2: Drop operation should delete the enrollment record
            db.session.delete(enrollment)
            db.session.commit()
            
            # Verify enrollment was deleted
            after_drop_count = Enrollment.query.filter_by(user_id=user.id, course_id=course.id).count()
            assert after_drop_count == 0, "Drop should remove the enrollment record"
            
            # Verify the enrollment no longer exists
            deleted_enrollment = Enrollment.query.get(enrollment_id)
            assert deleted_enrollment is None, "Enrollment should not exist after drop"
            
        finally:
            # Cleanup: delete course and user
            try:
                db.session.delete(course)
                db.session.delete(user)
                db.session.commit()
            except:
                db.session.rollback()
