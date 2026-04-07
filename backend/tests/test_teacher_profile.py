"""
Unit tests for teacher profile management functionality.
Tests teacher profile retrieval and updates.
"""
import pytest
from app import db
from app.models.user import User
from app.models.teacher import Teacher
from flask_jwt_extended import create_access_token


@pytest.fixture
def teacher_user_with_profile(app):
    """Create a teacher user with linked teacher profile"""
    with app.app_context():
        # Create teacher profile
        teacher = Teacher(
            name='Dr. Alice Johnson',
            email='alice.johnson@university.edu',
            phone='555-1234',
            department='Computer Science',
            title='Professor',
            bio='Experienced computer science professor'
        )
        db.session.add(teacher)
        db.session.flush()
        
        # Create user account linked to teacher
        user = User(
            username='teacher_alice',
            email='alice.johnson@university.edu',
            role='teacher',
            full_name='Dr. Alice Johnson'
        )
        user.set_password('password123')
        user.teacher_profile = teacher
        db.session.add(user)
        db.session.commit()
        
        return user.id, teacher.id


@pytest.fixture
def teacher_token(app, teacher_user_with_profile):
    """Create JWT token for teacher user"""
    with app.app_context():
        user_id, _ = teacher_user_with_profile
        return create_access_token(identity=str(user_id), additional_claims={'role': 'teacher'})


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
        return create_access_token(identity=str(student.id))


class TestTeacherProfileRetrieval:
    """Test teacher profile retrieval functionality"""
    
    def test_get_teacher_profile_success(self, client, teacher_token):
        """Test successfully retrieving teacher profile"""
        response = client.get(
            '/api/teacher/profile',
            headers={'Authorization': f'Bearer {teacher_token}'}
        )
        
        assert response.status_code == 200
        data = response.get_json()
        
        # Verify structure
        assert 'teacher' in data
        assert 'user' in data
        
        # Verify teacher data
        assert data['teacher']['name'] == 'Dr. Alice Johnson'
        assert data['teacher']['email'] == 'alice.johnson@university.edu'
        assert data['teacher']['phone'] == '555-1234'
        assert data['teacher']['department'] == 'Computer Science'
        assert data['teacher']['title'] == 'Professor'
        assert data['teacher']['bio'] == 'Experienced computer science professor'
        
        # Verify user data
        assert data['user']['username'] == 'teacher_alice'
        assert data['user']['email'] == 'alice.johnson@university.edu'
        assert data['user']['role'] == 'teacher'
        assert data['user']['full_name'] == 'Dr. Alice Johnson'
    
    def test_get_teacher_profile_without_token(self, client):
        """Test that unauthenticated user cannot access profile"""
        response = client.get('/api/teacher/profile')
        
        assert response.status_code == 401
    
    def test_get_teacher_profile_as_student(self, client, student_token):
        """Test that student cannot access teacher profile endpoint"""
        response = client.get(
            '/api/teacher/profile',
            headers={'Authorization': f'Bearer {student_token}'}
        )
        
        assert response.status_code == 403
        data = response.get_json()
        assert data['error']['code'] == 'TEACHER_REQUIRED'
    
    def test_get_teacher_profile_without_teacher_profile(self, client, app):
        """Test getting profile when user has no teacher profile"""
        with app.app_context():
            # Create teacher user without teacher profile
            user = User(
                username='teacher_no_profile',
                email='noprofile@test.com',
                role='teacher'
            )
            user.set_password('password123')
            db.session.add(user)
            db.session.commit()
            
            token = create_access_token(identity=str(user.id))
        
        response = client.get(
            '/api/teacher/profile',
            headers={'Authorization': f'Bearer {token}'}
        )
        
        assert response.status_code == 404
        data = response.get_json()
        assert data['error']['code'] == 'TEACHER_PROFILE_NOT_FOUND'


