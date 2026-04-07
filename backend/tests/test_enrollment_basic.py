"""
Basic unit tests for enrollment functionality to verify it works before property tests.
"""
import pytest
from app.models.user import User
from app.models.course import Course
from app.models.enrollment import Enrollment
from app import db
from flask_jwt_extended import create_access_token


@pytest.fixture
def student_with_token(app):
    """Create a student user and return user ID and token"""
    with app.app_context():
        user = User(username='teststudent', email='student@test.com', role='student')
        user.set_password('password123')
        db.session.add(user)
        db.session.commit()
        user_id = user.id
        token = create_access_token(identity=str(user_id))
        return user_id, token


@pytest.fixture
def sample_course(app):
    """Create a sample course"""
    with app.app_context():
        course = Course(
            code='CS101',
            name='Introduction to Computer Science',
            credits=3,
            capacity=30,
            status='active'
        )
        db.session.add(course)
        db.session.commit()
        course_id = course.id
        return course_id


def test_create_enrollment_success(client, app, student_with_token, sample_course):
    """Test that a student can successfully enroll in a course"""
    user_id, token = student_with_token
    course_id = sample_course
    
    headers = {'Authorization': f'Bearer {token}'}
    
    # Enroll in course
    response = client.post('/api/enrollments',
        json={'course_id': course_id},
        headers=headers
    )
    
    assert response.status_code == 201
    data = response.get_json()
    assert 'enrollment' in data
    assert data['enrollment']['course_id'] == course_id
    assert data['enrollment']['user_id'] == user_id


def test_duplicate_enrollment_rejected(client, app):
    """Test that duplicate enrollment is rejected"""
    with app.app_context():
        # Create a student
        user = User(username='teststudent2', email='student2@test.com', role='student')
        user.set_password('password123')
        db.session.add(user)
        db.session.commit()
        user_id = user.id
        token = create_access_token(identity=str(user_id))
        
        # Create a course
        course = Course(
            code='CS102',
            name='Data Structures',
            credits=3,
            capacity=30,
            status='active'
        )
        db.session.add(course)
        db.session.commit()
        course_id = course.id
    
    headers = {'Authorization': f'Bearer {token}'}
    
    # First enrollment
    response1 = client.post('/api/enrollments',
        json={'course_id': course_id},
        headers=headers
    )
    assert response1.status_code == 201
    
    # Second enrollment (duplicate)
    response2 = client.post('/api/enrollments',
        json={'course_id': course_id},
        headers=headers
    )
    assert response2.status_code == 409
    data = response2.get_json()
    assert 'error' in data


def test_drop_course_success(client, app):
    """Test that a student can successfully drop a course"""
    with app.app_context():
        # Create a student
        user = User(username='teststudent3', email='student3@test.com', role='student')
        user.set_password('password123')
        db.session.add(user)
        db.session.commit()
        user_id = user.id
        token = create_access_token(identity=str(user_id))
        
        # Create a course
        course = Course(
            code='CS103',
            name='Algorithms',
            credits=3,
            capacity=30,
            status='active'
        )
        db.session.add(course)
        db.session.commit()
        
        # Create enrollment
        enrollment = Enrollment(user_id=user_id, course_id=course.id, status='enrolled')
        db.session.add(enrollment)
        db.session.commit()
        enrollment_id = enrollment.id
    
    headers = {'Authorization': f'Bearer {token}'}
    
    # Drop course
    response = client.delete(f'/api/enrollments/{enrollment_id}',
        headers=headers
    )
    
    assert response.status_code == 200
    
    # Verify enrollment is deleted
    with app.app_context():
        deleted_enrollment = Enrollment.query.get(enrollment_id)
        assert deleted_enrollment is None


def test_get_my_enrollments(client, app):
    """Test that a student can get their own enrollments"""
    with app.app_context():
        # Create a student
        user = User(username='teststudent4', email='student4@test.com', role='student')
        user.set_password('password123')
        db.session.add(user)
        db.session.commit()
        user_id = user.id
        token = create_access_token(identity=str(user_id))
        
        # Create courses
        course1 = Course(code='CS104', name='Course 1', credits=3, capacity=30, status='active')
        course2 = Course(code='CS105', name='Course 2', credits=3, capacity=30, status='active')
        db.session.add_all([course1, course2])
        db.session.commit()
        
        # Create enrollments
        enrollment1 = Enrollment(user_id=user_id, course_id=course1.id, status='enrolled')
        enrollment2 = Enrollment(user_id=user_id, course_id=course2.id, status='enrolled')
        db.session.add_all([enrollment1, enrollment2])
        db.session.commit()
    
    headers = {'Authorization': f'Bearer {token}'}
    
    # Get enrollments
    response = client.get('/api/enrollments/my', headers=headers)
    
    assert response.status_code == 200
    data = response.get_json()
    assert 'enrollments' in data
    assert data['count'] == 2
    assert len(data['enrollments']) == 2
