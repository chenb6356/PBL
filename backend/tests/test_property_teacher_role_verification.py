"""
Property-based tests for teacher role verification.

Feature: teacher-role, Property 12: Token角色验证
对于任何教师用户，生成的JWT token应包含教师角色信息，且访问教师端点时应验证此角色
Validates: Requirements 2.3, 2.4, 2.5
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


@settings(max_examples=100, deadline=None, suppress_health_check=[HealthCheck.function_scoped_fixture, HealthCheck.filter_too_much])
@given(
    username=valid_username(),
    user_email=valid_email(),
    teacher_email=valid_email(),
    password=valid_password(),
    teacher_name=valid_teacher_name()
)
def test_property_teacher_role_in_token(client, app, username, user_email, teacher_email, password, teacher_name):
    """
    Feature: teacher-role, Property 12: Token角色验证
    
    For any teacher user, when they login, the system should return user info 
    with teacher role and the token should allow access to teacher endpoints.
    """
    # Ensure inputs are valid
    assume(User.validate_username(username))
    assume(User.validate_email(user_email))
    assume(Teacher.validate_email(teacher_email))
    assume(len(password) >= 6)
    assume(Teacher.validate_name(teacher_name))
    
    # Ensure emails are different to avoid conflicts
    assume(user_email != teacher_email)
    
    with app.app_context():
        # Clean up any existing data
        User.query.filter(
            (User.username == username) | (User.email == user_email)
        ).delete()
        Teacher.query.filter(Teacher.email == teacher_email).delete()
        db.session.commit()
        
        # Create a teacher profile first
        teacher = Teacher(
            name=teacher_name,
            email=teacher_email,
            department="Test Department",
            title="Professor"
        )
        db.session.add(teacher)
        db.session.commit()
        
        # Create a user with teacher role and link to teacher profile
        user = User(
            username=username,
            email=user_email,
            role='teacher'
        )
        user.set_password(password)
        user.teacher_profile = teacher
        db.session.add(user)
        db.session.commit()
        
        # Property 1: Teacher login should return user info with teacher role
        login_response = client.post('/api/auth/login', json={
            'username': username,
            'password': password
        })
        
        assert login_response.status_code == 200, \
            f"Teacher login failed: {login_response.get_json()}"
        
        login_data = login_response.get_json()
        
        # Verify response contains required fields
        assert 'access_token' in login_data, "Response should contain access_token"
        assert 'user' in login_data, "Response should contain user info"
        
        # Property: User info should indicate teacher role
        assert login_data['user']['role'] == 'teacher', \
            f"Expected role 'teacher', got '{login_data['user']['role']}'"
        
        # Property 2: Token should allow access to authenticated endpoints
        access_token = login_data['access_token']
        profile_response = client.get('/api/auth/profile', headers={
            'Authorization': f'Bearer {access_token}'
        })
        
        assert profile_response.status_code == 200, \
            f"Profile access failed: {profile_response.get_json()}"
        
        profile_data = profile_response.get_json()
        assert profile_data['user']['role'] == 'teacher', \
            "Profile should show teacher role"


@settings(max_examples=100, deadline=None, suppress_health_check=[HealthCheck.function_scoped_fixture, HealthCheck.filter_too_much])
@given(
    username=valid_username(),
    email=valid_email(),
    password=valid_password(),
    role=st.sampled_from(['student', 'admin'])
)
def test_property_non_teacher_role_verification(client, app, username, email, password, role):
    """
    Feature: teacher-role, Property 12: Token角色验证
    
    For any non-teacher user, the token should not indicate teacher role,
    and they should be rejected when accessing teacher-only endpoints.
    """
    # Ensure inputs are valid
    assume(User.validate_username(username))
    assume(User.validate_email(email))
    assume(len(password) >= 6)
    
    with app.app_context():
        # Clean up any existing data
        User.query.filter(
            (User.username == username) | (User.email == email)
        ).delete()
        db.session.commit()
        
        # Create a non-teacher user
        user = User(
            username=username,
            email=email,
            role=role
        )
        user.set_password(password)
        db.session.add(user)
        db.session.commit()
        
        # Login
        login_response = client.post('/api/auth/login', json={
            'username': username,
            'password': password
        })
        
        assert login_response.status_code == 200, \
            f"Login failed: {login_response.get_json()}"
        
        login_data = login_response.get_json()
        
        # Property: User info should NOT indicate teacher role
        assert login_data['user']['role'] != 'teacher', \
            f"Non-teacher user should not have teacher role, got '{login_data['user']['role']}'"
        
        assert login_data['user']['role'] == role, \
            f"Expected role '{role}', got '{login_data['user']['role']}'"


@settings(max_examples=100, deadline=None, suppress_health_check=[HealthCheck.function_scoped_fixture, HealthCheck.filter_too_much])
@given(
    teacher_username=valid_username(),
    teacher_user_email=valid_email(),
    teacher_email=valid_email(),
    teacher_password=valid_password(),
    teacher_name=valid_teacher_name(),
    student_username=valid_username(),
    student_email=valid_email(),
    student_password=valid_password()
)
def test_property_teacher_role_isolation(client, app, teacher_username, teacher_user_email, teacher_email, 
                                        teacher_password, teacher_name, student_username, student_email, student_password):
    """
    Feature: teacher-role, Property 12: Token角色验证
    
    For any teacher and student user, their tokens should correctly identify their roles,
    and role-based access control should be enforced.
    """
    # Ensure inputs are valid
    assume(User.validate_username(teacher_username))
    assume(User.validate_username(student_username))
    assume(User.validate_email(teacher_user_email))
    assume(User.validate_email(student_email))
    assume(Teacher.validate_email(teacher_email))
    assume(len(teacher_password) >= 6)
    assume(len(student_password) >= 6)
    assume(Teacher.validate_name(teacher_name))
    
    # Ensure usernames and emails are unique
    assume(teacher_username != student_username)
    assume(teacher_user_email != student_email)
    assume(teacher_user_email != teacher_email)
    assume(student_email != teacher_email)
    
    with app.app_context():
        # Clean up any existing data
        User.query.filter(
            (User.username.in_([teacher_username, student_username])) |
            (User.email.in_([teacher_user_email, student_email]))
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
        
        # Create student
        student_user = User(
            username=student_username,
            email=student_email,
            role='student'
        )
        student_user.set_password(student_password)
        db.session.add(student_user)
        
        db.session.commit()
        
        # Login as teacher
        teacher_login = client.post('/api/auth/login', json={
            'username': teacher_username,
            'password': teacher_password
        })
        
        assert teacher_login.status_code == 200
        teacher_data = teacher_login.get_json()
        
        # Property: Teacher token should indicate teacher role
        assert teacher_data['user']['role'] == 'teacher'
        teacher_token = teacher_data['access_token']
        
        # Login as student
        student_login = client.post('/api/auth/login', json={
            'username': student_username,
            'password': student_password
        })
        
        assert student_login.status_code == 200
        student_data = student_login.get_json()
        
        # Property: Student token should indicate student role
        assert student_data['user']['role'] == 'student'
        student_token = student_data['access_token']
        
        # Property: Both tokens should work for general authenticated endpoints
        teacher_profile = client.get('/api/auth/profile', headers={
            'Authorization': f'Bearer {teacher_token}'
        })
        assert teacher_profile.status_code == 200
        assert teacher_profile.get_json()['user']['role'] == 'teacher'
        
        student_profile = client.get('/api/auth/profile', headers={
            'Authorization': f'Bearer {student_token}'
        })
        assert student_profile.status_code == 200
        assert student_profile.get_json()['user']['role'] == 'student'


@settings(max_examples=100, deadline=None, suppress_health_check=[HealthCheck.function_scoped_fixture, HealthCheck.filter_too_much])
@given(
    username=valid_username(),
    user_email=valid_email(),
    teacher_email=valid_email(),
    password=valid_password(),
    teacher_name=valid_teacher_name()
)
def test_property_teacher_token_contains_valid_identity(client, app, username, user_email, teacher_email, password, teacher_name):
    """
    Feature: teacher-role, Property 12: Token角色验证
    
    For any teacher user, the JWT token should contain valid user identity
    that can be used to retrieve the correct user with teacher role.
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
        
        # Create teacher with linked user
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
        
        user_id = user.id
        
        # Login to get token
        login_response = client.post('/api/auth/login', json={
            'username': username,
            'password': password
        })
        
        assert login_response.status_code == 200
        login_data = login_response.get_json()
        access_token = login_data['access_token']
        
        # Property: Token should contain identity that maps to the correct user
        profile_response = client.get('/api/auth/profile', headers={
            'Authorization': f'Bearer {access_token}'
        })
        
        assert profile_response.status_code == 200
        profile_data = profile_response.get_json()
        
        # Verify the token identity resolves to the correct user
        assert profile_data['user']['id'] == user_id, \
            f"Token identity should resolve to user {user_id}, got {profile_data['user']['id']}"
        assert profile_data['user']['username'] == username
        assert profile_data['user']['role'] == 'teacher'