class TestTeacherProfileUpdate:
    """Test teacher profile update functionality"""
    
    def test_update_teacher_name(self, client, teacher_token, app):
        """Test updating teacher name"""
        response = client.put(
            '/api/teacher/profile',
            json={'name': 'Dr. Alice M. Johnson'},
            headers={'Authorization': f'Bearer {teacher_token}'}
        )
        
        assert response.status_code == 200
        data = response.get_json()
        assert data['message'] == 'Profile updated successfully'
        assert data['profile']['teacher']['name'] == 'Dr. Alice M. Johnson'
        # Verify user full_name is synced
        assert data['profile']['user']['full_name'] == 'Dr. Alice M. Johnson'
    
    def test_update_teacher_email(self, client, teacher_token, app):
        """Test updating teacher email"""
        response = client.put(
            '/api/teacher/profile',
            json={'email': 'alice.new@university.edu'},
            headers={'Authorization': f'Bearer {teacher_token}'}
        )
        
        assert response.status_code == 200
        data = response.get_json()
        assert data['profile']['teacher']['email'] == 'alice.new@university.edu'
        # Verify user email is synced
        assert data['profile']['user']['email'] == 'alice.new@university.edu'
    
    def test_update_teacher_phone(self, client, teacher_token):
        """Test updating teacher phone"""
        response = client.put(
            '/api/teacher/profile',
            json={'phone': '555-9999'},
            headers={'Authorization': f'Bearer {teacher_token}'}
        )
        
        assert response.status_code == 200
        data = response.get_json()
        assert data['profile']['teacher']['phone'] == '555-9999'
    
    def test_update_teacher_department(self, client, teacher_token):
        """Test updating teacher department"""
        response = client.put(
            '/api/teacher/profile',
            json={'department': 'Software Engineering'},
            headers={'Authorization': f'Bearer {teacher_token}'}
        )
        
        assert response.status_code == 200
        data = response.get_json()
        assert data['profile']['teacher']['department'] == 'Software Engineering'
    
    def test_update_teacher_title(self, client, teacher_token):
        """Test updating teacher title"""
        response = client.put(
            '/api/teacher/profile',
            json={'title': 'Associate Professor'},
            headers={'Authorization': f'Bearer {teacher_token}'}
        )
        
        assert response.status_code == 200
        data = response.get_json()
        assert data['profile']['teacher']['title'] == 'Associate Professor'
    
    def test_update_teacher_bio(self, client, teacher_token):
        """Test updating teacher bio"""
        new_bio = 'Professor with 15 years of experience in computer science education'
        response = client.put(
            '/api/teacher/profile',
            json={'bio': new_bio},
            headers={'Authorization': f'Bearer {teacher_token}'}
        )
        
        assert response.status_code == 200
        data = response.get_json()
        assert data['profile']['teacher']['bio'] == new_bio
    
    def test_update_multiple_fields(self, client, teacher_token):
        """Test updating multiple fields at once"""
        response = client.put(
            '/api/teacher/profile',
            json={
                'name': 'Dr. Alice Marie Johnson',
                'phone': '555-7777',
                'department': 'AI Research',
                'title': 'Senior Professor',
                'bio': 'Leading AI researcher'
            },
            headers={'Authorization': f'Bearer {teacher_token}'}
        )
        
        assert response.status_code == 200
        data = response.get_json()
        assert data['profile']['teacher']['name'] == 'Dr. Alice Marie Johnson'
        assert data['profile']['teacher']['phone'] == '555-7777'
        assert data['profile']['teacher']['department'] == 'AI Research'
        assert data['profile']['teacher']['title'] == 'Senior Professor'
        assert data['profile']['teacher']['bio'] == 'Leading AI researcher'
    
    def test_update_empty_name(self, client, teacher_token):
        """Test that empty name is rejected"""
        response = client.put(
            '/api/teacher/profile',
            json={'name': ''},
            headers={'Authorization': f'Bearer {teacher_token}'}
        )
        
        assert response.status_code == 400
        data = response.get_json()
        assert data['error']['code'] == 'INVALID_NAME'
    
    def test_update_invalid_email_format(self, client, teacher_token):
        """Test that invalid email format is rejected"""
        response = client.put(
            '/api/teacher/profile',
            json={'email': 'invalid-email'},
            headers={'Authorization': f'Bearer {teacher_token}'}
        )
        
        assert response.status_code == 400
        data = response.get_json()
        assert data['error']['code'] == 'INVALID_EMAIL_FORMAT'
    
    def test_update_empty_email(self, client, teacher_token):
        """Test that empty email is rejected"""
        response = client.put(
            '/api/teacher/profile',
            json={'email': ''},
            headers={'Authorization': f'Bearer {teacher_token}'}
        )
        
        assert response.status_code == 400
        data = response.get_json()
        assert data['error']['code'] == 'INVALID_EMAIL'
    
    def test_update_duplicate_email_in_teachers(self, client, teacher_token, app):
        """Test that duplicate email in teachers table is rejected"""
        with app.app_context():
            # Create another teacher with different email
            other_teacher = Teacher(
                name='Dr. Bob Smith',
                email='bob.smith@university.edu',
                department='Mathematics'
            )
            db.session.add(other_teacher)
            db.session.commit()
        
        response = client.put(
            '/api/teacher/profile',
            json={'email': 'bob.smith@university.edu'},
            headers={'Authorization': f'Bearer {teacher_token}'}
        )
        
        assert response.status_code == 409
        data = response.get_json()
        assert data['error']['code'] == 'EMAIL_ALREADY_EXISTS'
    
    def test_update_duplicate_email_in_users(self, client, teacher_token, app):
        """Test that duplicate email in users table is rejected"""
        with app.app_context():
            # Create another user with different email
            other_user = User(
                username='other_user',
                email='other@test.com',
                role='student'
            )
            other_user.set_password('password123')
            db.session.add(other_user)
            db.session.commit()
        
        response = client.put(
            '/api/teacher/profile',
            json={'email': 'other@test.com'},
            headers={'Authorization': f'Bearer {teacher_token}'}
        )
        
        assert response.status_code == 409
        data = response.get_json()
        assert data['error']['code'] == 'EMAIL_ALREADY_EXISTS'
    
    def test_update_same_email(self, client, teacher_token):
        """Test that updating to same email is allowed"""
        response = client.put(
            '/api/teacher/profile',
            json={'email': 'alice.johnson@university.edu'},
            headers={'Authorization': f'Bearer {teacher_token}'}
        )
        
        assert response.status_code == 200
    
    def test_update_profile_without_token(self, client):
        """Test that unauthenticated user cannot update profile"""
        response = client.put(
            '/api/teacher/profile',
            json={'name': 'New Name'}
        )
        
        assert response.status_code == 401
    
    def test_update_profile_as_student(self, client, student_token):
        """Test that student cannot update teacher profile"""
        response = client.put(
            '/api/teacher/profile',
            json={'name': 'New Name'},
            headers={'Authorization': f'Bearer {student_token}'}
        )
        
        assert response.status_code == 403
        data = response.get_json()
        assert data['error']['code'] == 'TEACHER_REQUIRED'
    
    def test_update_profile_empty_body(self, client, teacher_token):
        """Test updating profile with empty request body"""
        response = client.put(
            '/api/teacher/profile',
            json={},
            headers={'Authorization': f'Bearer {teacher_token}'}
        )
        
        # Should succeed but not change anything
        assert response.status_code == 200
    
    def test_update_profile_without_teacher_profile(self, client, app):
        """Test updating profile when user has no teacher profile"""
        with app.app_context():
            # Create teacher user without teacher profile
            user = User(
                username='teacher_no_profile',
                email='noprofile@test.com',
                role='teacher'
            )
            user.set_password('password123')
            db.session.add(user)
            db.session.commit()
            
            token = create_access_token(identity=str(user.id))
        
        response = client.put(
            '/api/teacher/profile',
            json={'name': 'New Name'},
            headers={'Authorization': f'Bearer {token}'}
        )
        
        assert response.status_code == 404
        data = response.get_json()
        assert data['error']['code'] == 'TEACHER_PROFILE_NOT_FOUND'
    
    def test_update_clear_optional_fields(self, client, teacher_token):
        """Test clearing optional fields by setting to empty string"""
        response = client.put(
            '/api/teacher/profile',
            json={
                'phone': '',
                'bio': ''
            },
            headers={'Authorization': f'Bearer {teacher_token}'}
        )
        
        assert response.status_code == 200
        data = response.get_json()
        assert data['profile']['teacher']['phone'] is None
        assert data['profile']['teacher']['bio'] is None
