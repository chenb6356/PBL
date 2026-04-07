"""
Integration tests for teacher login functionality.
Tests the complete teacher login workflow including authentication,
token generation, and data structure validation.

Validates Requirements: 2.1, 2.2, 2.3
"""
import pytest
import jwt
from app import db
from app.models.user import User
from app.models.teacher import Teacher
from app.config import TestingConfig


class TestTeacherLoginIntegration:
    """Integration tests for teacher login workflow"""
    
    def test_teacher_login_complete_workflow(self, client, app):
        """
        Test complete teacher login workflow from account creation to successful login.
        Validates Requirements: 2.1, 2.2, 2.3
        """
        with app.app_context():
            # Step 1: Create teacher profile
            teacher = Teacher(
                name='Dr. Integration Test',
                email='integration.test@university.edu',
                phone='555-9999',
                department='Computer Science',
                title='Professor',
                bio='Integration test teacher'
            )
            db.session.add(teacher)
            db.session.flush()
            
            # Step 2: Create user account linked to teacher
            user = User(
                username='teacher_integration',
                email='integration.test@university.edu',
                role='teacher'
            )
            user.set_password('SecurePass123!')
            user.teacher_profile = teacher
            db.session.add(user)
            db.session.commit()
        
        # Step 3: Attempt login with correct credentials
        login_response = client.post('/api/auth/login', json={
            'username': 'teacher_integration',
            'password': 'SecurePass123!'
        })
        
        # Verify login successful
        assert login_response.status_code == 200
        login_data = login_response.get_json()
        
        # Validate response structure (Requirement 2.2)
        assert 'access_token' in login_data
        assert 'user' in login_data
        assert 'teacher_profile' in login_data
        
        # Validate user information
        assert login_data['user']['username'] == 'teacher_integration'
        assert login_data['user']['email'] == 'integration.test@university.edu'
        assert login_data['user']['role'] == 'teacher'
        
        # Validate teacher profile information (Requirement 2.2)
        assert login_data['teacher_profile'] is not None
        assert login_data['teacher_profile']['name'] == 'Dr. Integration Test'
        assert login_data['teacher_profile']['email'] == 'integration.test@university.edu'
        assert login_data['teacher_profile']['department'] == 'Computer Science'
        assert login_data['teacher_profile']['title'] == 'Professor'
        
        # Step 4: Validate JWT token contains teacher role (Requirement 2.3)
        token = login_data['access_token']
        
        # Decode token to verify claims
        with app.app_context():
            decoded = jwt.decode(
                token,
                TestingConfig.JWT_SECRET_KEY,
                algorithms=['HS256']
            )
            
            # Verify token contains user identity
            assert 'sub' in decoded
            
            # Verify token can be used for authentication
            verify_response = client.get(
                '/api/teacher/courses',
                headers={'Authorization': f'Bearer {token}'}
            )
            assert verify_response.status_code == 200
    
    def test_teacher_login_invalid_credentials(self, client, app):
        """
        Test that teacher login fails with invalid credentials.
        Validates Requirement: 2.1
        """
        with app.app_context():
            # Create teacher user
            teacher = Teacher(
                name='Dr. Test Teacher',
                email='test.teacher@university.edu'
            )
            db.session.add(teacher)
            db.session.flush()
            
            user = User(
                username='teacher_test',
                email='test.teacher@university.edu',
                role='teacher'
            )
            user.set_password('CorrectPassword123')
            user.teacher_profile = teacher
            db.session.add(user)
            db.session.commit()
        
        # Attempt login with wrong password
        response = client.post('/api/auth/login', json={
            'username': 'teacher_test',
            'password': 'WrongPassword'
        })
        
        assert response.status_code == 401
        data = response.get_json()
        assert 'error' in data
    
    def test_teacher_login_without_teacher_profile(self, client, app):
        """
        Test login for user with teacher role but no teacher profile.
        Should still succeed but teacher_profile should not be in response.
        Validates Requirement: 2.2
        """
        with app.app_context():
            # Create user with teacher role but no profile
            user = User(
                username='teacher_no_profile',
                email='no.profile@test.com',
                role='teacher'
            )
            user.set_password('Password123')
            db.session.add(user)
            db.session.commit()
        
        # Login
        response = client.post('/api/auth/login', json={
            'username': 'teacher_no_profile',
            'password': 'Password123'
        })
        
        assert response.status_code == 200
        data = response.get_json()
        
        # Should have user info but no teacher profile in response
        assert data['user']['role'] == 'teacher'
        assert 'teacher_profile' not in data
    
    def test_student_login_no_teacher_data(self, client, app):
        """
        Test that student login does not return teacher profile data.
        Validates Requirement: 2.2
        """
        with app.app_context():
            # Create student user
            user = User(
                username='student_test',
                email='student@test.com',
                role='student'
            )
            user.set_password('Password123')
            db.session.add(user)
            db.session.commit()
        
        # Login as student
        response = client.post('/api/auth/login', json={
            'username': 'student_test',
            'password': 'Password123'
        })
        
        assert response.status_code == 200
        data = response.get_json()
        
        # Should have user info but teacher_profile should not be in response
        assert data['user']['role'] == 'student'
        assert 'teacher_profile' not in data
    
    def test_teacher_token_authentication(self, client, app):
        """
        Test that teacher token can be used to access teacher endpoints.
        Validates Requirements: 2.3, 2.4
        """
        with app.app_context():
            # Create teacher user
            teacher = Teacher(
                name='Dr. Auth Test',
                email='auth.test@university.edu'
            )
            db.session.add(teacher)
            db.session.flush()
            
            user = User(
                username='teacher_auth',
                email='auth.test@university.edu',
                role='teacher'
            )
            user.set_password('Password123')
            user.teacher_profile = teacher
            db.session.add(user)
            db.session.commit()
        
        # Login
        login_response = client.post('/api/auth/login', json={
            'username': 'teacher_auth',
            'password': 'Password123'
        })
        
        assert login_response.status_code == 200
        token = login_response.get_json()['access_token']
        
        # Use token to access teacher endpoint
        courses_response = client.get(
            '/api/teacher/courses',
            headers={'Authorization': f'Bearer {token}'}
        )
        
        assert courses_response.status_code == 200
        
        # Use token to access teacher profile endpoint
        profile_response = client.get(
            '/api/teacher/profile',
            headers={'Authorization': f'Bearer {token}'}
        )
        
        assert profile_response.status_code == 200
    
    def test_teacher_token_rejected_for_student_role(self, client, app):
        """
        Test that student token cannot access teacher endpoints.
        Validates Requirement: 2.5
        """
        with app.app_context():
            # Create student user
            user = User(
                username='student_reject',
                email='student.reject@test.com',
                role='student'
            )
            user.set_password('Password123')
            db.session.add(user)
            db.session.commit()
        
        # Login as student
        login_response = client.post('/api/auth/login', json={
            'username': 'student_reject',
            'password': 'Password123'
        })
        
        assert login_response.status_code == 200
        token = login_response.get_json()['access_token']
        
        # Try to access teacher endpoint with student token
        response = client.get(
            '/api/teacher/courses',
            headers={'Authorization': f'Bearer {token}'}
        )
        
        assert response.status_code == 403
        data = response.get_json()
        assert data['error']['code'] == 'TEACHER_REQUIRED'
    
    def test_teacher_login_response_completeness(self, client, app):
        """
        Test that teacher login response contains all required fields.
        Validates Requirement: 2.2
        """
        with app.app_context():
            # Create comprehensive teacher profile
            teacher = Teacher(
                name='Dr. Complete Profile',
                email='complete@university.edu',
                phone='555-1234',
                department='Mathematics',
                title='Associate Professor',
                bio='Complete profile for testing'
            )
            db.session.add(teacher)
            db.session.flush()
            
            user = User(
                username='teacher_complete',
                email='complete@university.edu',
                role='teacher',
                full_name='Dr. Complete Profile'
            )
            user.set_password('Password123')
            user.teacher_profile = teacher
            db.session.add(user)
            db.session.commit()
        
        # Login
        response = client.post('/api/auth/login', json={
            'username': 'teacher_complete',
            'password': 'Password123'
        })
        
        assert response.status_code == 200
        data = response.get_json()
        
        # Verify all user fields are present
        user_data = data['user']
        assert 'id' in user_data
        assert 'username' in user_data
        assert 'email' in user_data
        assert 'role' in user_data
        assert 'full_name' in user_data
        
        # Verify all teacher profile fields are present
        teacher_data = data['teacher_profile']
        assert 'id' in teacher_data
        assert 'name' in teacher_data
        assert 'email' in teacher_data
        assert 'phone' in teacher_data
        assert 'department' in teacher_data
        assert 'title' in teacher_data
        assert 'bio' in teacher_data
        
        # Verify token is present
        assert 'access_token' in data
        assert len(data['access_token']) > 0
    
    def test_multiple_teacher_logins_independent(self, client, app):
        """
        Test that multiple teachers can login independently with correct data.
        Validates Requirements: 2.1, 2.2
        """
        with app.app_context():
            # Create two teachers
            teacher1 = Teacher(
                name='Dr. Teacher One',
                email='teacher1@university.edu',
                department='Computer Science'
            )
            teacher2 = Teacher(
                name='Dr. Teacher Two',
                email='teacher2@university.edu',
                department='Mathematics'
            )
            db.session.add_all([teacher1, teacher2])
            db.session.flush()
            
            user1 = User(
                username='teacher1',
                email='teacher1@university.edu',
                role='teacher'
            )
            user1.set_password('Pass123')
            user1.teacher_profile = teacher1
            
            user2 = User(
                username='teacher2',
                email='teacher2@university.edu',
                role='teacher'
            )
            user2.set_password('Pass456')
            user2.teacher_profile = teacher2
            
            db.session.add_all([user1, user2])
            db.session.commit()
        
        # Login as teacher1
        response1 = client.post('/api/auth/login', json={
            'username': 'teacher1',
            'password': 'Pass123'
        })
        
        assert response1.status_code == 200
        data1 = response1.get_json()
        assert data1['teacher_profile']['name'] == 'Dr. Teacher One'
        assert data1['teacher_profile']['department'] == 'Computer Science'
        
        # Login as teacher2
        response2 = client.post('/api/auth/login', json={
            'username': 'teacher2',
            'password': 'Pass456'
        })
        
        assert response2.status_code == 200
        data2 = response2.get_json()
        assert data2['teacher_profile']['name'] == 'Dr. Teacher Two'
        assert data2['teacher_profile']['department'] == 'Mathematics'
        
        # Verify tokens are different
        assert data1['access_token'] != data2['access_token']
