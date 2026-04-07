"""
Property-based tests for teacher login information completeness.

Feature: teacher-role, Property 3: 教师登录返回完整信息
对于任何教师用户，成功登录后返回的数据应包含用户信息和教师详细信息
Validates: Requirements 2.2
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


@st.composite
def valid_department(draw):
    """Generate valid department names"""
    length = draw(st.integers(min_value=1, max_value=100))
    dept = draw(st.text(min_size=length, max_size=length, alphabet=st.characters(blacklist_categories=('Cs', 'Cc'))))
    return dept.strip() or "Department"


@st.composite
def valid_title(draw):
    """Generate valid teacher titles"""
    titles = ['Professor', 'Associate Professor', 'Assistant Professor', 'Lecturer', 'Instructor']
    return draw(st.sampled_from(titles))


@settings(max_examples=100, deadline=None, suppress_health_check=[HealthCheck.function_scoped_fixture, HealthCheck.filter_too_much])
@given(
    username=valid_username(),
    user_email=valid_email(),
    teacher_email=valid_email(),
    password=valid_password(),
    teacher_name=valid_teacher_name(),
    department=valid_department(),
    title=valid_title()
)
def test_property_teacher_login_returns_complete_info(client, app, username, user_email, teacher_email, 
                                                      password, teacher_name, department, title):
    """
    Feature: teacher-role, Property 3: 教师登录返回完整信息
    
    For any teacher user, when they successfully login, the response should contain
    both user information and teacher profile details.
    
    This property ensures that:
    1. The response contains 'user' field with user account information
    2. The response contains 'teacher_profile' field with teacher details
    3. All required user fields are present (id, username, email, role)
    4. All required teacher fields are present (id, name, email, department, title)
    5. The user role is correctly set to 'teacher'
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
            department=department,
            title=title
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
        
        # Store IDs for verification
        user_id = user.id
        teacher_id = teacher.id
        
        # Perform login
        login_response = client.post('/api/auth/login', json={
            'username': username,
            'password': password
        })
        
        # Property 1: Login should succeed
        assert login_response.status_code == 200, \
            f"Teacher login failed with status {login_response.status_code}: {login_response.get_json()}"
        
        login_data = login_response.get_json()
        
        # Property 2: Response should contain access_token
        assert 'access_token' in login_data, \
            "Login response should contain 'access_token'"
        
        # Property 3: Response should contain user information
        assert 'user' in login_data, \
            "Login response should contain 'user' field"
        
        user_data = login_data['user']
        
        # Property 4: User information should contain all required fields
        required_user_fields = ['id', 'username', 'email', 'role']
        for field in required_user_fields:
            assert field in user_data, \
                f"User data should contain '{field}' field"
        
        # Property 5: User data should match the created user
        assert user_data['id'] == user_id, \
            f"User ID should be {user_id}, got {user_data['id']}"
        assert user_data['username'] == username, \
            f"Username should be '{username}', got '{user_data['username']}'"
        assert user_data['email'] == user_email, \
            f"User email should be '{user_email}', got '{user_data['email']}'"
        assert user_data['role'] == 'teacher', \
            f"User role should be 'teacher', got '{user_data['role']}'"
        
        # Property 6: Response should contain teacher_profile information
        assert 'teacher_profile' in login_data, \
            "Login response for teacher should contain 'teacher_profile' field"
        
        teacher_data = login_data['teacher_profile']
        
        # Property 7: Teacher profile should contain all required fields
        required_teacher_fields = ['id', 'name', 'email', 'department', 'title']
        for field in required_teacher_fields:
            assert field in teacher_data, \
                f"Teacher profile should contain '{field}' field"
        
        # Property 8: Teacher data should match the created teacher
        assert teacher_data['id'] == teacher_id, \
            f"Teacher ID should be {teacher_id}, got {teacher_data['id']}"
        assert teacher_data['name'] == teacher_name, \
            f"Teacher name should be '{teacher_name}', got '{teacher_data['name']}'"
        assert teacher_data['email'] == teacher_email, \
            f"Teacher email should be '{teacher_email}', got '{teacher_data['email']}'"
        assert teacher_data['department'] == department, \
            f"Department should be '{department}', got '{teacher_data['department']}'"
        assert teacher_data['title'] == title, \
            f"Title should be '{title}', got '{teacher_data['title']}'"


