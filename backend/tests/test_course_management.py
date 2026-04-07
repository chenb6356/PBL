"""
Unit tests for course management functionality.
"""
import pytest
import json
from app import db
from app.models.user import User
from app.models.course import Course
from app.models.category import CourseCategory
from app.models.teacher import Teacher
from flask_jwt_extended import create_access_token


@pytest.fixture
def admin_token(app):
    """Create an admin user and return JWT token"""
    with app.app_context():
        admin = User(username='admin_course', email='admin_course@test.com', role='admin')
        admin.set_password('password123')
        db.session.add(admin)
        db.session.commit()
        
        token = create_access_token(identity=str(admin.id))  # Convert to string
        return token


@pytest.fixture
def student_token(app):
    """Create a student user and return JWT token"""
    with app.app_context():
        student = User(username='student_course', email='student_course@test.com', role='student')
        student.set_password('password123')
        db.session.add(student)
        db.session.commit()
        
        token = create_access_token(identity=str(student.id))  # Convert to string
        return token


@pytest.fixture
def sample_category(app):
    """Create a sample category"""
    with app.app_context():
        category = CourseCategory(name='Computer Science', description='CS courses')
        db.session.add(category)
        db.session.commit()
        return category.id


@pytest.fixture
def sample_teacher(app):
    """Create a sample teacher"""
    with app.app_context():
        teacher = Teacher(
            name='Dr. Smith',
            email='smith@university.edu',
            department='Computer Science'
        )
        db.session.add(teacher)
        db.session.commit()
        return teacher.id


def test_create_course_as_admin(client, admin_token, sample_category, sample_teacher):
    """Test creating a course as admin"""
    response = client.post(
        '/api/courses',
        headers={'Authorization': f'Bearer {admin_token}'},
        json={
            'code': 'CS101',
            'name': 'Introduction to Computer Science',
            'description': 'Basic CS concepts',
            'credits': 3,
            'capacity': 30,
            'category_id': sample_category,
            'teacher_id': sample_teacher,
            'schedule': 'MWF 10:00-11:00',
            'location': 'Room 101',
            'status': 'active'
        }
    )
    
    assert response.status_code == 201
    data = response.get_json()
    assert data['message'] == 'Course created successfully'
    assert data['course']['code'] == 'CS101'
    assert data['course']['name'] == 'Introduction to Computer Science'


def test_create_course_as_student_fails(client, student_token):
    """Test that students cannot create courses"""
    response = client.post(
        '/api/courses',
        headers={'Authorization': f'Bearer {student_token}'},
        json={
            'code': 'CS101',
            'name': 'Introduction to Computer Science',
            'credits': 3,
            'capacity': 30
        }
    )
    
    assert response.status_code == 403
    data = response.get_json()
    assert data['error']['code'] == 'ADMIN_REQUIRED'


def test_get_courses_list(client, app, sample_category):
    """Test getting list of courses (accessible to all)"""
    with app.app_context():
        # Create some courses
        course1 = Course(code='CS101', name='Intro to CS', credits=3, capacity=30,
                        category_id=sample_category, status='active')
        course2 = Course(code='CS102', name='Data Structures', credits=3, capacity=30,
                        category_id=sample_category, status='active')
        db.session.add_all([course1, course2])
        db.session.commit()
    
    response = client.get('/api/courses')
    
    assert response.status_code == 200
    data = response.get_json()
    assert data['count'] >= 2
    assert any(c['code'] == 'CS101' for c in data['courses'])
    assert any(c['code'] == 'CS102' for c in data['courses'])


def test_get_course_by_id(client, app, sample_category):
    """Test getting a specific course by ID"""
    with app.app_context():
        course = Course(code='CS101', name='Intro to CS', credits=3, capacity=30,
                       category_id=sample_category, status='active')
        db.session.add(course)
        db.session.commit()
        course_id = course.id
    
    response = client.get(f'/api/courses/{course_id}')
    
    assert response.status_code == 200
    data = response.get_json()
    assert data['course']['code'] == 'CS101'
    assert data['course']['name'] == 'Intro to CS'


def test_update_course_as_admin(client, admin_token, app, sample_category):
    """Test updating a course as admin"""
    with app.app_context():
        course = Course(code='CS101', name='Intro to CS', credits=3, capacity=30,
                       category_id=sample_category, status='active')
        db.session.add(course)
        db.session.commit()
        course_id = course.id
    
    response = client.put(
        f'/api/courses/{course_id}',
        headers={'Authorization': f'Bearer {admin_token}'},
        json={
            'name': 'Introduction to Computer Science',
            'credits': 4,
            'capacity': 40
        }
    )
    
    assert response.status_code == 200
    data = response.get_json()
    assert data['message'] == 'Course updated successfully'
    assert data['course']['name'] == 'Introduction to Computer Science'
    assert data['course']['credits'] == 4
    assert data['course']['capacity'] == 40


def test_delete_course_as_admin(client, admin_token, app, sample_category):
    """Test deleting a course as admin"""
    with app.app_context():
        course = Course(code='CS101', name='Intro to CS', credits=3, capacity=30,
                       category_id=sample_category, status='active')
        db.session.add(course)
        db.session.commit()
        course_id = course.id
    
    response = client.delete(
        f'/api/courses/{course_id}',
        headers={'Authorization': f'Bearer {admin_token}'}
    )
    
    assert response.status_code == 200
    data = response.get_json()
    assert data['message'] == 'Course deleted successfully'
    
    # Verify course is deleted
    with app.app_context():
        deleted_course = Course.query.get(course_id)
        assert deleted_course is None


def test_filter_courses_by_category(client, app):
    """Test filtering courses by category"""
    with app.app_context():
        # Create two categories
        cs_category = CourseCategory(name='Computer Science')
        math_category = CourseCategory(name='Mathematics')
        db.session.add_all([cs_category, math_category])
        db.session.flush()
        
        # Create courses in different categories
        cs_course = Course(code='CS101', name='Intro to CS', credits=3, capacity=30,
                          category_id=cs_category.id, status='active')
        math_course = Course(code='MATH101', name='Calculus', credits=4, capacity=40,
                            category_id=math_category.id, status='active')
        db.session.add_all([cs_course, math_course])
        db.session.commit()
        
        cs_category_id = cs_category.id
    
    # Filter by CS category
    response = client.get(f'/api/courses?category_id={cs_category_id}')
    
    assert response.status_code == 200
    data = response.get_json()
    assert data['count'] == 1
    assert data['courses'][0]['code'] == 'CS101'


def test_create_course_with_duplicate_code_fails(client, admin_token, app, sample_category):
    """Test that creating a course with duplicate code fails"""
    with app.app_context():
        course = Course(code='CS101', name='Intro to CS', credits=3, capacity=30,
                       category_id=sample_category, status='active')
        db.session.add(course)
        db.session.commit()
    
    response = client.post(
        '/api/courses',
        headers={'Authorization': f'Bearer {admin_token}'},
        json={
            'code': 'CS101',  # Duplicate code
            'name': 'Another Course',
            'credits': 3,
            'capacity': 30
        }
    )
    
    assert response.status_code == 409
    data = response.get_json()
    assert data['error']['code'] == 'CODE_EXISTS'


def test_create_course_with_missing_fields_fails(client, admin_token):
    """Test that creating a course with missing required fields fails"""
    response = client.post(
        '/api/courses',
        headers={'Authorization': f'Bearer {admin_token}'},
        json={
            'code': 'CS101'
            # Missing name, credits, capacity
        }
    )
    
    assert response.status_code == 400
    data = response.get_json()
    assert data['error']['code'] == 'MISSING_FIELD'
