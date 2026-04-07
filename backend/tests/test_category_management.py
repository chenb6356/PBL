"""
Unit tests for category management functionality.
Tests category creation, update, deletion, and permission control.
"""
import pytest
from app import db
from app.models.user import User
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
        admin_id = admin.id
        return create_access_token(identity=str(admin_id))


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
        student_id = student.id
        return create_access_token(identity=str(student_id))


@pytest.fixture
def sample_category(app):
    """Create a sample category for testing"""
    with app.app_context():
        category = CourseCategory(
            name='Computer Science',
            description='Computer science courses'
        )
        db.session.add(category)
        db.session.commit()
        category_id = category.id
        # Return the ID instead of the object to avoid detached instance issues
        return category_id


class TestCategoryCreation:
    """Test category creation functionality"""
    
    def test_create_category_as_admin(self, client, admin_token):
        """Test that admin can create a category"""
        response = client.post(
            '/api/categories',
            json={
                'name': 'Mathematics',
                'description': 'Math courses'
            },
            headers={'Authorization': f'Bearer {admin_token}'}
        )
        
        assert response.status_code == 201
        data = response.get_json()
        assert data['message'] == 'Category created successfully'
        assert data['category']['name'] == 'Mathematics'
        assert data['category']['description'] == 'Math courses'
    
    def test_create_category_without_description(self, client, admin_token):
        """Test creating category without description"""
        response = client.post(
            '/api/categories',
            json={'name': 'Physics'},
            headers={'Authorization': f'Bearer {admin_token}'}
        )
        
        assert response.status_code == 201
        data = response.get_json()
        assert data['category']['name'] == 'Physics'
        assert data['category']['description'] is None
    
    def test_create_category_missing_name(self, client, admin_token):
        """Test that creating category without name fails"""
        response = client.post(
            '/api/categories',
            json={'description': 'Some description'},
            headers={'Authorization': f'Bearer {admin_token}'}
        )
        
        assert response.status_code == 400
        data = response.get_json()
        assert data['error']['code'] == 'MISSING_FIELD'
    
    def test_create_category_empty_name(self, client, admin_token):
        """Test that creating category with empty name fails"""
        response = client.post(
            '/api/categories',
            json={'name': '   ', 'description': 'Test'},
            headers={'Authorization': f'Bearer {admin_token}'}
        )
        
        assert response.status_code == 400
        data = response.get_json()
        assert data['error']['code'] == 'MISSING_FIELD'


class TestCategoryRetrieval:
    """Test category retrieval functionality"""
    
    def test_get_all_categories(self, client, sample_category):
        """Test getting all categories"""
        response = client.get('/api/categories')
        
        assert response.status_code == 200
        data = response.get_json()
        assert 'categories' in data
        assert data['count'] >= 1
        assert any(cat['name'] == 'Computer Science' for cat in data['categories'])
    
    def test_get_category_by_id(self, client, sample_category):
        """Test getting a specific category by ID"""
        response = client.get(f'/api/categories/{sample_category}')
        
        assert response.status_code == 200
        data = response.get_json()
        assert data['category']['name'] == 'Computer Science'
        assert data['category']['description'] == 'Computer science courses'
    
    def test_get_nonexistent_category(self, client):
        """Test getting a category that doesn't exist"""
        response = client.get('/api/categories/99999')
        
        assert response.status_code == 404
        data = response.get_json()
        assert data['error']['code'] == 'CATEGORY_NOT_FOUND'


