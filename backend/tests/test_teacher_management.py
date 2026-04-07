"""
Unit tests for teacher management functionality.
Tests teacher creation, update, deletion, permission control, and teacher-course relationships.
"""
import pytest
from app import db
from app.models.user import User
from app.models.teacher import Teacher
from app.models.course import Course
from app.models.category import CourseCategory
from flask_jwt_extended import create_access_token


@pytest.fixture
def admin_token(app):
    """Create JWT token for admin user"""
    with app.app_context():
        admin = User(
            username='admin_test',
            email='admin@test.com',
            role='admin'
        )
        admin.set_password('password123')
        db.session.add(admin)
        db.session.commit()
        admin_id = str(admin.id)  # Convert to string for JWT
        return create_access_token(identity=admin_id)


@pytest.fixture
def student_token(app):
    """Create JWT token for student user"""
    with app.app_context():
        student = User(
            username='student_test',
            email='student@test.com',
            role='student'
        )
        student.set_password('password123')
        db.session.add(student)
        db.session.commit()
        student_id = str(student.id)  # Convert to string for JWT
        return create_access_token(identity=student_id)


@pytest.fixture
def sample_teacher(app):
    """Create a sample teacher for testing"""
    with app.app_context():
        teacher = Teacher(
            name='Dr. John Smith',
            email='john.smith@university.edu',
            phone='123-456-7890',
            department='Computer Science',
            title='Professor',
            bio='Expert in algorithms and data structures'
        )
        db.session.add(teacher)
        db.session.commit()
        teacher_id = teacher.id
        return teacher_id


@pytest.fixture
def sample_category(app):
    """Create a sample category for testing"""
    with app.app_context():
        category = CourseCategory(
            name='Computer Science',
            description='CS courses'
        )
        db.session.add(category)
        db.session.commit()
        category_id = category.id
        return category_id


@pytest.fixture
def teacher_with_courses(app, sample_teacher, sample_category):
    """Create a teacher with associated courses"""
    with app.app_context():
        teacher = Teacher.query.get(sample_teacher)
        category = CourseCategory.query.get(sample_category)
        
        course1 = Course(
            code='CS101',
            name='Introduction to Programming',
            description='Basic programming concepts',
            credits=3,
            capacity=30,
            teacher_id=teacher.id,
            category_id=category.id
        )
        course2 = Course(
            code='CS201',
            name='Data Structures',
            description='Advanced data structures',
            credits=4,
            capacity=25,
            teacher_id=teacher.id,
            category_id=category.id
        )
        
        db.session.add(course1)
        db.session.add(course2)
        db.session.commit()
        
        return sample_teacher


class TestTeacherCreation:
    """Test teacher creation functionality"""
    
    def test_create_teacher_as_admin(self, client, admin_token):
        """Test that admin can create a teacher"""
        response = client.post(
            '/api/teachers',
            json={
                'name': 'Dr. Jane Doe',
                'email': 'jane.doe@university.edu',
                'phone': '555-1234',
                'department': 'Mathematics',
                'title': 'Associate Professor',
                'bio': 'Expert in calculus'
            },
            headers={'Authorization': f'Bearer {admin_token}'}
        )
        
        assert response.status_code == 201
        data = response.get_json()
        assert data['message'] == 'Teacher created successfully'
        assert data['teacher']['name'] == 'Dr. Jane Doe'
        assert data['teacher']['email'] == 'jane.doe@university.edu'
        assert data['teacher']['department'] == 'Mathematics'
    
    def test_create_teacher_minimal_fields(self, client, admin_token):
        """Test creating teacher with only required fields"""
        response = client.post(
            '/api/teachers',
            json={
                'name': 'Dr. Bob Wilson',
                'email': 'bob.wilson@university.edu'
            },
            headers={'Authorization': f'Bearer {admin_token}'}
        )
        
        assert response.status_code == 201
        data = response.get_json()
        assert data['teacher']['name'] == 'Dr. Bob Wilson'
        assert data['teacher']['email'] == 'bob.wilson@university.edu'
        assert data['teacher']['phone'] is None
        assert data['teacher']['department'] is None
    
    def test_create_teacher_missing_name(self, client, admin_token):
        """Test that creating teacher without name fails"""
        response = client.post(
            '/api/teachers',
            json={'email': 'test@university.edu'},
            headers={'Authorization': f'Bearer {admin_token}'}
        )
        
        assert response.status_code == 400
        data = response.get_json()
        assert data['error']['code'] == 'MISSING_FIELD'
    
    def test_create_teacher_missing_email(self, client, admin_token):
        """Test that creating teacher without email fails"""
        response = client.post(
            '/api/teachers',
            json={'name': 'Dr. Test'},
            headers={'Authorization': f'Bearer {admin_token}'}
        )
        
        assert response.status_code == 400
        data = response.get_json()
        assert data['error']['code'] == 'MISSING_FIELD'
    
    def test_create_teacher_invalid_email(self, client, admin_token):
        """Test that creating teacher with invalid email fails"""
        response = client.post(
            '/api/teachers',
            json={
                'name': 'Dr. Test',
                'email': 'invalid-email'
            },
            headers={'Authorization': f'Bearer {admin_token}'}
        )
        
        assert response.status_code == 400
        data = response.get_json()
        assert data['error']['code'] == 'INVALID_EMAIL'
    
    def test_create_teacher_duplicate_email(self, client, admin_token, sample_teacher):
        """Test that creating teacher with duplicate email fails"""
        response = client.post(
            '/api/teachers',
            json={
                'name': 'Dr. Another Person',
                'email': 'john.smith@university.edu'
            },
            headers={'Authorization': f'Bearer {admin_token}'}
        )
        
        assert response.status_code == 409
        data = response.get_json()
        assert data['error']['code'] == 'EMAIL_EXISTS'


