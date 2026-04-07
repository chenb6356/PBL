"""
Unit tests for personal information management endpoints.
"""
import pytest
from flask_jwt_extended import create_access_token
from app.models.user import User
from app import db


def test_get_my_profile(client, app):
    """Test getting current user's profile"""
    with app.app_context():
        # Create a user
        user = User(username='testuser', email='test@example.com', role='student', full_name='Test User')
        user.set_password('password123')
        db.session.add(user)
        db.session.commit()
        
        user_id = user.id
        
        # Create access token
        access_token = create_access_token(identity=str(user_id))
        
        # Get profile
        response = client.get(
            '/api/users/me',
            headers={'Authorization': f'Bearer {access_token}'}
        )
        
        assert response.status_code == 200
        data = response.get_json()
        assert data['user']['id'] == user_id
        assert data['user']['username'] == 'testuser'
        assert data['user']['email'] == 'test@example.com'
        assert data['user']['full_name'] == 'Test User'


def test_update_my_profile(client, app):
    """Test updating current user's profile"""
    with app.app_context():
        # Create a user
        user = User(username='testuser', email='test@example.com', role='student', full_name='Old Name')
        user.set_password('password123')
        db.session.add(user)
        db.session.commit()
        
        user_id = user.id
        
        # Create access token
        access_token = create_access_token(identity=str(user_id))
        
        # Update profile
        response = client.put(
            '/api/users/me',
            headers={'Authorization': f'Bearer {access_token}'},
            json={'full_name': 'New Name', 'email': 'newemail@example.com'}
        )
        
        assert response.status_code == 200
        data = response.get_json()
        assert data['user']['full_name'] == 'New Name'
        assert data['user']['email'] == 'newemail@example.com'
        
        # Verify in database
        db.session.expire_all()
        updated_user = User.query.get(user_id)
        assert updated_user.full_name == 'New Name'
        assert updated_user.email == 'newemail@example.com'


def test_update_password(client, app):
    """Test updating current user's password"""
    with app.app_context():
        # Create a user
        user = User(username='testuser', email='test@example.com', role='student')
        user.set_password('oldpassword123')
        db.session.add(user)
        db.session.commit()
        
        user_id = user.id
        
        # Create access token
        access_token = create_access_token(identity=str(user_id))
        
        # Update password
        response = client.put(
            '/api/users/me/password',
            headers={'Authorization': f'Bearer {access_token}'},
            json={'old_password': 'oldpassword123', 'new_password': 'newpassword123'}
        )
        
        assert response.status_code == 200
        
        # Verify new password works
        db.session.expire_all()
        updated_user = User.query.get(user_id)
        assert updated_user.check_password('newpassword123')
        assert not updated_user.check_password('oldpassword123')


def test_update_password_wrong_old_password(client, app):
    """Test updating password with wrong old password"""
    with app.app_context():
        # Create a user
        user = User(username='testuser', email='test@example.com', role='student')
        user.set_password('correctpassword')
        db.session.add(user)
        db.session.commit()
        
        user_id = user.id
        
        # Create access token
        access_token = create_access_token(identity=str(user_id))
        
        # Try to update password with wrong old password
        response = client.put(
            '/api/users/me/password',
            headers={'Authorization': f'Bearer {access_token}'},
            json={'old_password': 'wrongpassword', 'new_password': 'newpassword123'}
        )
        
        assert response.status_code == 401
        data = response.get_json()
        assert 'error' in data
        assert data['error']['code'] == 'INVALID_PASSWORD'


def test_cannot_update_other_user_profile(client, app):
    """Test that users cannot update other users' profiles"""
    with app.app_context():
        # Create two users
        user1 = User(username='user1', email='user1@example.com', role='student')
        user1.set_password('password123')
        user2 = User(username='user2', email='user2@example.com', role='student', full_name='Original Name')
        user2.set_password('password123')
        db.session.add_all([user1, user2])
        db.session.commit()
        
        user1_id = user1.id
        user2_id = user2.id
        
        # Create access token for user1
        access_token1 = create_access_token(identity=str(user1_id))
        
        # Try to update user2's profile using admin endpoint (should fail - not admin)
        response = client.put(
            f'/api/users/{user2_id}',
            headers={'Authorization': f'Bearer {access_token1}'},
            json={'full_name': 'Hacked Name'}
        )
        
        assert response.status_code == 403  # Forbidden
        
        # Verify user2's profile was not changed
        db.session.expire_all()
        user2_check = User.query.get(user2_id)
        assert user2_check.full_name == 'Original Name'


def test_unauthenticated_access_denied(client, app):
    """Test that unauthenticated users cannot access profile endpoints"""
    with app.app_context():
        # Try to get profile without authentication
        response = client.get('/api/users/me')
        assert response.status_code == 401
        
        # Try to update profile without authentication
        response = client.put(
            '/api/users/me',
            json={'full_name': 'New Name'}
        )
        assert response.status_code == 401
        
        # Try to update password without authentication
        response = client.put(
            '/api/users/me/password',
            json={'old_password': 'old', 'new_password': 'new'}
        )
        assert response.status_code == 401
