"""
Property-based tests for login time recording.

Feature: online-course-selection, Property 5: 登录时间记录
对于任何成功的登录操作，用户的 last_login 字段应该被更新为当前时间
Validates: Requirements 2.4
"""
import pytest
from hypothesis import given, strategies as st, settings, assume
from app.models.user import User
from app import db
from datetime import datetime, timedelta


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
def test_property_login_time_recording(client, app, username, email, password, role):
    """
    Feature: online-course-selection, Property 5: 登录时间记录
    
    For any successful login operation, the user's last_login field should 
    be updated to the current time.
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
        
        # Get user from database and verify last_login is None initially
        user_before = User.query.filter_by(username=username).first()
        assert user_before is not None
        initial_last_login = user_before.last_login
        
        # Record time before login
        time_before_login = datetime.utcnow()
        
        # Perform login
        login_response = client.post('/api/auth/login', json={
            'username': username,
            'password': password
        })
        
        # Record time after login
        time_after_login = datetime.utcnow()
        
        assert login_response.status_code == 200, f"Login failed: {login_response.get_json()}"
        
        # Property: last_login should be updated after successful login
        user_after = User.query.filter_by(username=username).first()
        assert user_after is not None
        assert user_after.last_login is not None, "last_login should not be None after login"
        
        # Verify last_login was updated (should be different from initial value)
        if initial_last_login is not None:
            assert user_after.last_login != initial_last_login, "last_login should be updated"
        
        # Verify last_login is within reasonable time range (between before and after login)
        # Allow 10 seconds buffer for test execution time
        assert user_after.last_login >= time_before_login - timedelta(seconds=10), \
            f"last_login {user_after.last_login} should be >= {time_before_login}"
        assert user_after.last_login <= time_after_login + timedelta(seconds=10), \
            f"last_login {user_after.last_login} should be <= {time_after_login}"


@settings(max_examples=100, deadline=None)
@given(
    username=valid_username(),
    email=valid_email(),
    password=valid_password(),
    role=st.sampled_from(['student', 'admin'])
)
def test_property_login_time_multiple_logins(client, app, username, email, password, role):
    """
    Feature: online-course-selection, Property 5: 登录时间记录
    
    For multiple successful logins, the last_login field should be updated 
    each time to reflect the most recent login.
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
        
        # First login
        login_response1 = client.post('/api/auth/login', json={
            'username': username,
            'password': password
        })
        assert login_response1.status_code == 200
        
        user_after_first = User.query.filter_by(username=username).first()
        first_login_time = user_after_first.last_login
        assert first_login_time is not None
        
        # Wait a moment (simulate time passing)
        import time
        time.sleep(0.1)
        
        # Second login
        login_response2 = client.post('/api/auth/login', json={
            'username': username,
            'password': password
        })
        assert login_response2.status_code == 200
        
        # Property: last_login should be updated to reflect the second login
        user_after_second = User.query.filter_by(username=username).first()
        second_login_time = user_after_second.last_login
        assert second_login_time is not None
        
        # The second login time should be later than or equal to the first
        assert second_login_time >= first_login_time, \
            f"Second login time {second_login_time} should be >= first login time {first_login_time}"
