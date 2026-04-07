"""
Property-based tests for permission boundary isolation.

Feature: teacher-role, Property 10: 权限边界隔离
对于任何教师用户，不能访问管理员专用功能，尝试访问应返回权限错误
Validates: Requirements 8.3
"""
import pytest
from hypothesis import given, strategies as st, settings, assume, HealthCheck
from app.models.user import User
from app.models.teacher import Teacher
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


@st.composite
def valid_teacher_name(draw):
    """Generate valid teacher names"""
    length = draw(st.integers(min_value=1, max_value=100))
    name = draw(st.text(min_size=length, max_size=length, alphabet=st.characters(blacklist_categories=('Cs', 'Cc'))))
    return name.strip() or "Teacher"


# Admin-only endpoints to test
ADMIN_ENDPOINTS = [
    ('/api/admin/users', 'GET'),
    ('/api/teachers', 'POST'),
    ('/api/teachers/1', 'PUT'),
    ('/api/teachers/1', 'DELETE'),
    ('/api/admin/courses', 'POST'),
    ('/api/admin/courses/1', 'PUT'),
    ('/api/admin/courses/1', 'DELETE'),
    ('/api/categories', 'POST'),
    ('/api/categories/1', 'PUT'),
    ('/api/categories/1', 'DELETE'),
]


@settings(max_examples=100, deadline=None, suppress_health_check=[HealthCheck.function_scoped_fixture, HealthCheck.filter_too_much])
@given(
    username=valid_username(),
    user_email=valid_email(),
    teacher_email=valid_email(),
    password=valid_password(),
    teacher_name=valid_teacher_name(),
    endpoint_index=st.integers(min_value=0, max_value=len(ADMIN_ENDPOINTS)-1)
)
def test_property_teacher_cannot_access_admin_endpoints(client, app, username, user_email, 
                                                         teacher_email, password, teacher_name, 
                                                         endpoint_index):
    """
    Feature: teacher-role, Property 10: 权限边界隔离
    
    For any teacher user, attempting to access any admin-only endpoint should
    return a permission error (403 Forbidden).
    """
    # Ensure inputs are valid
    assume(User.validate_username(username))
    assume(User.validate_email(user_email))
    assume(Teacher.validate_email(teacher_email))
    assume(len(password) >= 6)
    assume(Teacher.validate_name(teacher_name))
    assume(user_email != teacher_email)
    
    with app.app_context():
        # Clean up any existing data
        User.query.filter(
            (User.username == username) | (User.email == user_email)
        ).delete()
        Teacher.query.filter(Teacher.email == teacher_email).delete()
        db.session.commit()
        
        # Create a teacher profile
        teacher = Teacher(
            name=teacher_name,
            email=teacher_email,
            department="Test Department",
            title="Professor"
        )
        db.session.add(teacher)
        db.session.commit()
        
        # Create a teacher user
        user = User(
            username=username,
            email=user_email,
            role='teacher'
        )
        user.set_password(password)
        user.teacher_profile = teacher
        db.session.add(user)
        db.session.commit()
    
    # Login as teacher
    login_response = client.post('/api/auth/login', json={
        'username': username,
        'password': password
    })
    
    assert login_response.status_code == 200, \
        f"Teacher login failed: {login_response.get_json()}"
    
    teacher_token = login_response.get_json()['access_token']
    
    # Property: Teacher should not be able to access admin endpoints
    endpoint, method = ADMIN_ENDPOINTS[endpoint_index]
    
    if method == 'GET':
        response = client.get(endpoint, headers={
            'Authorization': f'Bearer {teacher_token}'
        })
    elif method == 'POST':
        response = client.post(endpoint, json={}, headers={
            'Authorization': f'Bearer {teacher_token}'
        })
    elif method == 'PUT':
        response = client.put(endpoint, json={}, headers={
            'Authorization': f'Bearer {teacher_token}'
        })
    elif method == 'DELETE':
        response = client.delete(endpoint, headers={
            'Authorization': f'Bearer {teacher_token}'
        })
    
    # Property: Access should be denied with 403 Forbidden
    assert response.status_code == 403, \
        f"Teacher should not access {method} {endpoint}, expected 403 but got {response.status_code}"
    
    # Verify error response contains appropriate message
    error_data = response.get_json()
    assert 'error' in error_data, "Response should contain error field"
    assert error_data['error']['code'] == 'ADMIN_REQUIRED', \
        f"Expected error code 'ADMIN_REQUIRED', got '{error_data['error']['code']}'"


