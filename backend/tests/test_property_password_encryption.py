"""
Property-Based Tests for Password Encryption

Feature: online-course-selection, Property 3: 密码加密存储
Validates: Requirements 1.3, 9.4

对于任何成功创建的用户，数据库中存储的密码应该是加密的，而不是明文
"""

import pytest
from hypothesis import given, strategies as st, settings
from app.models import User
from app import db


# Custom strategy for valid passwords (at least 6 characters)
valid_passwords = st.text(
    alphabet=st.characters(blacklist_categories=('Cs', 'Cc')),
    min_size=6,
    max_size=100
)


@given(password=valid_passwords)
@settings(max_examples=100)
def test_property_password_encryption_storage(app, password):
    """
    Feature: online-course-selection, Property 3: 密码加密存储
    
    Property: For any valid password, when stored in a User object,
    the password_hash should not equal the original password (it should be encrypted).
    
    Validates: Requirements 1.3, 9.4
    """
    with app.app_context():
        # Create a user with the generated password
        user = User()
        user.username = f"testuser_{hash(password) % 1000000}"
        user.email = f"test_{hash(password) % 1000000}@example.com"
        
        # Set the password (should be encrypted)
        user.set_password(password)
        
        # Property 1: Password hash should not be empty
        assert user.password_hash is not None
        assert len(user.password_hash) > 0
        
        # Property 2: Password hash should not equal the plain text password
        assert user.password_hash != password
        
        # Property 3: Password hash should be a bcrypt hash (starts with $2b$)
        assert user.password_hash.startswith('$2b$')
        
        # Property 4: The check_password method should verify the original password
        assert user.check_password(password) is True
        
        # Property 5: A different password should not verify
        if len(password) > 6:
            wrong_password = password[:-1] + ('x' if password[-1] != 'x' else 'y')
            assert user.check_password(wrong_password) is False


@given(
    password1=valid_passwords,
    password2=valid_passwords
)
@settings(max_examples=100)
def test_property_password_encryption_uniqueness(app, password1, password2):
    """
    Feature: online-course-selection, Property 3: 密码加密存储
    
    Property: For any two different passwords, their hashes should be different
    (due to salt in bcrypt).
    
    Validates: Requirements 1.3, 9.4
    """
    # Skip if passwords are the same
    if password1 == password2:
        return
    
    with app.app_context():
        user1 = User()
        user1.username = "user1"
        user1.email = "user1@example.com"
        user1.set_password(password1)
        
        user2 = User()
        user2.username = "user2"
        user2.email = "user2@example.com"
        user2.set_password(password2)
        
        # Different passwords should produce different hashes
        assert user1.password_hash != user2.password_hash


@given(password=valid_passwords)
@settings(max_examples=100)
def test_property_password_encryption_salt(app, password):
    """
    Feature: online-course-selection, Property 3: 密码加密存储
    
    Property: For any password, setting it twice should produce different hashes
    (due to different salts in bcrypt).
    
    Validates: Requirements 1.3, 9.4
    """
    with app.app_context():
        user1 = User()
        user1.username = "user1"
        user1.email = "user1@example.com"
        user1.set_password(password)
        hash1 = user1.password_hash
        
        user2 = User()
        user2.username = "user2"
        user2.email = "user2@example.com"
        user2.set_password(password)
        hash2 = user2.password_hash
        
        # Same password should produce different hashes due to different salts
        assert hash1 != hash2
        
        # But both should verify the same password
        assert user1.check_password(password) is True
        assert user2.check_password(password) is True


def test_property_password_encryption_invalid_password(app):
    """
    Feature: online-course-selection, Property 3: 密码加密存储
    
    Property: Invalid passwords (empty or too short) should be rejected.
    
    Validates: Requirements 1.3, 9.4
    """
    with app.app_context():
        user = User()
        user.username = "testuser"
        user.email = "test@example.com"
        
        # Empty password should raise ValueError
        with pytest.raises(ValueError):
            user.set_password("")
        
        # Short password (less than 6 characters) should raise ValueError
        with pytest.raises(ValueError):
            user.set_password("12345")
        
        # None password should raise ValueError
        with pytest.raises(ValueError):
            user.set_password(None)


@given(password=valid_passwords)
@settings(max_examples=100)
def test_property_password_encryption_persistence(app, password):
    """
    Feature: online-course-selection, Property 3: 密码加密存储
    
    Property: For any password, after saving to database and retrieving,
    the password should still verify correctly.
    
    Validates: Requirements 1.3, 9.4
    """
    with app.app_context():
        # Create and save user
        user = User()
        user.username = f"testuser_{hash(password) % 1000000}"
        user.email = f"test_{hash(password) % 1000000}@example.com"
        user.set_password(password)
        
        db.session.add(user)
        db.session.commit()
        user_id = user.id
        
        # Clear session to force reload from database
        db.session.expunge_all()
        
        # Retrieve user from database
        retrieved_user = User.query.get(user_id)
        
        # Password should still verify after persistence
        assert retrieved_user is not None
        assert retrieved_user.check_password(password) is True
        assert retrieved_user.password_hash != password
        
        # Cleanup
        db.session.delete(retrieved_user)
        db.session.commit()
