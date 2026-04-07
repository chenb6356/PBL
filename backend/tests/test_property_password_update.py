"""
Property-based tests for password update validation.

Feature: online-course-selection, Property 13: 密码更新验证
对于任何密码更新请求，系统应该验证旧密码正确后才允许更新，且新密码应该被加密存储
Validates: Requirements 8.4
"""
import pytest
from hypothesis import given, strategies as st, settings
from flask_jwt_extended import create_access_token
from app.models.user import User
from app import db


@settings(max_examples=100, deadline=None)
@given(
    username=st.text(min_size=3, max_size=15, alphabet=st.characters(whitelist_categories=('Lu', 'Ll', 'Nd'), whitelist_characters='_')),
    email_local=st.text(min_size=3, max_size=15, alphabet=st.characters(whitelist_categories=('Lu', 'Ll', 'Nd'))),
    old_password=st.text(min_size=6, max_size=20),
    new_password=st.text(min_size=6, max_size=20)
)
def test_property_password_update_validation(client, app, username, email_local, old_password, new_password):
    """
    Feature: online-course-selection, Property 13: 密码更新验证
    
    For any password update request, the system should verify the old password 
    is correct before allowing the update, and the new password should be encrypted.
    """
    with app.app_context():
        email = f"{email_local}@example.com"
        
        # Create a user with old password
        user = User(username=username, email=email, role='student')
        user.set_password(old_password)
        db.session.add(user)
        db.session.commit()
        
        user_id = user.id
        original_password_hash = user.password_hash
        
        try:
            # Create access token
            access_token = create_access_token(identity=user_id)
            
            # Property 1: Update with correct old password should succeed
            response = client.put(
                '/api/users/me/password',
                headers={'Authorization': f'Bearer {access_token}'},
                json={'old_password': old_password, 'new_password': new_password}
            )
            
            assert response.status_code == 200, \
                f"Password update with correct old password should succeed, got {response.status_code}"
            
            # Property 2: New password should be encrypted (not stored as plaintext)
            db.session.expire_all()
            updated_user = User.query.get(user_id)
            
            assert updated_user.password_hash != new_password, \
                "New password should be encrypted, not stored as plaintext"
            
            # Property 3: New password hash should be different from old password hash
            assert updated_user.password_hash != original_password_hash, \
                "New password hash should be different from old password hash"
            
            # Property 4: User should be able to login with new password
            assert updated_user.check_password(new_password), \
                "User should be able to authenticate with new password"
            
            # Property 5: User should NOT be able to login with old password
            assert not updated_user.check_password(old_password), \
                "User should NOT be able to authenticate with old password after update"
            
        finally:
            # Cleanup
            try:
                db.session.delete(user)
                db.session.commit()
            except:
                db.session.rollback()


@settings(max_examples=100, deadline=None)
@given(
    username=st.text(min_size=3, max_size=15, alphabet=st.characters(whitelist_categories=('Lu', 'Ll', 'Nd'), whitelist_characters='_')),
    email_local=st.text(min_size=3, max_size=15, alphabet=st.characters(whitelist_categories=('Lu', 'Ll', 'Nd'))),
    correct_password=st.text(min_size=6, max_size=20),
    wrong_password=st.text(min_size=6, max_size=20),
    new_password=st.text(min_size=6, max_size=20)
)
def test_property_password_update_wrong_old_password(client, app, username, email_local, 
                                                     correct_password, wrong_password, new_password):
    """
    Property: Password update with incorrect old password should be rejected.
    """
    with app.app_context():
        # Ensure wrong password is different from correct password
        if correct_password == wrong_password:
            return  # Skip this example
        
        email = f"{email_local}@example.com"
        
        # Create a user
        user = User(username=username, email=email, role='student')
        user.set_password(correct_password)
        db.session.add(user)
        db.session.commit()
        
        user_id = user.id
        original_password_hash = user.password_hash
        
        try:
            # Create access token
            access_token = create_access_token(identity=user_id)
            
            # Property: Update with incorrect old password should fail
            response = client.put(
                '/api/users/me/password',
                headers={'Authorization': f'Bearer {access_token}'},
                json={'old_password': wrong_password, 'new_password': new_password}
            )
            
            assert response.status_code == 401, \
                f"Password update with incorrect old password should be rejected with 401, got {response.status_code}"
            
            # Property: Password should remain unchanged
            db.session.expire_all()
            unchanged_user = User.query.get(user_id)
            
            assert unchanged_user.password_hash == original_password_hash, \
                "Password hash should remain unchanged when old password is incorrect"
            
            # Property: User should still be able to login with original password
            assert unchanged_user.check_password(correct_password), \
                "User should still be able to authenticate with original password"
            
            # Property: User should NOT be able to login with the attempted new password
            assert not unchanged_user.check_password(new_password), \
                "User should NOT be able to authenticate with new password when update failed"
            
        finally:
            # Cleanup
            try:
                db.session.delete(user)
                db.session.commit()
            except:
                db.session.rollback()


