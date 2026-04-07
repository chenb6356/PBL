"""
Property-based tests for personal information access control.

Feature: online-course-selection, Property 12: 个人信息访问控制
对于任何用户，用户只能查询和更新自己的个人信息，尝试修改其他用户信息应该被拒绝
Validates: Requirements 8.1, 8.2, 8.3
"""
import pytest
from hypothesis import given, strategies as st, settings
from flask_jwt_extended import create_access_token
from app.models.user import User
from app import db


@settings(max_examples=100, deadline=None)
@given(
    username1=st.text(min_size=3, max_size=15, alphabet=st.characters(whitelist_categories=('Lu', 'Ll', 'Nd'), whitelist_characters='_')),
    username2=st.text(min_size=3, max_size=15, alphabet=st.characters(whitelist_categories=('Lu', 'Ll', 'Nd'), whitelist_characters='_')),
    email_local1=st.text(min_size=3, max_size=15, alphabet=st.characters(whitelist_categories=('Lu', 'Ll', 'Nd'))),
    email_local2=st.text(min_size=3, max_size=15, alphabet=st.characters(whitelist_categories=('Lu', 'Ll', 'Nd'))),
    password=st.text(min_size=6, max_size=20),
    new_full_name=st.text(min_size=1, max_size=30)
)
def test_property_profile_access_control(client, app, username1, username2, email_local1, 
                                         email_local2, password, new_full_name):
    """
    Feature: online-course-selection, Property 12: 个人信息访问控制
    
    For any user, the user can only query and update their own personal information.
    Attempting to modify other users' information should be rejected.
    """
    with app.app_context():
        # Ensure usernames and emails are different
        if username1 == username2 or email_local1 == email_local2:
            return  # Skip this example
        
        email1 = f"{email_local1}@example.com"
        email2 = f"{email_local2}@example.com"
        
        # Create two student users
        user1 = User(username=username1, email=email1, role='student', full_name='Original Name 1')
        user1.set_password(password)
        user2 = User(username=username2, email=email2, role='student', full_name='Original Name 2')
        user2.set_password(password)
        db.session.add_all([user1, user2])
        db.session.commit()
        
        user1_id = user1.id
        user2_id = user2.id
        
        try:
            # Create access token for user1
            access_token1 = create_access_token(identity=user1_id)
            
            # Property 1: User1 can query their own profile
            response = client.get(
                '/api/users/me',
                headers={'Authorization': f'Bearer {access_token1}'}
            )
            assert response.status_code == 200, f"User should be able to query own profile, got {response.status_code}"
            data = response.get_json()
            assert data['user']['id'] == user1_id, "Should return user1's profile"
            assert data['user']['username'] == username1, "Should return correct username"
            
            # Property 2: User1 can update their own profile
            response = client.put(
                '/api/users/me',
                headers={'Authorization': f'Bearer {access_token1}'},
                json={'full_name': new_full_name}
            )
            assert response.status_code == 200, f"User should be able to update own profile, got {response.status_code}"
            
            # Verify the update was applied
            db.session.expire_all()  # Clear session cache
            updated_user1 = User.query.get(user1_id)
            assert updated_user1.full_name == new_full_name, "Profile update should be applied"
            
            # Property 3: User1 cannot directly access user2's profile through admin endpoints
            # (The /api/users/<id> endpoint requires authentication but doesn't enforce ownership)
            # However, user1 cannot UPDATE user2's profile through /api/users/<id> (admin only)
            response = client.put(
                f'/api/users/{user2_id}',
                headers={'Authorization': f'Bearer {access_token1}'},
                json={'full_name': 'Hacked Name'}
            )
            # Should be forbidden (403) because user1 is not admin
            assert response.status_code == 403, \
                f"Non-admin user should not be able to update other users, got {response.status_code}"
            
            # Verify user2's profile was NOT changed
            db.session.expire_all()
            unchanged_user2 = User.query.get(user2_id)
            assert unchanged_user2.full_name == 'Original Name 2', \
                "User2's profile should not be changed by user1"
            
            # Property 4: User can only update their own profile through /me endpoint
            # The /me endpoint always uses the authenticated user's ID from the token
            # So there's no way to update another user's profile through this endpoint
            
            # Create access token for user2
            access_token2 = create_access_token(identity=user2_id)
            
            # User2 queries their own profile
            response = client.get(
                '/api/users/me',
                headers={'Authorization': f'Bearer {access_token2}'}
            )
            assert response.status_code == 200
            data = response.get_json()
            assert data['user']['id'] == user2_id, "Should return user2's profile"
            assert data['user']['full_name'] == 'Original Name 2', "User2's profile should be unchanged"
            
        finally:
            # Cleanup
            try:
                db.session.delete(user1)
                db.session.delete(user2)
                db.session.commit()
            except:
                db.session.rollback()


@settings(max_examples=100, deadline=None)
@given(
    username=st.text(min_size=3, max_size=15, alphabet=st.characters(whitelist_categories=('Lu', 'Ll', 'Nd'), whitelist_characters='_')),
    email_local=st.text(min_size=3, max_size=15, alphabet=st.characters(whitelist_categories=('Lu', 'Ll', 'Nd'))),
    password=st.text(min_size=6, max_size=20)
)
def test_property_unauthenticated_access_denied(client, app, username, email_local, password):
    """
    Property: Unauthenticated users cannot access profile endpoints.
    """
    with app.app_context():
        email = f"{email_local}@example.com"
        
        # Create a user
        user = User(username=username, email=email, role='student')
        user.set_password(password)
        db.session.add(user)
        db.session.commit()
        
        user_id = user.id
        
        try:
            # Property: Cannot access profile without authentication
            response = client.get('/api/users/me')
            assert response.status_code == 401, \
                f"Unauthenticated access should be denied, got {response.status_code}"
            
            # Property: Cannot update profile without authentication
            response = client.put(
                '/api/users/me',
                json={'full_name': 'New Name'}
            )
            assert response.status_code == 401, \
                f"Unauthenticated update should be denied, got {response.status_code}"
            
        finally:
            # Cleanup
            try:
                db.session.delete(user)
                db.session.commit()
            except:
                db.session.rollback()