@settings(max_examples=100, deadline=None, suppress_health_check=[HealthCheck.function_scoped_fixture, HealthCheck.filter_too_much])
@given(
    teacher_username=valid_username(),
    teacher_user_email=valid_email(),
    teacher_email=valid_email(),
    teacher_password=valid_password(),
    teacher_name=valid_teacher_name(),
    admin_username=valid_username(),
    admin_email=valid_email(),
    admin_password=valid_password()
)
def test_property_admin_can_access_but_teacher_cannot(client, app, teacher_username, teacher_user_email,
                                                       teacher_email, teacher_password, teacher_name,
                                                       admin_username, admin_email, admin_password):
    """
    Feature: teacher-role, Property 10: 权限边界隔离
    
    For any admin endpoint, admin users should have access while teacher users
    should be denied access. This tests the permission boundary.
    """
    # Ensure inputs are valid
    assume(User.validate_username(teacher_username))
    assume(User.validate_username(admin_username))
    assume(User.validate_email(teacher_user_email))
    assume(User.validate_email(admin_email))
    assume(Teacher.validate_email(teacher_email))
    assume(len(teacher_password) >= 6)
    assume(len(admin_password) >= 6)
    assume(Teacher.validate_name(teacher_name))
    
    # Ensure usernames and emails are unique
    assume(teacher_username != admin_username)
    assume(teacher_user_email != admin_email)
    assume(teacher_user_email != teacher_email)
    assume(admin_email != teacher_email)
    
    with app.app_context():
        # Clean up any existing data
        User.query.filter(
            (User.username.in_([teacher_username, admin_username])) |
            (User.email.in_([teacher_user_email, admin_email]))
        ).delete()
        Teacher.query.filter(Teacher.email == teacher_email).delete()
        db.session.commit()
        
        # Create teacher
        teacher = Teacher(
            name=teacher_name,
            email=teacher_email,
            department="Test Department"
        )
        db.session.add(teacher)
        db.session.commit()
        
        teacher_user = User(
            username=teacher_username,
            email=teacher_user_email,
            role='teacher'
        )
        teacher_user.set_password(teacher_password)
        teacher_user.teacher_profile = teacher
        db.session.add(teacher_user)
        
        # Create admin
        admin_user = User(
            username=admin_username,
            email=admin_email,
            role='admin'
        )
        admin_user.set_password(admin_password)
        db.session.add(admin_user)
        
        db.session.commit()
    
    # Login as teacher
    teacher_login = client.post('/api/auth/login', json={
        'username': teacher_username,
        'password': teacher_password
    })
    assert teacher_login.status_code == 200
    teacher_token = teacher_login.get_json()['access_token']
    
    # Login as admin
    admin_login = client.post('/api/auth/login', json={
        'username': admin_username,
        'password': admin_password
    })
    assert admin_login.status_code == 200
    admin_token = admin_login.get_json()['access_token']
    
    # Test a sample admin endpoint (GET /api/admin/users)
    # Property: Admin should have access
    admin_response = client.get('/api/admin/users', headers={
        'Authorization': f'Bearer {admin_token}'
    })
    assert admin_response.status_code == 200, \
        f"Admin should access /api/admin/users, got {admin_response.status_code}"
    
    # Property: Teacher should be denied
    teacher_response = client.get('/api/admin/users', headers={
        'Authorization': f'Bearer {teacher_token}'
    })
    assert teacher_response.status_code == 403, \
        f"Teacher should not access /api/admin/users, expected 403 but got {teacher_response.status_code}"