@settings(max_examples=100, deadline=None)
@given(
    username=st.text(min_size=3, max_size=15, alphabet=st.characters(whitelist_categories=('Lu', 'Ll', 'Nd'), whitelist_characters='_')),
    email_local=st.text(min_size=3, max_size=15, alphabet=st.characters(whitelist_categories=('Lu', 'Ll', 'Nd'))),
    password=st.text(min_size=6, max_size=20),
    short_password=st.text(min_size=1, max_size=5)
)
def test_property_password_update_validation_rules(client, app, username, email_local, password, short_password):
    """
    Property: Password update should enforce validation rules (minimum length).
    """
    with app.app_context():
        email = f"{email_local}@example.com"
        
        # Create a user
        user = User(username=username, email=email, role='student')
        user.set_password(password)
        db.session.add(user)
        db.session.commit()
        
        user_id = user.id
        original_password_hash = user.password_hash
        
        try:
            # Create access token
            access_token = create_access_token(identity=user_id)
            
            # Property: Update with short new password should fail
            response = client.put(
                '/api/users/me/password',
                headers={'Authorization': f'Bearer {access_token}'},
                json={'old_password': password, 'new_password': short_password}
            )
            
            assert response.status_code == 400, \
                f"Password update with short new password should be rejected with 400, got {response.status_code}"
            
            # Property: Password should remain unchanged
            db.session.expire_all()
            unchanged_user = User.query.get(user_id)
            
            assert unchanged_user.password_hash == original_password_hash, \
                "Password hash should remain unchanged when new password is invalid"
            
            # Property: User should still be able to login with original password
            assert unchanged_user.check_password(password), \
                "User should still be able to authenticate with original password"
            
        finally:
            # Cleanup
            try:
                db.session.delete(user)
                db.session.commit()
            except:
                db.session.rollback()


@settings(max_examples=100, deadline=None)
@given(
    username=st.text(min_size=3, max_size=15, alphabet=st.characters(whitelist_categories=('Lu', 'Ll', 'Nd'), whitelist_characters='_')),
    email_local=st.text(min_size=3, max_size=15, alphabet=st.characters(whitelist_categories=('Lu', 'Ll', 'Nd'))),
    password=st.text(min_size=6, max_size=20),
    new_password=st.text(min_size=6, max_size=20)
)
def test_property_password_update_requires_authentication(client, app, username, email_local, password, new_password):
    """
    Property: Password update requires valid authentication.
    """
    with app.app_context():
        email = f"{email_local}@example.com"
        
        # Create a user
        user = User(username=username, email=email, role='student')
        user.set_password(password)
        db.session.add(user)
        db.session.commit()
        
        user_id = user.id
        original_password_hash = user.password_hash
        
        try:
            # Property: Update without authentication should fail
            response = client.put(
                '/api/users/me/password',
                json={'old_password': password, 'new_password': new_password}
            )
            
            assert response.status_code == 401, \
                f"Password update without authentication should be rejected with 401, got {response.status_code}"
            
            # Property: Password should remain unchanged
            db.session.expire_all()
            unchanged_user = User.query.get(user_id)
            
            assert unchanged_user.password_hash == original_password_hash, \
                "Password hash should remain unchanged when request is unauthenticated"
            
        finally:
            # Cleanup
            try:
                db.session.delete(user)
                db.session.commit()
            except:
                db.session.rollback()
