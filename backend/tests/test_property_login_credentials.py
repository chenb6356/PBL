"""
Property-based tests for login credentials validation.

Feature: online-course-selection, Property 4: 登录凭据验证
对于任何已注册用户，使用正确的用户名和密码应该成功登录并返回有效令牌，使用错误凭据应该被拒绝
Validates: Requirements 2.1, 2.2, 2.3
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
    username=valid_username(),
    email=valid_email(),
    password=valid_password(),
    role=st.sampled_from(['student', 'admin'])
)
def test_property_login_credentials_correct(client, app, username, email, password, role):
    """
    Feature: online-course-selection, Property 4: 登录凭据验证
    
    For any registered user, using correct username and password should 
    successfully login and return a valid token.
    """
    with app.app_context():
        # Ensure inputs are valid
        assume(User.validate_username(username))
        assume(User.validate_email(email))
        assume(len(password) >= 6)
        
        # Ensure no existing user with these credentials
        existing = User.query.filter(
            (User.username == username) | (User.email == email)
        ).first()
        assume(existing is None)
        
        # Register user first
        register_response = client.post('/api/auth/register', json={
            'username': username,
            'email': email,
            'password': password,
            'role': role
        })
        
        assert register_response.status_code == 201, f"Registration failed: {register_response.get_json()}"
        
        # Property: Login with correct credentials should succeed
        login_response = client.post('/api/auth/login', json={
            'username': username,
            'password': password
        })
        
        assert login_response.status_code == 200, f"Expected 200, got {login_response.status_code}: {login_response.get_json()}"
        
        data = login_response.get_json()
        
        # Verify response contains required fields
        assert 'access_token' in data, "Response should contain access_token"
        assert 'refresh_token' in data, "Response should contain refresh_token"
        assert 'user' in data, "Response should contain user info"
        
        # Verify tokens are not empty
        assert data['access_token'], "Access token should not be empty"
        assert data['refresh_token'], "Refresh token should not be empty"
        
        # Verify user info matches
        assert data['user']['username'] == username
        assert data['user']['email'] == email
        assert data['user']['role'] == role


@settings(max_examples=100, deadline=None)
@given(
    username=valid_username(),
    email=valid_email(),
    correct_password=valid_password(),
    wrong_password=valid_password(),
    role=st.sampled_from(['student', 'admin'])
)
def test_property_login_credentials_incorrect(client, app, username, email, correct_password, wrong_password, role):
    """
    Feature: online-course-selection, Property 4: 登录凭据验证
    
    For any registered user, using incorrect password should be rejected.
    """
    with app.app_context():
        # Ensure inputs are valid
        assume(User.validate_username(username))
        assume(User.validate_email(email))
        assume(len(correct_password) >= 6)
        assume(len(wrong_password) >= 6)
        
        # Ensure passwords are different
        assume(correct_password != wrong_password)
        
        # Ensure no existing user with these credentials
        existing = User.query.filter(
            (User.username == username) | (User.email == email)
        ).first()
        assume(existing is None)
        
        # Register user first
        register_response = client.post('/api/auth/register', json={
            'username': username,
            'email': email,
            'password': correct_password,
            'role': role
        })
        
        assert register_response.status_code == 201, f"Registration failed: {register_response.get_json()}"
        
        # Property: Login with incorrect password should be rejected
        login_response = client.post('/api/auth/login', json={
            'username': username,
            'password': wrong_password
        })
        
        # Should be rejected with 401 Unauthorized
        assert login_response.status_code == 401, f"Expected 401, got {login_response.status_code}: {login_response.get_json()}"
        
        data = login_response.get_json()
        assert 'error' in data, "Response should contain error"
        assert 'INVALID_CREDENTIALS' in data['error']['code'] or 'UNAUTHORIZED' in data['error']['code'].upper()


@settings(max_examples=100, deadline=None)
@given(
    username=valid_username(),
    password=valid_password()
)
def test_property_login_credentials_nonexistent_user(client, app, username, password):
    """
    Feature: online-course-selection, Property 4: 登录凭据验证
    
    For any non-existent username, login attempt should be rejected.
    """
    with app.app_context():
        # Ensure inputs are valid
        assume(User.validate_username(username))
        assume(len(password) >= 6)
        
        # Ensure user does not exist
        existing = User.query.filter_by(username=username).first()
        assume(existing is None)
        
        # Property: Login with non-existent username should be rejected
        login_response = client.post('/api/auth/login', json={
            'username': username,
            'password': password
        })
        
        # Should be rejected with 401 Unauthorized
        assert login_response.status_code == 401, f"Expected 401, got {login_response.status_code}: {login_response.get_json()}"
        
        data = login_response.get_json()
        assert 'error' in data, "Response should contain error"