class TestCategoryUpdate:
    """Test category update functionality"""
    
    def test_update_category_as_admin(self, client, admin_token, sample_category):
        """Test that admin can update a category"""
        response = client.put(
            f'/api/categories/{sample_category}',
            json={
                'name': 'Advanced Computer Science',
                'description': 'Advanced CS courses'
            },
            headers={'Authorization': f'Bearer {admin_token}'}
        )
        
        assert response.status_code == 200
        data = response.get_json()
        assert data['message'] == 'Category updated successfully'
        assert data['category']['name'] == 'Advanced Computer Science'
        assert data['category']['description'] == 'Advanced CS courses'
    
    def test_update_category_name_only(self, client, admin_token, sample_category):
        """Test updating only the category name"""
        response = client.put(
            f'/api/categories/{sample_category}',
            json={'name': 'CS'},
            headers={'Authorization': f'Bearer {admin_token}'}
        )
        
        assert response.status_code == 200
        data = response.get_json()
        assert data['category']['name'] == 'CS'
        # Description should remain unchanged
        assert data['category']['description'] == 'Computer science courses'
    
    def test_update_nonexistent_category(self, client, admin_token):
        """Test updating a category that doesn't exist"""
        response = client.put(
            '/api/categories/99999',
            json={'name': 'Test'},
            headers={'Authorization': f'Bearer {admin_token}'}
        )
        
        assert response.status_code == 404
        data = response.get_json()
        assert data['error']['code'] == 'CATEGORY_NOT_FOUND'


class TestCategoryDeletion:
    """Test category deletion functionality"""
    
    def test_delete_category_as_admin(self, client, admin_token, sample_category):
        """Test that admin can delete a category"""
        response = client.delete(
            f'/api/categories/{sample_category}',
            headers={'Authorization': f'Bearer {admin_token}'}
        )
        
        assert response.status_code == 200
        data = response.get_json()
        assert data['message'] == 'Category deleted successfully'
        
        # Verify category is deleted
        verify_response = client.get(f'/api/categories/{sample_category}')
        assert verify_response.status_code == 404
    
    def test_delete_nonexistent_category(self, client, admin_token):
        """Test deleting a category that doesn't exist"""
        response = client.delete(
            '/api/categories/99999',
            headers={'Authorization': f'Bearer {admin_token}'}
        )
        
        assert response.status_code == 404
        data = response.get_json()
        assert data['error']['code'] == 'CATEGORY_NOT_FOUND'


class TestCategoryPermissions:
    """Test permission control for category operations"""
    
    def test_create_category_as_student_denied(self, client, student_token):
        """Test that student cannot create a category"""
        response = client.post(
            '/api/categories',
            json={'name': 'Test Category'},
            headers={'Authorization': f'Bearer {student_token}'}
        )
        
        assert response.status_code == 403
        data = response.get_json()
        assert data['error']['code'] == 'ADMIN_REQUIRED'
    
    def test_update_category_as_student_denied(self, client, student_token, sample_category):
        """Test that student cannot update a category"""
        response = client.put(
            f'/api/categories/{sample_category}',
            json={'name': 'Updated Name'},
            headers={'Authorization': f'Bearer {student_token}'}
        )
        
        assert response.status_code == 403
        data = response.get_json()
        assert data['error']['code'] == 'ADMIN_REQUIRED'
    
    def test_delete_category_as_student_denied(self, client, student_token, sample_category):
        """Test that student cannot delete a category"""
        response = client.delete(
            f'/api/categories/{sample_category}',
            headers={'Authorization': f'Bearer {student_token}'}
        )
        
        assert response.status_code == 403
        data = response.get_json()
        assert data['error']['code'] == 'ADMIN_REQUIRED'
    
    def test_create_category_without_token_denied(self, client):
        """Test that unauthenticated user cannot create a category"""
        response = client.post(
            '/api/categories',
            json={'name': 'Test Category'}
        )
        
        assert response.status_code == 401
    
    def test_update_category_without_token_denied(self, client, sample_category):
        """Test that unauthenticated user cannot update a category"""
        response = client.put(
            f'/api/categories/{sample_category}',
            json={'name': 'Updated Name'}
        )
        
        assert response.status_code == 401
    
    def test_delete_category_without_token_denied(self, client, sample_category):
        """Test that unauthenticated user cannot delete a category"""
        response = client.delete(f'/api/categories/{sample_category}')
        
        assert response.status_code == 401