@settings(max_examples=100, deadline=None, suppress_health_check=[HealthCheck.function_scoped_fixture, HealthCheck.filter_too_much])
@given(
    username=valid_username(),
    user_email=valid_email(),
    teacher_email=valid_email(),
    password=valid_password(),
    teacher_name=valid_teacher_name()
)
def test_property_teacher_access_own_endpoints_only(client, app, username, user_email, 
                                                     teacher_email, password, teacher_name):
    """
    Feature: teacher-role, Property 10: 权限边界隔离
    
    For any teacher user, they should be able to access teacher-specific endpoints
    but not admin endpoints. This tests the permission boundary is correctly enforced.
    """
    # Ensure inputs are valid
    assume(User.validate_username(username))
    assume(User.validate_email(user_email))
    assume(Teacher.validate_email(teacher_email))
    assume(len(password) >= 6)
    assume(Teacher.validate_name(teacher_name))
    assume(user_email != teacher_email)
    
    with app.app_context():
        # Clean up any existing data
        User.query.filter(
            (User.username == username) | (User.email == user_email)
        ).delete()
        Teacher.query.filter(Teacher.email == teacher_email).delete()
        db.session.commit()
        
        # Create teacher with user
        teacher = Teacher(
            name=teacher_name,
            email=teacher_email,
            department="Test Department"
        )
        db.session.add(teacher)
        db.session.commit()
        
        user = User(
            username=username,
            email=user_email,
            role='teacher'
        )
        user.set_password(password)
        user.teacher_profile = teacher
        db.session.add(user)
        db.session.commit()
    
    # Login as teacher
    login_response = client.post('/api/auth/login', json={
        'username': username,
        'password': password
    })
    
    assert login_response.status_code == 200
    teacher_token = login_response.get_json()['access_token']
    
    # Property: Teacher can access teacher endpoints
    teacher_courses_response = client.get('/api/teacher/courses', headers={
        'Authorization': f'Bearer {teacher_token}'
    })
    assert teacher_courses_response.status_code == 200, \
        f"Teacher should access /api/teacher/courses, got {teacher_courses_response.status_code}"
    
    # Property: Teacher cannot access admin endpoints
    admin_users_response = client.get('/api/admin/users', headers={
        'Authorization': f'Bearer {teacher_token}'
    })
    assert admin_users_response.status_code == 403, \
        f"Teacher should not access /api/admin/users, expected 403 but got {admin_users_response.status_code}"
    
    # Verify error message
    error_data = admin_users_response.get_json()
    assert 'error' in error_data
    assert error_data['error']['code'] == 'ADMIN_REQUIRED'


@settings(max_examples=100, deadline=None, suppress_health_check=[HealthCheck.function_scoped_fixture, HealthCheck.filter_too_much])
@given(
    username=valid_username(),
    user_email=valid_email(),
    teacher_email=valid_email(),
    password=valid_password(),
    teacher_name=valid_teacher_name()
)
def test_property_permission_error_format(client, app, username, user_email, 
                                          teacher_email, password, teacher_name):
    """
    Feature: teacher-role, Property 10: 权限边界隔离
    
    For any teacher user attempting to access admin endpoints, the error response
    should follow a consistent format with appropriate error code and message.
    """
    # Ensure inputs are valid
    assume(User.validate_username(username))
    assume(User.validate_email(user_email))
    assume(Teacher.validate_email(teacher_email))
    assume(len(password) >= 6)
    assume(Teacher.validate_name(teacher_name))
    assume(user_email != teacher_email)
    
    with app.app_context():
        # Clean up any existing data
        User.query.filter(
            (User.username == username) | (User.email == user_email)
        ).delete()
        Teacher.query.filter(Teacher.email == teacher_email).delete()
        db.session.commit()
        
        # Create teacher
        teacher = Teacher(
            name=teacher_name,
            email=teacher_email,
            department="Test Department"
        )
        db.session.add(teacher)
        db.session.commit()
        
        user = User(
            username=username,
            email=user_email,
            role='teacher'
        )
        user.set_password(password)
        user.teacher_profile = teacher
        db.session.add(user)
        db.session.commit()
    
    # Login as teacher
    login_response = client.post('/api/auth/login', json={
        'username': username,
        'password': password
    })
    
    assert login_response.status_code == 200
    teacher_token = login_response.get_json()['access_token']
    
    # Try to access admin endpoint
    response = client.get('/api/admin/users', headers={
        'Authorization': f'Bearer {teacher_token}'
    })
    
    # Property: Response should be 403
    assert response.status_code == 403
    
    # Property: Error response should have consistent format
    error_data = response.get_json()
    assert 'error' in error_data, "Response should contain 'error' field"
    assert 'code' in error_data['error'], "Error should contain 'code' field"
    assert 'message' in error_data['error'], "Error should contain 'message' field"
    
    # Property: Error code should be ADMIN_REQUIRED
    assert error_data['error']['code'] == 'ADMIN_REQUIRED', \
        f"Expected error code 'ADMIN_REQUIRED', got '{error_data['error']['code']}'"
    
    # Property: Error message should be informative
    assert len(error_data['error']['message']) > 0, \
        "Error message should not be empty"
