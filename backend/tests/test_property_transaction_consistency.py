"""
Property-based tests for transaction consistency

Feature: online-course-selection, Property 15: 事务一致性
对于任何数据库操作，如果操作失败，所有相关更改应该被回滚，数据库应该保持一致状态
Validates: Requirements 9.2, 9.3
"""
import pytest
from sqlalchemy.exc import IntegrityError
from app.models.user import User
from app.models.course import Course
from app.models.enrollment import Enrollment
from app.models.teacher import Teacher
from app.models.category import CourseCategory
from app import db


class TestTransactionConsistency:
    """Test transaction consistency properties"""
    
    def test_user_creation_rollback_on_duplicate(self, app, client):
        """
        Property: When creating a user with duplicate username/email fails,
        no partial data should be committed to the database
        """
        with app.app_context():
            # Create first user successfully
            user1 = User(username='testuser', email='test@example.com', role='student')
            user1.set_password('password123')
            db.session.add(user1)
            db.session.commit()
            
            initial_count = User.query.count()
            
            # Try to create duplicate user (should fail)
            user2 = User(username='testuser', email='test@example.com', role='student')
            user2.set_password('password456')
            db.session.add(user2)
            
            with pytest.raises(IntegrityError):
                db.session.commit()
            
            # Rollback the failed transaction
            db.session.rollback()
            
            # Verify count hasn't changed (transaction was rolled back)
            final_count = User.query.count()
            assert final_count == initial_count, \
                "User count should not change after failed transaction"
    
    def test_multiple_operations_rollback_together(self, app, client):
        """
        Property: When multiple operations are in a transaction and one fails,
        all operations should be rolled back together
        """
        with app.app_context():
            initial_count = User.query.count()
            
            try:
                # Start a transaction with multiple operations
                user1 = User(username='user1', email='user1@example.com', role='student')
                user1.set_password('password123')
                db.session.add(user1)
                db.session.flush()  # Flush but don't commit
                
                # Create second user with same username as first (will fail)
                user2 = User(username='user1', email='user2@example.com', role='student')
                user2.set_password('password456')
                db.session.add(user2)
                
                db.session.commit()  # This should fail
            except IntegrityError:
                db.session.rollback()
            
            # Verify neither user was created (both rolled back)
            final_count = User.query.count()
            assert final_count == initial_count, \
                "No users should be created when transaction fails"
    
    def test_enrollment_cascade_consistency(self, app, client):
        """
        Property: When deleting a course with enrollments,
        either all related data is deleted or none is deleted
        """
        with app.app_context():
            # Create test data
            # Create category
            category = CourseCategory(name='Test Category', description='Test')
            db.session.add(category)
            db.session.commit()
            
            # Create teacher
            teacher = Teacher(
                name='Test Teacher',
                email='teacher@test.com',
                department='CS'
            )
            db.session.add(teacher)
            db.session.commit()
            
            # Create course
            course = Course(
                code='CS101',
                name='Test Course',
                description='Test',
                credits=3,
                capacity=30,
                category_id=category.id,
                teacher_id=teacher.id
            )
            db.session.add(course)
            db.session.commit()
            
            # Create student and enrollment
            student = User(
                username='teststudent',
                email='student@test.com',
                role='student'
            )
            student.set_password('password123')
            db.session.add(student)
            db.session.commit()
            
            enrollment = Enrollment(user_id=student.id, course_id=course.id)
            db.session.add(enrollment)
            db.session.commit()
            
            course_id = course.id
            initial_enrollment_count = Enrollment.query.filter_by(course_id=course_id).count()
            assert initial_enrollment_count > 0
            
            # Delete course (should cascade delete enrollments)
            db.session.delete(course)
            db.session.commit()
            
            # Verify enrollments were also deleted (cascade worked)
            final_enrollment_count = Enrollment.query.filter_by(course_id=course_id).count()
            assert final_enrollment_count == 0, \
                "Enrollments should be deleted when course is deleted (cascade)"
    
    def test_session_isolation_after_rollback(self, app, client):
        """
        Property: After a rollback, the session should be clean and
        subsequent operations should work correctly
        """
        with app.app_context():
            # First transaction - create user
            user1 = User(username='testuser', email='test@example.com', role='student')
            user1.set_password('password123')
            db.session.add(user1)
            db.session.commit()
            
            # Try to create duplicate (will fail)
            user2 = User(username='testuser', email='test@example.com', role='student')
            user2.set_password('password456')
            db.session.add(user2)
            
            with pytest.raises(IntegrityError):
                db.session.commit()
            
            db.session.rollback()
            
            # Second transaction - should succeed with different data
            user3 = User(username='testuser_new', email='new_test@example.com', role='student')
            user3.set_password('password789')
            db.session.add(user3)
            db.session.commit()
            
            # Verify the new user was created successfully
            created_user = User.query.filter_by(username='testuser_new').first()
            assert created_user is not None, \
                "New user should be created successfully after rollback"
            assert created_user.email == 'new_test@example.com'
    
    def test_concurrent_enrollment_consistency(self, app, client):
        """
        Property: When multiple enrollments are attempted for the same
        student-course pair, only one should succeed
        """
        with app.app_context():
            # Create test data
            category = CourseCategory(name='Test Category', description='Test')
            db.session.add(category)
            db.session.commit()
            
            teacher = Teacher(
                name='Test Teacher',
                email='teacher@test.com',
                department='CS'
            )
            db.session.add(teacher)
            db.session.commit()
            
            course = Course(
                code='CS101',
                name='Test Course',
                description='Test',
                credits=3,
                capacity=30,
                category_id=category.id,
                teacher_id=teacher.id
            )
            db.session.add(course)
            db.session.commit()
            
            student = User(
                username='teststudent',
                email='student@test.com',
                role='student'
            )
            student.set_password('password123')
            db.session.add(student)
            db.session.commit()
            
            # First enrollment should succeed
            enrollment1 = Enrollment(user_id=student.id, course_id=course.id)
            db.session.add(enrollment1)
            db.session.commit()
            
            initial_count = Enrollment.query.filter_by(
                user_id=student.id,
                course_id=course.id
            ).count()
            assert initial_count == 1
            
            # Second enrollment should fail (duplicate)
            enrollment2 = Enrollment(user_id=student.id, course_id=course.id)
            db.session.add(enrollment2)
            
            with pytest.raises(IntegrityError):
                db.session.commit()
            
            db.session.rollback()
            
            # Verify only one enrollment exists
            final_count = Enrollment.query.filter_by(
                user_id=student.id,
                course_id=course.id
            ).count()
            assert final_count == initial_count, \
                "Only one enrollment should exist after duplicate attempt"
