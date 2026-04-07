"""
Property-based tests for data isolation in enrollment queries.

Feature: online-course-selection, Property 11: 数据隔离
对于任何学生，查询个人选课记录应该只返回该学生自己的选课，不应该包含其他学生的选课
Validates: Requirements 5.5, 8.5
"""
import pytest
from hypothesis import given, strategies as st, settings
from app.models.user import User
from app.models.course import Course
from app.models.enrollment import Enrollment
from app import db


@settings(max_examples=100, deadline=None)
@given(
    username1=st.text(min_size=3, max_size=15, alphabet=st.characters(whitelist_categories=('Lu', 'Ll', 'Nd'), whitelist_characters='_')),
    username2=st.text(min_size=3, max_size=15, alphabet=st.characters(whitelist_categories=('Lu', 'Ll', 'Nd'), whitelist_characters='_')),
    email_local1=st.text(min_size=3, max_size=15, alphabet=st.characters(whitelist_categories=('Lu', 'Ll', 'Nd'))),
    email_local2=st.text(min_size=3, max_size=15, alphabet=st.characters(whitelist_categories=('Lu', 'Ll', 'Nd'))),
    password=st.text(min_size=6, max_size=20),
    course_code1=st.text(min_size=3, max_size=8, alphabet=st.characters(whitelist_categories=('Lu', 'Nd'))),
    course_code2=st.text(min_size=3, max_size=8, alphabet=st.characters(whitelist_categories=('Lu', 'Nd'))),
    course_name=st.text(min_size=1, max_size=30),
    credits=st.integers(min_value=1, max_value=10),
    capacity=st.integers(min_value=1, max_value=100)
)
def test_property_data_isolation(app, username1, username2, email_local1, email_local2, password, 
                                 course_code1, course_code2, course_name, credits, capacity):
    """
    Feature: online-course-selection, Property 11: 数据隔离
    
    For any student, querying personal enrollment records should only return 
    that student's own enrollments, not other students' enrollments.
    """
    with app.app_context():
        # Ensure usernames and emails are different
        if username1 == username2 or email_local1 == email_local2:
            return  # Skip this example
        
        # Ensure course codes are different
        if course_code1 == course_code2:
            return  # Skip this example
        
        email1 = f"{email_local1}@example.com"
        email2 = f"{email_local2}@example.com"
        
        # Create two student users
        user1 = User(username=username1, email=email1, role='student')
        user1.set_password(password)
        user2 = User(username=username2, email=email2, role='student')
        user2.set_password(password)
        db.session.add_all([user1, user2])
        db.session.commit()
        
        try:
            # Create two courses
            course1 = Course(
                code=course_code1,
                name=f"{course_name}_1",
                credits=credits,
                capacity=capacity,
                status='active'
            )
            course2 = Course(
                code=course_code2,
                name=f"{course_name}_2",
                credits=credits,
                capacity=capacity,
                status='active'
            )
            db.session.add_all([course1, course2])
            db.session.commit()
            
            # User1 enrolls in course1
            enrollment1 = Enrollment(user_id=user1.id, course_id=course1.id, status='enrolled')
            db.session.add(enrollment1)
            
            # User2 enrolls in course2
            enrollment2 = Enrollment(user_id=user2.id, course_id=course2.id, status='enrolled')
            db.session.add(enrollment2)
            
            # User2 also enrolls in course1
            enrollment3 = Enrollment(user_id=user2.id, course_id=course1.id, status='enrolled')
            db.session.add(enrollment3)
            
            db.session.commit()
            
            # Property: Query user1's enrollments should only return user1's enrollments
            user1_enrollments = Enrollment.query.filter_by(user_id=user1.id).all()
            
            # Verify count
            assert len(user1_enrollments) == 1, f"User1 should have exactly 1 enrollment, got {len(user1_enrollments)}"
            
            # Verify all enrollments belong to user1
            for enrollment in user1_enrollments:
                assert enrollment.user_id == user1.id, "All enrollments should belong to user1"
                assert enrollment.user_id != user2.id, "Should not contain user2's enrollments"
            
            # Property: Query user2's enrollments should only return user2's enrollments
            user2_enrollments = Enrollment.query.filter_by(user_id=user2.id).all()
            
            # Verify count
            assert len(user2_enrollments) == 2, f"User2 should have exactly 2 enrollments, got {len(user2_enrollments)}"
            
            # Verify all enrollments belong to user2
            for enrollment in user2_enrollments:
                assert enrollment.user_id == user2.id, "All enrollments should belong to user2"
                assert enrollment.user_id != user1.id, "Should not contain user1's enrollments"
            
            # Property: No overlap between user1 and user2 enrollment queries
            user1_enrollment_ids = {e.id for e in user1_enrollments}
            user2_enrollment_ids = {e.id for e in user2_enrollments}
            
            assert len(user1_enrollment_ids & user2_enrollment_ids) == 0, \
                "There should be no overlap between user1 and user2 enrollment IDs"
            
        finally:
            # Cleanup: delete courses (which cascades to enrollments) and users
            try:
                db.session.delete(course1)
                db.session.delete(course2)
                db.session.delete(user1)
                db.session.delete(user2)
                db.session.commit()
            except:
                db.session.rollback()