class TestTeacherRetrieval:
    """Test teacher retrieval functionality"""
    
    def test_get_all_teachers(self, client, sample_teacher):
        """Test getting all teachers"""
        response = client.get('/api/teachers')
        
        assert response.status_code == 200
        data = response.get_json()
        assert 'teachers' in data
        assert data['count'] >= 1
        assert any(t['name'] == 'Dr. John Smith' for t in data['teachers'])
    
    def test_get_teacher_by_id(self, client, sample_teacher):
        """Test getting a specific teacher by ID"""
        response = client.get(f'/api/teachers/{sample_teacher}')
        
        assert response.status_code == 200
        data = response.get_json()
        assert data['teacher']['name'] == 'Dr. John Smith'
        assert data['teacher']['email'] == 'john.smith@university.edu'
        assert data['teacher']['department'] == 'Computer Science'
    
    def test_get_teacher_with_courses(self, client, teacher_with_courses):
        """Test getting teacher details includes their courses"""
        response = client.get(f'/api/teachers/{teacher_with_courses}')
        
        assert response.status_code == 200
        data = response.get_json()
        assert 'courses' in data['teacher']
        assert len(data['teacher']['courses']) == 2
        course_codes = [c['code'] for c in data['teacher']['courses']]
        assert 'CS101' in course_codes
        assert 'CS201' in course_codes
    
    def test_get_nonexistent_teacher(self, client):
        """Test getting a teacher that doesn't exist"""
        response = client.get('/api/teachers/99999')
        
        assert response.status_code == 404
        data = response.get_json()
        assert data['error']['code'] == 'TEACHER_NOT_FOUND'


class TestTeacherUpdate:
    """Test teacher update functionality"""
    
    def test_update_teacher_as_admin(self, client, admin_token, sample_teacher):
        """Test that admin can update a teacher"""
        response = client.put(
            f'/api/teachers/{sample_teacher}',
            json={
                'name': 'Dr. John Smith Jr.',
                'phone': '999-8888',
                'title': 'Distinguished Professor'
            },
            headers={'Authorization': f'Bearer {admin_token}'}
        )
        
        assert response.status_code == 200
        data = response.get_json()
        assert data['message'] == 'Teacher updated successfully'
        assert data['teacher']['name'] == 'Dr. John Smith Jr.'
        assert data['teacher']['phone'] == '999-8888'
        assert data['teacher']['title'] == 'Distinguished Professor'
        # Email should remain unchanged
        assert data['teacher']['email'] == 'john.smith@university.edu'
    
    def test_update_teacher_email(self, client, admin_token, sample_teacher):
        """Test updating teacher email"""
        response = client.put(
            f'/api/teachers/{sample_teacher}',
            json={'email': 'j.smith@university.edu'},
            headers={'Authorization': f'Bearer {admin_token}'}
        )
        
        assert response.status_code == 200
        data = response.get_json()
        assert data['teacher']['email'] == 'j.smith@university.edu'
    
    def test_update_teacher_invalid_email(self, client, admin_token, sample_teacher):
        """Test updating teacher with invalid email fails"""
        response = client.put(
            f'/api/teachers/{sample_teacher}',
            json={'email': 'invalid-email'},
            headers={'Authorization': f'Bearer {admin_token}'}
        )
        
        assert response.status_code == 400
        data = response.get_json()
        assert data['error']['code'] == 'INVALID_EMAIL'
    
    def test_update_nonexistent_teacher(self, client, admin_token):
        """Test updating a teacher that doesn't exist"""
        response = client.put(
            '/api/teachers/99999',
            json={'name': 'Test'},
            headers={'Authorization': f'Bearer {admin_token}'}
        )
        
        assert response.status_code == 404
        data = response.get_json()
        assert data['error']['code'] == 'TEACHER_NOT_FOUND'


