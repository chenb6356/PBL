"""
Property-based tests for user registration validation.

Feature: online-course-selection, Property 1: 注册信息验证
对于任何注册请求，如果所有必填字段（用户名、邮箱、密码）都有效且唯一，则系统应该创建新用户记录
Validates: Requirements 1.1, 1.3
"""
import pytest
from hypothesis import given, strategies as st, settings, assume
from app.models.user import User
from app import db
import re


# Custom strategies for valid inputs
@st.composite
def valid_username(draw):
    """Generate valid usernames (3-50 chars, alphanumeric and underscores)"""
    length = draw(st.integers(min_value=3, max_value=50))
    # Generate username with letters, numbers, and underscores
    chars = draw(st.lists(
        st.sampled_from('abcdefghijklmnopqrstuvwxyzABCDEFGHIJKLMNOPQRSTUVWXYZ0123456789_'),
        min_size=length,
        max_size=length
    ))
    return ''.join(chars)


@st.composite
def valid_email(draw):
    """Generate valid email addresses"""
    # Simple but valid email generation
    local_length = draw(st.integers(min_value=1, max_value=30))
    domain_length = draw(st.integers(min_value=1, max_value=20))
    tld_length = draw(st.integers(min_value=2, max_value=10))
    
    local = draw(st.lists(
        st.sampled_from('abcdefghijklmnopqrstuvwxyz0123456789._'),
        min_size=local_length,
        max_size=local_length
    ))
    domain = draw(st.lists(
        st.sampled_from('abcdefghijklmnopqrstuvwxyz0123456789'),
        min_size=domain_length,
        max_size=domain_length
    ))
    tld = draw(st.lists(
        st.sampled_from('abcdefghijklmnopqrstuvwxyz'),
        min_size=tld_length,
        max_size=tld_length
    ))
    
    email = ''.join(local) + '@' + ''.join(domain) + '.' + ''.join(tld)
    
    # Ensure it doesn't exceed max length
    if len(email) > 100:
        email = email[:100]
    
    return email


@st.composite
def valid_password(draw):
    """Generate valid passwords (at least 6 characters)"""
    length = draw(st.integers(min_value=6, max_value=100))
    password = draw(st.text(min_size=length, max_size=length, alphabet=st.characters(blacklist_categories=('Cs',))))
    return password


@settings(max_examples=100, deadline=None)
@given(
    username=valid_username(),
    email=valid_email(),
    password=valid_password(),
    role=st.sampled_from(['student', 'admin'])
)
def test_property_registration_validation(client, app, username, email, password, role):
    """
    Feature: online-course-selection, Property 1: 注册信息验证
    
    For any registration request with valid and unique required fields 
    (username, email, password), the system should create a new user record.
    """
    with app.app_context():
        # Ensure username and email are unique (not already in database)
        existing_user = User.query.filter(
            (User.username == username) | (User.email == email)
        ).first()
        assume(existing_user is None)
        
        # Verify inputs are valid according to our validation rules
        assume(User.validate_username(username))
        assume(User.validate_email(email))
        assume(len(password) >= 6)
        
        # Make registration request
        response = client.post('/api/auth/register', json={
            'username': username,
            'email': email,
            'password': password,
            'role': role
        })
        
        # Property: Valid and unique registration should succeed
        assert response.status_code == 201, f"Expected 201, got {response.status_code}: {response.get_json()}"
        
        data = response.get_json()
        assert 'user' in data
        assert data['user']['username'] == username
        assert data['user']['email'] == email
        assert data['user']['role'] == role
        
        # Verify user was actually created in database
        user = User.query.filter_by(username=username).first()
        assert user is not None
        assert user.email == email
        assert user.role == role
        
        # Verify password was encrypted (not stored as plaintext)
        assert user.password_hash != password
        assert user.check_password(password) is True
