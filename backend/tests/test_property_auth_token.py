"""
Property-based tests for authentication token validation.

Feature: online-course-selection, Property 17: 认证令牌验证
对于任何需要认证的端点，请求必须包含有效的认证令牌，无效或过期的令牌应该被拒绝
Validates: Requirements 10.4
"""
import pytest
from hypothesis import given, strategies as st, settings, assume, HealthCheck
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


@settings(max_examples=100, deadline=None, suppress_health_check=[HealthCheck.function_scoped_fixture, HealthCheck.filter_too_much])
@given(
    username=valid_username(),
    email=valid_email(),
    password=valid_password(),
    role=st.sampled_from(['student', 'admin'])
)
def test_property_auth_token_valid(client, app, username, email, password, role):
    """
    Feature: online-course-selection, Property 17: 认证令牌验证
    
    For any authenticated endpoint, a request with a valid authentication token 
    should be accepted.
    """
    # Ensure inputs are valid (do this before app context)
    assume(User.validate_username(username))
    assume(User.validate_email(email))
    assume(len(password) >= 6)
    
    with app.app_context():
        # Delete any existing user with same username or email to ensure clean state
        User.query.filter(
            (User.username == username) | (User.email == email)
        ).delete()
        db.session.commit()
        
        # Register user first
        register_response = client.post('/api/auth/register', json={
            'username': username,
            'email': email,
            'password': password,
            'role': role
        })
        
        assert register_response.status_code == 201, f"Registration failed: {register_response.get_json()}"
        
        # Login to get valid token
        login_response = client.post('/api/auth/login', json={
            'username': username,
            'password': password
        })
        
        assert login_response.status_code == 200, f"Login failed: {login_response.get_json()}"
        
        login_data = login_response.get_json()
        access_token = login_data['access_token']
        
        # Property: Request with valid token should be accepted
        profile_response = client.get('/api/auth/profile', headers={
            'Authorization': f'Bearer {access_token}'
        })
        
        assert profile_response.status_code == 200, \
            f"Expected 200 with valid token, got {profile_response.status_code}: {profile_response.get_json()}"
        
        profile_data = profile_response.get_json()
        assert 'user' in profile_data
        assert profile_data['user']['username'] == username
        assert profile_data['user']['email'] == email


@settings(max_examples=100, deadline=None)
@given(
    username=valid_username(),
    email=valid_email(),
    password=valid_password(),
    role=st.sampled_from(['student', 'admin'])
)
def test_property_auth_token_missing(client, app, username, email, password, role):
    """
    Feature: online-course-selection, Property 17: 认证令牌验证
    
    For any authenticated endpoint, a request without an authentication token 
    should be rejected.
    """
    with app.app_context():
        # Property: Request without token should be rejected
        profile_response = client.get('/api/auth/profile')
        
        # Should be rejected with 401 Unauthorized
        assert profile_response.status_code == 401, \
            f"Expected 401 without token, got {profile_response.status_code}: {profile_response.get_json()}"
        
        data = profile_response.get_json()
        assert 'msg' in data or 'error' in data, "Response should contain error message"


@settings(max_examples=100, deadline=None)
@given(
    invalid_token=st.text(min_size=10, max_size=200, alphabet=st.characters(blacklist_categories=('Cs',)))
)
def test_property_auth_token_invalid(client, app, invalid_token):
    """
    Feature: online-course-selection, Property 17: 认证令牌验证
    
    For any authenticated endpoint, a request with an invalid authentication token 
    should be rejected.
    """
    with app.app_context():
        # Ensure the invalid token doesn't accidentally match a valid format
        assume('.' in invalid_token)  # JWT tokens have dots
        
        # Property: Request with invalid token should be rejected
        profile_response = client.get('/api/auth/profile', headers={
            'Authorization': f'Bearer {invalid_token}'
        })
        
        # Should be rejected with 401 or 422 (Unprocessable Entity for malformed JWT)
        assert profile_response.status_code in [401, 422], \
            f"Expected 401 or 422 with invalid token, got {profile_response.status_code}: {profile_response.get_json()}"
        
        data = profile_response.get_json()
        assert 'msg' in data or 'error' in data, "Response should contain error message"


@settings(max_examples=100, deadline=None, suppress_health_check=[HealthCheck.function_scoped_fixture, HealthCheck.filter_too_much])
@given(
    username=valid_username(),
    email=valid_email(),
    password=valid_password(),
    role=st.sampled_from(['student', 'admin'])
)
def test_property_auth_token_refresh(client, app, username, email, password, role):
    """
    Feature: online-course-selection, Property 17: 认证令牌验证
    
    For the refresh endpoint, a valid refresh token should generate a new access token.
    """
    # Ensure inputs are valid (do this before app context)
    assume(User.validate_username(username))
    assume(User.validate_email(email))
    assume(len(password) >= 6)
    
    with app.app_context():
        # Delete any existing user with same username or email to ensure clean state
        User.query.filter(
            (User.username == username) | (User.email == email)
        ).delete()
        db.session.commit()
        
        # Register user first
        register_response = client.post('/api/auth/register', json={
            'username': username,
            'email': email,
            'password': password,
            'role': role
        })
        
        assert register_response.status_code == 201, f"Registration failed: {register_response.get_json()}"
        
        # Login to get tokens
        login_response = client.post('/api/auth/login', json={
            'username': username,
            'password': password
        })
        
        assert login_response.status_code == 200, f"Login failed: {login_response.get_json()}"
        
        login_data = login_response.get_json()
        refresh_token = login_data['refresh_token']
        
        # Property: Valid refresh token should generate new access token
        refresh_response = client.post('/api/auth/refresh', headers={
            'Authorization': f'Bearer {refresh_token}'
        })
        
        assert refresh_response.status_code == 200, \
            f"Expected 200 with valid refresh token, got {refresh_response.status_code}: {refresh_response.get_json()}"
        
        refresh_data = refresh_response.get_json()
        assert 'access_token' in refresh_data, "Response should contain new access_token"
        assert refresh_data['access_token'], "New access token should not be empty"
        
        # Verify the new access token works
        profile_response = client.get('/api/auth/profile', headers={
            'Authorization': f'Bearer {refresh_data["access_token"]}'
        })
        
        assert profile_response.status_code == 200, "New access token should work"