class TestTeacherDeletion:
    """Test teacher deletion functionality"""
    
    def test_delete_teacher_as_admin(self, client, admin_token, sample_teacher):
        """Test that admin can delete a teacher"""
        response = client.delete(
            f'/api/teachers/{sample_teacher}',
            headers={'Authorization': f'Bearer {admin_token}'}
        )
        
        assert response.status_code == 200
        data = response.get_json()
        assert data['message'] == 'Teacher deleted successfully'
        
        # Verify teacher is deleted
        verify_response = client.get(f'/api/teachers/{sample_teacher}')
        assert verify_response.status_code == 404
    
    def test_delete_teacher_with_courses(self, client, admin_token, teacher_with_courses):
        """Test deleting a teacher with associated courses"""
        # Get courses before deletion
        response = client.get(f'/api/teachers/{teacher_with_courses}')
        assert response.status_code == 200
        
        # Delete teacher
        delete_response = client.delete(
            f'/api/teachers/{teacher_with_courses}',
            headers={'Authorization': f'Bearer {admin_token}'}
        )
        
        assert delete_response.status_code == 200
        
        # Verify teacher is deleted
        verify_response = client.get(f'/api/teachers/{teacher_with_courses}')
        assert verify_response.status_code == 404
    
    def test_delete_nonexistent_teacher(self, client, admin_token):
        """Test deleting a teacher that doesn't exist"""
        response = client.delete(
            '/api/teachers/99999',
            headers={'Authorization': f'Bearer {admin_token}'}
        )
        
        assert response.status_code == 404
        data = response.get_json()
        assert data['error']['code'] == 'TEACHER_NOT_FOUND'


class TestTeacherPermissions:
    """Test permission control for teacher operations"""
    
    def test_create_teacher_as_student_denied(self, client, student_token):
        """Test that student cannot create a teacher"""
        response = client.post(
            '/api/teachers',
            json={
                'name': 'Dr. Test',
                'email': 'test@university.edu'
            },
            headers={'Authorization': f'Bearer {student_token}'}
        )
        
        assert response.status_code == 403
        data = response.get_json()
        assert data['error']['code'] == 'ADMIN_REQUIRED'
    
    def test_update_teacher_as_student_denied(self, client, student_token, sample_teacher):
        """Test that student cannot update a teacher"""
        response = client.put(
            f'/api/teachers/{sample_teacher}',
            json={'name': 'Updated Name'},
            headers={'Authorization': f'Bearer {student_token}'}
        )
        
        assert response.status_code == 403
        data = response.get_json()
        assert data['error']['code'] == 'ADMIN_REQUIRED'
    
    def test_delete_teacher_as_student_denied(self, client, student_token, sample_teacher):
        """Test that student cannot delete a teacher"""
        response = client.delete(
            f'/api/teachers/{sample_teacher}',
            headers={'Authorization': f'Bearer {student_token}'}
        )
        
        assert response.status_code == 403
        data = response.get_json()
        assert data['error']['code'] == 'ADMIN_REQUIRED'
    
    def test_create_teacher_without_token_denied(self, client):
        """Test that unauthenticated user cannot create a teacher"""
        response = client.post(
            '/api/teachers',
            json={
                'name': 'Dr. Test',
                'email': 'test@university.edu'
            }
        )
        
        assert response.status_code == 401
    
    def test_update_teacher_without_token_denied(self, client, sample_teacher):
        """Test that unauthenticated user cannot update a teacher"""
        response = client.put(
            f'/api/teachers/{sample_teacher}',
            json={'name': 'Updated Name'}
        )
        
        assert response.status_code == 401
    
    def test_delete_teacher_without_token_denied(self, client, sample_teacher):
        """Test that unauthenticated user cannot delete a teacher"""
        response = client.delete(f'/api/teachers/{sample_teacher}')
        
        assert response.status_code == 401