@settings(max_examples=100, deadline=None, suppress_health_check=[HealthCheck.function_scoped_fixture, HealthCheck.filter_too_much])
@given(
    username=valid_username(),
    email=valid_email(),
    password=valid_password(),
    role=st.sampled_from(['student', 'admin'])
)
def test_property_non_teacher_login_no_teacher_profile(client, app, username, email, password, role):
    """
    Feature: teacher-role, Property 3: 教师登录返回完整信息
    
    For any non-teacher user, when they login, the response should NOT contain
    teacher_profile field, only user information.
    
    This ensures that teacher_profile is only included for teacher users.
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
        
        # Perform login
        login_response = client.post('/api/auth/login', json={
            'username': username,
            'password': password
        })
        
        # Property 1: Login should succeed
        assert login_response.status_code == 200, \
            f"Login failed with status {login_response.status_code}"
        
        login_data = login_response.get_json()
        
        # Property 2: Response should contain user information
        assert 'user' in login_data, \
            "Login response should contain 'user' field"
        
        # Property 3: User role should NOT be teacher
        assert login_data['user']['role'] != 'teacher', \
            f"Non-teacher user should not have teacher role, got '{login_data['user']['role']}'"
        
        # Property 4: Response should NOT contain teacher_profile for non-teachers
        assert 'teacher_profile' not in login_data, \
            "Login response for non-teacher should NOT contain 'teacher_profile' field"


@settings(max_examples=100, deadline=None, suppress_health_check=[HealthCheck.function_scoped_fixture, HealthCheck.filter_too_much])
@given(
    username=valid_username(),
    user_email=valid_email(),
    teacher_email=valid_email(),
    password=valid_password(),
    teacher_name=valid_teacher_name(),
    department=valid_department(),
    title=valid_title(),
    phone=st.one_of(st.none(), st.text(min_size=10, max_size=20, alphabet=st.characters(whitelist_categories=('Nd',)))),
    bio=st.one_of(st.none(), st.text(min_size=0, max_size=500, alphabet=st.characters(blacklist_categories=('Cs', 'Cc'))))
)
def test_property_teacher_login_includes_optional_fields(client, app, username, user_email, teacher_email, 
                                                         password, teacher_name, department, title, phone, bio):
    """
    Feature: teacher-role, Property 3: 教师登录返回完整信息
    
    For any teacher user with optional fields (phone, bio), when they login,
    the response should include these optional fields in the teacher_profile.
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
        
        # Create a teacher profile with optional fields
        teacher = Teacher(
            name=teacher_name,
            email=teacher_email,
            department=department,
            title=title,
            phone=phone,
            bio=bio
        )
        db.session.add(teacher)
        db.session.commit()
        
        # Create a user with teacher role
        user = User(
            username=username,
            email=user_email,
            role='teacher'
        )
        user.set_password(password)
        user.teacher_profile = teacher
        db.session.add(user)
        db.session.commit()
        
        # Perform login
        login_response = client.post('/api/auth/login', json={
            'username': username,
            'password': password
        })
        
        assert login_response.status_code == 200
        login_data = login_response.get_json()
        
        # Property: Teacher profile should include optional fields
        assert 'teacher_profile' in login_data
        teacher_data = login_data['teacher_profile']
        
        # Verify optional fields are present
        assert 'phone' in teacher_data, \
            "Teacher profile should include 'phone' field"
        assert 'bio' in teacher_data, \
            "Teacher profile should include 'bio' field"
        
        # Verify optional field values match
        assert teacher_data['phone'] == phone, \
            f"Phone should be {phone}, got {teacher_data['phone']}"
        assert teacher_data['bio'] == bio, \
            f"Bio should be {bio}, got {teacher_data['bio']}"


@settings(max_examples=100, deadline=None, suppress_health_check=[HealthCheck.function_scoped_fixture, HealthCheck.filter_too_much])
@given(
    username=valid_username(),
    user_email=valid_email(),
    teacher_email=valid_email(),
    password=valid_password(),
    teacher_name=valid_teacher_name()
)
def test_property_teacher_login_without_profile_link(client, app, username, user_email, teacher_email, 
                                                     password, teacher_name):
    """
    Feature: teacher-role, Property 3: 教师登录返回完整信息
    
    Edge case: For a user with teacher role but no linked teacher profile,
    the login should succeed but teacher_profile should not be included.
    
    This tests the robustness of the system when data is inconsistent.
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
        
        # Create a user with teacher role but NO linked teacher profile
        user = User(
            username=username,
            email=user_email,
            role='teacher'
        )
        user.set_password(password)
        db.session.add(user)
        db.session.commit()
        
        # Perform login
        login_response = client.post('/api/auth/login', json={
            'username': username,
            'password': password
        })
        
        # Property 1: Login should still succeed
        assert login_response.status_code == 200, \
            f"Login should succeed even without teacher profile link"
        
        login_data = login_response.get_json()
        
        # Property 2: User info should be present with teacher role
        assert 'user' in login_data
        assert login_data['user']['role'] == 'teacher'
        
        # Property 3: Teacher profile should NOT be included when not linked
        assert 'teacher_profile' not in login_data, \
            "Teacher profile should not be included when user has no linked profile"
