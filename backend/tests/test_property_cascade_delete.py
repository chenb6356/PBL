"""
Property-based tests for cascade delete functionality.

Feature: online-course-selection, Property 8: 级联删除
对于任何课程，当课程被删除时，所有相关的选课记录也应该被删除
Validates: Requirements 4.3
"""
import pytest
from hypothesis import given, strategies as st, assume
from app import db
from app.models.user import User
from app.models.course import Course
from app.models.enrollment import Enrollment
from app.models.category import CourseCategory
from app.models.teacher import Teacher
import string


@pytest.mark.property
@given(
    course_code=st.text(
        alphabet=string.ascii_letters + string.digits + '-_',
        min_size=1,
        max_size=20
    ),
    course_name=st.text(
        alphabet=string.ascii_letters + string.digits + ' ',
        min_size=1,
        max_size=100
    ),
    credits=st.integers(min_value=1, max_value=10),
    capacity=st.integers(min_value=1, max_value=100),
    num_enrollments=st.integers(min_value=1, max_value=5),
    username_base=st.text(
        alphabet=string.ascii_letters + string.digits,
        min_size=3,
        max_size=20
    )
)
def test_property_cascade_delete(app, course_code, course_name, credits, capacity, num_enrollments, username_base):
    """
    Feature: online-course-selection, Property 8: 级联删除
    
    Property: For any course with enrollments, when the course is deleted,
    all related enrollment records should also be deleted.
    
    Validates: Requirements 4.3
    """
    with app.app_context():
        # Filter out invalid inputs
        assume(len(course_code.strip()) > 0)
        assume(len(course_name.strip()) > 0)
        assume(len(username_base.strip()) >= 3)
        
        try:
            # Create a course
            course = Course(
                code=course_code.strip()[:20],
                name=course_name.strip()[:200],
                credits=credits,
                capacity=capacity,
                status='active'
            )
            db.session.add(course)
            db.session.flush()  # Get course ID
            
            course_id = course.id
            
            # Create multiple students and enroll them in the course
            enrollment_ids = []
            for i in range(num_enrollments):
                # Create unique username and email for each student
                username = f"{username_base[:20]}_{i}_{course_id}"[:50]
                email = f"{username[:40]}@test.com"[:100]
                
                # Create student
                student = User(
                    username=username,
                    email=email,
                    role='student'
                )
                student.set_password('password123')
                db.session.add(student)
                db.session.flush()
                
                # Create enrollment
                enrollment = Enrollment(
                    user_id=student.id,
                    course_id=course_id,
                    status='enrolled'
                )
                db.session.add(enrollment)
                db.session.flush()
                enrollment_ids.append(enrollment.id)
            
            db.session.commit()
            
            # Verify enrollments exist before deletion
            enrollments_before = Enrollment.query.filter_by(course_id=course_id).all()
            assert len(enrollments_before) == num_enrollments, \
                f"Expected {num_enrollments} enrollments before deletion, got {len(enrollments_before)}"
            
            # Delete the course
            course_to_delete = Course.query.get(course_id)
            db.session.delete(course_to_delete)
            db.session.commit()
            
            # Verify course is deleted
            deleted_course = Course.query.get(course_id)
            assert deleted_course is None, "Course should be deleted"
            
            # Verify all enrollments are also deleted (cascade)
            enrollments_after = Enrollment.query.filter_by(course_id=course_id).all()
            assert len(enrollments_after) == 0, \
                f"Expected 0 enrollments after course deletion, got {len(enrollments_after)}"
            
            # Also verify by checking individual enrollment IDs
            for enrollment_id in enrollment_ids:
                enrollment = Enrollment.query.get(enrollment_id)
                assert enrollment is None, \
                    f"Enrollment {enrollment_id} should be deleted after course deletion"
            
        except Exception as e:
            db.session.rollback()
            # Re-raise to let hypothesis handle it
            raise


@pytest.mark.property
def test_cascade_delete_example(app):
    """
    Example test: Verify cascade delete works with a specific example.
    
    This is a concrete example to complement the property test.
    """
    with app.app_context():
        try:
            # Create a course
            course = Course(
                code='CS101',
                name='Introduction to Computer Science',
                credits=3,
                capacity=30,
                status='active'
            )
            db.session.add(course)
            db.session.flush()
            
            course_id = course.id
            
            # Create two students
            student1 = User(username='student1_cascade', email='student1_cascade@test.com', role='student')
            student1.set_password('password123')
            db.session.add(student1)
            
            student2 = User(username='student2_cascade', email='student2_cascade@test.com', role='student')
            student2.set_password('password123')
            db.session.add(student2)
            db.session.flush()
            
            # Enroll both students
            enrollment1 = Enrollment(user_id=student1.id, course_id=course_id, status='enrolled')
            enrollment2 = Enrollment(user_id=student2.id, course_id=course_id, status='enrolled')
            db.session.add(enrollment1)
            db.session.add(enrollment2)
            db.session.commit()
            
            enrollment1_id = enrollment1.id
            enrollment2_id = enrollment2.id
            
            # Verify enrollments exist
            assert Enrollment.query.get(enrollment1_id) is not None
            assert Enrollment.query.get(enrollment2_id) is not None
            
            # Delete the course
            db.session.delete(course)
            db.session.commit()
            
            # Verify course is deleted
            assert Course.query.get(course_id) is None
            
            # Verify enrollments are also deleted
            assert Enrollment.query.get(enrollment1_id) is None
            assert Enrollment.query.get(enrollment2_id) is None
        except Exception as e:
            db.session.rollback()
            raise