class TestTeacherCourseRelationship:
    """Test teacher-course relationship functionality"""
    
    def test_teacher_courses_empty_initially(self, client, sample_teacher):
        """Test that a new teacher has no courses initially"""
        response = client.get(f'/api/teachers/{sample_teacher}')
        
        assert response.status_code == 200
        data = response.get_json()
        assert 'courses' in data['teacher']
        assert len(data['teacher']['courses']) == 0
    
    def test_teacher_courses_list_populated(self, client, teacher_with_courses):
        """Test that teacher's course list is populated correctly"""
        response = client.get(f'/api/teachers/{teacher_with_courses}')
        
        assert response.status_code == 200
        data = response.get_json()
        assert len(data['teacher']['courses']) == 2
        
        # Verify course details are included
        for course in data['teacher']['courses']:
            assert 'code' in course
            assert 'name' in course
            assert 'credits' in course
            assert course['teacher_id'] == teacher_with_courses


class TestTeacherUserLinking:
    """Test user-teacher linking functionality"""
    
    def test_link_user_to_teacher_as_admin(self, client, admin_token, app):
        """Test that admin can link a user to a teacher"""
        with app.app_context():
            # Create a teacher
            teacher = Teacher(
                name='Dr. Test Teacher',
                email='test.teacher@university.edu'
            )
            db.session.add(teacher)
            db.session.commit()
            teacher_id = teacher.id
            
            # Create a user
            user = User(
                username='teacher_user',
                email='teacher.user@test.com',
                role='student'
            )
            user.set_password('password123')
            db.session.add(user)
            db.session.commit()
            user_id = user.id
        
        # Link user to teacher
        response = client.post(
            f'/api/teachers/{teacher_id}/link-user',
            json={'user_id': user_id},
            headers={'Authorization': f'Bearer {admin_token}'}
        )
        
        assert response.status_code == 200
        data = response.get_json()
        assert data['message'] == 'User linked to teacher successfully'
        assert data['teacher']['user_id'] == user_id
        
        # Verify user role was changed to teacher
        with app.app_context():
            user = User.query.get(user_id)
            assert user.role == 'teacher'
    
    def test_link_user_missing_user_id(self, client, admin_token, sample_teacher):
        """Test that linking without user_id fails"""
        # Test with empty JSON body
        response = client.post(
            f'/api/teachers/{sample_teacher}/link-user',
            json={},
            headers={'Authorization': f'Bearer {admin_token}'}
        )
        
        assert response.status_code == 400
        data = response.get_json()
        # Empty JSON body should still be processed and check for missing user_id
        assert data['error']['code'] == 'MISSING_FIELD'
    
    def test_link_user_nonexistent_teacher(self, client, admin_token, app):
        """Test that linking to nonexistent teacher fails"""
        with app.app_context():
            user = User(
                username='test_user',
                email='test@test.com',
                role='student'
            )
            user.set_password('password123')
            db.session.add(user)
            db.session.commit()
            user_id = user.id
        
        response = client.post(
            '/api/teachers/99999/link-user',
            json={'user_id': user_id},
            headers={'Authorization': f'Bearer {admin_token}'}
        )
        
        assert response.status_code == 404
        data = response.get_json()
        assert data['error']['code'] == 'TEACHER_NOT_FOUND'
    
    def test_link_user_nonexistent_user(self, client, admin_token, sample_teacher):
        """Test that linking nonexistent user fails"""
        response = client.post(
            f'/api/teachers/{sample_teacher}/link-user',
            json={'user_id': 99999},
            headers={'Authorization': f'Bearer {admin_token}'}
        )
        
        assert response.status_code == 404
        data = response.get_json()
        assert data['error']['code'] == 'USER_NOT_FOUND'
    
    def test_link_user_already_linked_teacher(self, client, admin_token, app):
        """Test that linking to teacher that already has a user fails"""
        with app.app_context():
            # Create a teacher with a linked user
            user1 = User(
                username='user1',
                email='user1@test.com',
                role='teacher'
            )
            user1.set_password('password123')
            db.session.add(user1)
            db.session.commit()
            
            teacher = Teacher(
                name='Dr. Linked Teacher',
                email='linked@university.edu',
                user_id=user1.id
            )
            db.session.add(teacher)
            db.session.commit()
            teacher_id = teacher.id
            
            # Create another user
            user2 = User(
                username='user2',
                email='user2@test.com',
                role='student'
            )
            user2.set_password('password123')
            db.session.add(user2)
            db.session.commit()
            user2_id = user2.id
        
        # Try to link second user to same teacher
        response = client.post(
            f'/api/teachers/{teacher_id}/link-user',
            json={'user_id': user2_id},
            headers={'Authorization': f'Bearer {admin_token}'}
        )
        
        assert response.status_code == 409
        data = response.get_json()
        assert data['error']['code'] == 'TEACHER_ALREADY_LINKED'
    
    def test_link_user_already_has_teacher_profile(self, client, admin_token, app):
        """Test that linking user who already has a teacher profile fails"""
        with app.app_context():
            # Create a user with a teacher profile
            user = User(
                username='teacher_user',
                email='teacher@test.com',
                role='teacher'
            )
            user.set_password('password123')
            db.session.add(user)
            db.session.commit()
            
            teacher1 = Teacher(
                name='Dr. First Teacher',
                email='first@university.edu',
                user_id=user.id
            )
            db.session.add(teacher1)
            db.session.commit()
            user_id = user.id
            
            # Create another teacher
            teacher2 = Teacher(
                name='Dr. Second Teacher',
                email='second@university.edu'
            )
            db.session.add(teacher2)
            db.session.commit()
            teacher2_id = teacher2.id
        
        # Try to link user to second teacher
        response = client.post(
            f'/api/teachers/{teacher2_id}/link-user',
            json={'user_id': user_id},
            headers={'Authorization': f'Bearer {admin_token}'}
        )
        
        assert response.status_code == 409
        data = response.get_json()
        assert data['error']['code'] == 'USER_ALREADY_LINKED'
    
    def test_link_user_as_student_denied(self, client, student_token, sample_teacher, app):
        """Test that student cannot link user to teacher"""
        with app.app_context():
            user = User(
                username='test_user',
                email='test@test.com',
                role='student'
            )
            user.set_password('password123')
            db.session.add(user)
            db.session.commit()
            user_id = user.id
        
        response = client.post(
            f'/api/teachers/{sample_teacher}/link-user',
            json={'user_id': user_id},
            headers={'Authorization': f'Bearer {student_token}'}
        )
        
        assert response.status_code == 403
        data = response.get_json()
        assert data['error']['code'] == 'ADMIN_REQUIRED'


