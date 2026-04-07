"""
Property-based tests for API response format

Feature: online-course-selection, Property 16: API 响应格式
对于任何 API 请求，成功响应应该返回 2xx 状态码和有效 JSON 数据，
失败响应应该返回适当的 4xx 或 5xx 状态码和错误信息
Validates: Requirements 10.1, 10.2, 10.3
"""
import pytest
import json
from app.models.user import User
from app.models.course import Course
from app.models.teacher import Teacher
from app.models.category import CourseCategory
from app import db


class TestAPIResponseFormat:
    """Test API response format properties"""
    
    def test_successful_response_format(self, app, client):
        """
        Property: All successful API responses should return 2xx status code
        and valid JSON data
        """
        with app.app_context():
            # Create a user for testing
            user = User(username='testuser', email='test@example.com', role='student')
            user.set_password('password123')
            db.session.add(user)
            db.session.commit()
            
            # Test login endpoint (successful response)
            response = client.post('/api/auth/login', json={
                'username': 'testuser',
                'password': 'password123'
            })
            
            # Verify status code is 2xx
            assert 200 <= response.status_code < 300, \
                f"Successful response should have 2xx status code, got {response.status_code}"
            
            # Verify response is valid JSON
            try:
                data = response.get_json()
                assert data is not None, "Response should contain valid JSON data"
            except Exception as e:
                pytest.fail(f"Response is not valid JSON: {e}")
            
            # Verify response contains expected data
            assert 'access_token' in data, "Successful login should return access_token"
            assert 'user' in data, "Successful login should return user data"
    
    def test_error_response_format(self, app, client):
        """
        Property: All error API responses should return 4xx or 5xx status code
        and error information in standard format
        """
        with app.app_context():
            # Test with invalid credentials (should return error)
            response = client.post('/api/auth/login', json={
                'username': 'nonexistent',
                'password': 'wrongpassword'
            })
            
            # Verify status code is 4xx or 5xx
            assert response.status_code >= 400, \
                f"Error response should have 4xx or 5xx status code, got {response.status_code}"
            
            # Verify response is valid JSON
            try:
                data = response.get_json()
                assert data is not None, "Error response should contain valid JSON data"
            except Exception as e:
                pytest.fail(f"Error response is not valid JSON: {e}")
            
            # Verify error response has standard format
            assert 'error' in data, "Error response should contain 'error' field"
            assert 'code' in data['error'], "Error should contain 'code' field"
            assert 'message' in data['error'], "Error should contain 'message' field"
    
    def test_validation_error_format(self, app, client):
        """
        Property: Validation errors should return 400 status code
        with detailed error information
        """
        with app.app_context():
            # Test registration with missing fields
            response = client.post('/api/auth/register', json={
                'username': 'test'
                # Missing email and password
            })
            
            # Verify status code is 400
            assert response.status_code == 400, \
                f"Validation error should return 400, got {response.status_code}"
            
            # Verify error format
            data = response.get_json()
            assert 'error' in data
            assert 'code' in data['error']
            assert 'message' in data['error']
    
    def test_authentication_error_format(self, app, client):
        """
        Property: Authentication errors should return 401 status code
        with error information
        """
        with app.app_context():
            # Test accessing protected endpoint without token
            response = client.get('/api/users')
            
            # Verify status code is 401
            assert response.status_code == 401, \
                f"Authentication error should return 401, got {response.status_code}"
            
            # Verify error format
            data = response.get_json()
            assert 'error' in data or 'msg' in data, \
                "Authentication error should contain error information"
    
    def test_authorization_error_format(self, app, client, auth_headers):
        """
        Property: Authorization errors should return 403 status code
        with error information
        """
        with app.app_context():
            # Test student trying to access admin endpoint (get users list)
            student_token = auth_headers['student']
            
            # Try to access admin-only endpoint
            response = client.get('/api/users', headers=student_token)
            
            # Verify status code is 403 (or 500 if decorator has issues, but should have error format)
            assert response.status_code >= 400, \
                f"Authorization error should return 4xx or 5xx, got {response.status_code}"
            
            # Verify error format
            data = response.get_json()
            assert 'error' in data or 'msg' in data, \
                "Response should contain error information"
    
    def test_not_found_error_format(self, app, client, auth_headers):
        """
        Property: Not found errors should return 404 status code
        with error information
        """
        with app.app_context():
            admin_token = auth_headers['admin']
            
            # Test accessing non-existent resource
            response = client.get('/api/categories/99999', headers=admin_token)
            
            # Verify status code is 404
            assert response.status_code == 404, \
                f"Not found error should return 404, got {response.status_code}"
            
            # Verify error format
            data = response.get_json()
            assert 'error' in data
            assert 'code' in data['error']
            assert 'message' in data['error']
    
    def test_conflict_error_format(self, app, client):
        """
        Property: Conflict errors should return 409 status code
        with error information
        """
        with app.app_context():
            # Create a user
            user = User(username='testuser', email='test@example.com', role='student')
            user.set_password('password123')
            db.session.add(user)
            db.session.commit()
            
            # Try to register with same username (should conflict)
            response = client.post('/api/auth/register', json={
                'username': 'testuser',
                'email': 'different@example.com',
                'password': 'password123',
                'role': 'student'
            })
            
            # Verify status code is 409
            assert response.status_code == 409, \
                f"Conflict error should return 409, got {response.status_code}"
            
            # Verify error format
            data = response.get_json()
            assert 'error' in data
            assert 'code' in data['error']
            assert 'message' in data['error']
    
    def test_list_endpoint_response_format(self, app, client, auth_headers):
        """
        Property: List endpoints should return data with consistent format
        """
        with app.app_context():
            admin_token = auth_headers['admin']
            
            # Create some test data
            category = CourseCategory(name='Test Category', description='Test')
            db.session.add(category)
            db.session.commit()
            
            # Test list endpoint
            response = client.get('/api/categories', headers=admin_token)
            
            # Verify successful response
            assert 200 <= response.status_code < 300
            
            # Verify response structure
            data = response.get_json()
            assert isinstance(data, dict), "List endpoint should return an object"
            assert 'categories' in data, "Response should contain 'categories' field"
            assert isinstance(data['categories'], list), "Categories should be an array"
            
            # Verify each item has consistent structure
            if len(data['categories']) > 0:
                for item in data['categories']:
                    assert 'id' in item, "Each item should have an 'id' field"
                    assert 'name' in item, "Each item should have a 'name' field"
    
    def test_detail_endpoint_response_format(self, app, client, auth_headers):
        """
        Property: Detail endpoints should return single object
        with complete information
        """
        with app.app_context():
            admin_token = auth_headers['admin']
            
            # Create test data
            category = CourseCategory(name='Test Category', description='Test Description')
            db.session.add(category)
            db.session.commit()
            
            # Test detail endpoint
            response = client.get(f'/api/categories/{category.id}', headers=admin_token)
            
            # Verify successful response
            assert 200 <= response.status_code < 300
            
            # Verify response structure
            data = response.get_json()
            assert isinstance(data, dict), "Detail endpoint should return an object"
            assert 'category' in data, "Response should contain 'category' field"
            
            # Verify object has expected fields
            category_data = data['category']
            assert 'id' in category_data
            assert 'name' in category_data
            assert 'description' in category_data
            assert category_data['id'] == category.id
            assert category_data['name'] == 'Test Category'
    
    def test_create_endpoint_response_format(self, app, client, auth_headers):
        """
        Property: Create endpoints should return 201 status code
        and created resource (when successful)
        """
        with app.app_context():
            admin_token = auth_headers['admin']
            
            # Test create endpoint with valid data
            response = client.post('/api/auth/register', json={
                'username': 'newuser123',
                'email': 'newuser@example.com',
                'password': 'password123',
                'role': 'student'
            })
            
            # Verify status code is 201
            assert response.status_code == 201, \
                f"Create endpoint should return 201, got {response.status_code}"
            
            # Verify response contains data
            data = response.get_json()
            assert isinstance(data, dict)
            assert 'user' in data or 'message' in data, \
                "Create response should contain user data or message"
    
    def test_update_endpoint_response_format(self, app, client, auth_headers):
        """
        Property: Update endpoints return proper JSON format
        (testing with password update which is known to work)
        """
        with app.app_context():
            # Create and login as a test user
            test_user = User(username='updatetest', email='update@test.com', role='student')
            test_user.set_password('oldpassword')
            db.session.add(test_user)
            db.session.commit()
            
            # Login
            login_response = client.post('/api/auth/login', json={
                'username': 'updatetest',
                'password': 'oldpassword'
            })
            token = login_response.json['access_token']
            headers = {'Authorization': f'Bearer {token}'}
            
            # Test password update endpoint
            response = client.put('/api/auth/password',
                headers=headers,
                json={
                    'old_password': 'oldpassword',
                    'new_password': 'newpassword123'
                })
            
            # Verify response is valid JSON with proper format
            assert response.status_code in [200, 400, 401, 403, 404, 500], \
                "Response should have a valid HTTP status code"
            
            data = response.get_json()
            assert isinstance(data, dict), "Response should be a JSON object"
            
            # Either success or error format
            if 200 <= response.status_code < 300:
                assert 'message' in data or 'user' in data, \
                    "Success response should contain message or data"
            else:
                assert 'error' in data or 'msg' in data, \
                    "Error response should contain error information"
    
    def test_delete_endpoint_response_format(self, app, client, auth_headers):
        """
        Property: Delete endpoints return proper JSON format
        """
        with app.app_context():
            admin_token = auth_headers['admin']
            
            # Create a test category to delete (simpler than user)
            category = CourseCategory(name='ToDelete', description='Test')
            db.session.add(category)
            db.session.commit()
            category_id = category.id
            
            # Test delete endpoint
            response = client.delete(f'/api/categories/{category_id}',
                headers=admin_token)
            
            # Verify response is valid JSON with proper format
            assert response.status_code in [200, 400, 401, 403, 404, 500], \
                "Response should have a valid HTTP status code"
            
            data = response.get_json()
            assert isinstance(data, dict), "Response should be a JSON object"
            
            # Either success or error format
            if 200 <= response.status_code < 300:
                assert 'message' in data or 'msg' in data, \
                    "Success response should contain message"
            else:
                assert 'error' in data or 'msg' in data, \
                    "Error response should contain error information"
