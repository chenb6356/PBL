"""
Property-based tests for uniqueness constraints.

Feature: online-course-selection, Property 2: 唯一性约束
对于任何已存在的用户名或邮箱，尝试使用相同用户名或邮箱注册应该被拒绝
Validates: Requirements 1.2
"""
import pytest
from hypothesis import given, strategies as st, settings, assume
from app.models.user import User
from app import db


# Custom strategies for valid inputs
@st.composite
def valid_username(draw):
    """Generate valid usernames (3-50 chars, alphanumeric and underscores)"""
    length = draw(st.integers(min_value=3, max_value=50))
    chars = draw(st.lists(
        st.sampled_from('abcdefghijklmnopqrstuvwxyzABCDEFGHIJKLMNOPQRSTUVWXYZ0123456789_'),
        min_size=length,
        max_size=length
    ))
    return ''.join(chars)


@st.composite
def valid_email(draw):
    """Generate valid email addresses"""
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
    username1=valid_username(),
    username2=valid_username(),
    email1=valid_email(),
    email2=valid_email(),
    password1=valid_password(),
    password2=valid_password()
)
def test_property_uniqueness_constraint_username(client, app, username1, username2, email1, email2, password1, password2):
    """
    Feature: online-course-selection, Property 2: 唯一性约束
    
    For any existing username, attempting to register with the same username 
    should be rejected.
    """
    with app.app_context():
        # Ensure inputs are valid
        assume(User.validate_username(username1))
        assume(User.validate_username(username2))
        assume(User.validate_email(email1))
        assume(User.validate_email(email2))
        assume(len(password1) >= 6)
        assume(len(password2) >= 6)
        
        # Ensure emails are different (we're testing username uniqueness)
        assume(email1 != email2)
        
        # Ensure usernames are the same (testing duplicate username)
        assume(username1 == username2)
        
        # Ensure no existing user with these credentials
        existing = User.query.filter(
            (User.username == username1) | (User.email.in_([email1, email2]))
        ).first()
        assume(existing is None)
        
        # Register first user successfully
        response1 = client.post('/api/auth/register', json={
            'username': username1,
            'email': email1,
            'password': password1,
            'role': 'student'
        })
        
        assert response1.status_code == 201, f"First registration failed: {response1.get_json()}"
        
        # Property: Attempting to register with same username should be rejected
        response2 = client.post('/api/auth/register', json={
            'username': username2,  # Same as username1
            'email': email2,  # Different email
            'password': password2,
            'role': 'student'
        })
        
        # Should be rejected with 409 Conflict
        assert response2.status_code == 409, f"Expected 409, got {response2.status_code}: {response2.get_json()}"
        
        data = response2.get_json()
        assert 'error' in data
        assert 'USERNAME_EXISTS' in data['error']['code'] or 'DUPLICATE' in data['error']['code'].upper()


@settings(max_examples=100, deadline=None)
@given(
    username1=valid_username(),
    username2=valid_username(),
    email1=valid_email(),
    email2=valid_email(),
    password1=valid_password(),
    password2=valid_password()
)
def test_property_uniqueness_constraint_email(client, app, username1, username2, email1, email2, password1, password2):
    """
    Feature: online-course-selection, Property 2: 唯一性约束
    
    For any existing email, attempting to register with the same email 
    should be rejected.
    """
    with app.app_context():
        # Ensure inputs are valid
        assume(User.validate_username(username1))
        assume(User.validate_username(username2))
        assume(User.validate_email(email1))
        assume(User.validate_email(email2))
        assume(len(password1) >= 6)
        assume(len(password2) >= 6)
        
        # Ensure usernames are different (we're testing email uniqueness)
        assume(username1 != username2)
        
        # Ensure emails are the same (testing duplicate email)
        assume(email1 == email2)
        
        # Ensure no existing user with these credentials
        existing = User.query.filter(
            (User.username.in_([username1, username2])) | (User.email == email1)
        ).first()
        assume(existing is None)
        
        # Register first user successfully
        response1 = client.post('/api/auth/register', json={
            'username': username1,
            'email': email1,
            'password': password1,
            'role': 'student'
        })
        
        assert response1.status_code == 201, f"First registration failed: {response1.get_json()}"
        
        # Property: Attempting to register with same email should be rejected
        response2 = client.post('/api/auth/register', json={
            'username': username2,  # Different username
            'email': email2,  # Same as email1
            'password': password2,
            'role': 'student'
        })
        
        # Should be rejected with 409 Conflict
        assert response2.status_code == 409, f"Expected 409, got {response2.status_code}: {response2.get_json()}"
        
        data = response2.get_json()
        assert 'error' in data
        assert 'EMAIL_EXISTS' in data['error']['code'] or 'DUPLICATE' in data['error']['code'].upper()