class TestTeacherUserUnlinking:
    """Test user-teacher unlinking functionality"""
    
    def test_unlink_user_from_teacher_as_admin(self, client, admin_token, app):
        """Test that admin can unlink a user from a teacher"""
        with app.app_context():
            # Create a user
            user = User(
                username='teacher_user',
                email='teacher@test.com',
                role='teacher'
            )
            user.set_password('password123')
            db.session.add(user)
            db.session.commit()
            
            # Create a teacher linked to the user
            teacher = Teacher(
                name='Dr. Linked Teacher',
                email='linked@university.edu',
                user_id=user.id
            )
            db.session.add(teacher)
            db.session.commit()
            teacher_id = teacher.id
            user_id = user.id
        
        # Unlink user from teacher
        response = client.delete(
            f'/api/teachers/{teacher_id}/unlink-user',
            headers={'Authorization': f'Bearer {admin_token}'}
        )
        
        assert response.status_code == 200
        data = response.get_json()
        assert data['message'] == 'User unlinked from teacher successfully'
        assert data['teacher']['user_id'] is None
        
        # Verify user role was changed back to student
        with app.app_context():
            user = User.query.get(user_id)
            assert user.role == 'student'
    
    def test_unlink_user_nonexistent_teacher(self, client, admin_token):
        """Test that unlinking from nonexistent teacher fails"""
        response = client.delete(
            '/api/teachers/99999/unlink-user',
            headers={'Authorization': f'Bearer {admin_token}'}
        )
        
        assert response.status_code == 404
        data = response.get_json()
        assert data['error']['code'] == 'TEACHER_NOT_FOUND'
    
    def test_unlink_user_no_linked_user(self, client, admin_token, sample_teacher):
        """Test that unlinking when no user is linked fails"""
        response = client.delete(
            f'/api/teachers/{sample_teacher}/unlink-user',
            headers={'Authorization': f'Bearer {admin_token}'}
        )
        
        assert response.status_code == 400
        data = response.get_json()
        assert data['error']['code'] == 'NO_LINKED_USER'
    
    def test_unlink_user_as_student_denied(self, client, student_token, app):
        """Test that student cannot unlink user from teacher"""
        with app.app_context():
            # Create a user
            user = User(
                username='teacher_user',
                email='teacher@test.com',
                role='teacher'
            )
            user.set_password('password123')
            db.session.add(user)
            db.session.commit()
            
            # Create a teacher linked to the user
            teacher = Teacher(
                name='Dr. Linked Teacher',
                email='linked@university.edu',
                user_id=user.id
            )
            db.session.add(teacher)
            db.session.commit()
            teacher_id = teacher.id
        
        response = client.delete(
            f'/api/teachers/{teacher_id}/unlink-user',
            headers={'Authorization': f'Bearer {student_token}'}
        )
        
        assert response.status_code == 403
        data = response.get_json()
        assert data['error']['code'] == 'ADMIN_REQUIRED'
