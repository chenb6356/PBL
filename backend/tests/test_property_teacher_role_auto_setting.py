"""
Property-based tests for automatic teacher role setting.

Feature: teacher-role, Property 2: 教师角色自动设置
对于任何用户账户，当关联到教师信息时，用户的角色应自动设置为'teacher'
Validates: Requirements 1.2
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
def valid_role(draw):
    """Generate valid user roles (excluding teacher)"""
    return draw(st.sampled_from(['student', 'admin']))


@settings(max_examples=100, deadline=None, suppress_health_check=[HealthCheck.function_scoped_fixture, HealthCheck.filter_too_much])
@given(
    username=valid_username(),
    user_email=valid_email(),
    teacher_email=valid_email(),
    password=valid_password(),
    teacher_name=valid_teacher_name(),
    initial_role=valid_role()
)
def test_property_automatic_teacher_role_on_link(client, app, username, user_email, teacher_email, 
                                                  password, teacher_name, initial_role):
    """
    Feature: teacher-role, Property 2: 教师角色自动设置
    
    For any user account with any initial role (student or admin), when linked to a teacher profile,
    the user's role should automatically be set to 'teacher'.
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
        teacher_id = teacher.id
        
        # Create a user with initial role (not teacher)
        user = User(
            username=username,
            email=user_email,
            role=initial_role
        )
        user.set_password(password)
        db.session.add(user)
        db.session.commit()
        user_id = user.id
        
        # Verify initial role is not teacher
        assert user.role == initial_role
        assert user.role != 'teacher'
        
        # Get admin token for linking
        admin = User.query.filter_by(role='admin').first()
        if not admin:
            admin = User(
                username='admin_for_test',
                email='admin@test.com',
                role='admin'
            )
            admin.set_password('admin123')
            db.session.add(admin)
            db.session.commit()
        
        from flask_jwt_extended import create_access_token
        admin_token = create_access_token(identity=str(admin.id))
    
    # Link user to teacher via API
    response = client.post(
        f'/api/teachers/{teacher_id}/link-user',
        json={'user_id': user_id},
        headers={'Authorization': f'Bearer {admin_token}'}
    )
    
    assert response.status_code == 200, \
        f"Link user to teacher failed: {response.get_json()}"
    
    # Property: User role should automatically be set to 'teacher'
    with app.app_context():
        user = User.query.get(user_id)
        assert user.role == 'teacher', \
            f"Expected role 'teacher' after linking, but got '{user.role}' (initial role was '{initial_role}')"
        
        # Verify the link was established
        assert user.teacher_profile is not None, \
            "User should have a teacher profile after linking"
        assert user.teacher_profile.id == teacher_id, \
            f"User should be linked to teacher {teacher_id}, but got {user.teacher_profile.id}"


@settings(max_examples=100, deadline=None, suppress_health_check=[HealthCheck.function_scoped_fixture, HealthCheck.filter_too_much])
@given(
    username=valid_username(),
    user_email=valid_email(),
    teacher_email=valid_email(),
    password=valid_password(),
    teacher_name=valid_teacher_name()
)
def test_property_teacher_role_persists_after_link(client, app, username, user_email, teacher_email, 
                                                    password, teacher_name):
    """
    Feature: teacher-role, Property 2: 教师角色自动设置
    
    For any user account linked to a teacher profile, the teacher role should persist
    across database sessions and queries.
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
        
        # Create teacher and user
        teacher = Teacher(
            name=teacher_name,
            email=teacher_email,
            department="Test Department"
        )
        db.session.add(teacher)
        db.session.commit()
        teacher_id = teacher.id
        
        user = User(
            username=username,
            email=user_email,
            role='student'
        )
        user.set_password(password)
        db.session.add(user)
        db.session.commit()
        user_id = user.id
        
        # Get admin token
        admin = User.query.filter_by(role='admin').first()
        if not admin:
            admin = User(
                username='admin_for_test',
                email='admin@test.com',
                role='admin'
            )
            admin.set_password('admin123')
            db.session.add(admin)
            db.session.commit()
        
        from flask_jwt_extended import create_access_token
        admin_token = create_access_token(identity=str(admin.id))
    
    # Link user to teacher
    response = client.post(
        f'/api/teachers/{teacher_id}/link-user',
        json={'user_id': user_id},
        headers={'Authorization': f'Bearer {admin_token}'}
    )
    
    assert response.status_code == 200
    
    # Property: Role should persist across multiple queries
    with app.app_context():
        # Query 1: Direct query
        user1 = User.query.get(user_id)
        assert user1.role == 'teacher', "Role should be 'teacher' in first query"
        
        # Query 2: Query by username
        user2 = User.query.filter_by(username=username).first()
        assert user2.role == 'teacher', "Role should be 'teacher' in second query"
        
        # Query 3: Query by email
        user3 = User.query.filter_by(email=user_email).first()
        assert user3.role == 'teacher', "Role should be 'teacher' in third query"
        
        # All queries should return the same user with teacher role
        assert user1.id == user2.id == user3.id
        assert user1.role == user2.role == user3.role == 'teacher'


@settings(max_examples=100, deadline=None, suppress_health_check=[HealthCheck.function_scoped_fixture, HealthCheck.filter_too_much])
@given(
    username=valid_username(),
    user_email=valid_email(),
    teacher_email=valid_email(),
    password=valid_password(),
    teacher_name=valid_teacher_name()
)
def test_property_direct_link_sets_teacher_role(app, username, user_email, teacher_email, 
                                                 password, teacher_name):
    """
    Feature: teacher-role, Property 2: 教师角色自动设置
    
    For any user account, when directly linked to a teacher profile via the relationship
    (not through API), the role should still be set to 'teacher' when explicitly set.
    This tests the model-level behavior.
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
        
        # Create user with student role
        user = User(
            username=username,
            email=user_email,
            role='student'
        )
        user.set_password(password)
        db.session.add(user)
        db.session.commit()
        
        # Verify initial state
        assert user.role == 'student'
        assert user.teacher_profile is None
        
        # Link user to teacher and set role (simulating what the API does)
        user.teacher_profile = teacher
        user.role = 'teacher'
        db.session.commit()
        
        user_id = user.id
        teacher_id = teacher.id
    
    # Property: After linking and setting role, user should have teacher role
    with app.app_context():
        user = User.query.get(user_id)
        assert user.role == 'teacher', \
            f"Expected role 'teacher' after direct link, but got '{user.role}'"
        assert user.teacher_profile is not None
        assert user.teacher_profile.id == teacher_id


@settings(max_examples=100, deadline=None, suppress_health_check=[HealthCheck.function_scoped_fixture, HealthCheck.filter_too_much])
@given(
    username1=valid_username(),
    username2=valid_username(),
    user_email1=valid_email(),
    user_email2=valid_email(),
    teacher_email1=valid_email(),
    teacher_email2=valid_email(),
    password1=valid_password(),
    password2=valid_password(),
    teacher_name1=valid_teacher_name(),
    teacher_name2=valid_teacher_name()
)
def test_property_multiple_users_automatic_role_setting(client, app, username1, username2, 
                                                        user_email1, user_email2, teacher_email1, 
                                                        teacher_email2, password1, password2, 
                                                        teacher_name1, teacher_name2):
    """
    Feature: teacher-role, Property 2: 教师角色自动设置
    
    For any set of multiple users, when each is linked to their respective teacher profiles,
    all users should have their roles automatically set to 'teacher'.
    """
    # Ensure inputs are valid
    assume(User.validate_username(username1))
    assume(User.validate_username(username2))
    assume(User.validate_email(user_email1))
    assume(User.validate_email(user_email2))
    assume(Teacher.validate_email(teacher_email1))
    assume(Teacher.validate_email(teacher_email2))
    assume(len(password1) >= 6)
    assume(len(password2) >= 6)
    assume(Teacher.validate_name(teacher_name1))
    assume(Teacher.validate_name(teacher_name2))
    
    # Ensure all usernames and emails are unique
    assume(username1 != username2)
    assume(user_email1 != user_email2)
    assume(teacher_email1 != teacher_email2)
    assume(user_email1 != teacher_email1)
    assume(user_email1 != teacher_email2)
    assume(user_email2 != teacher_email1)
    assume(user_email2 != teacher_email2)
    
    with app.app_context():
        # Clean up any existing data
        User.query.filter(
            (User.username.in_([username1, username2])) |
            (User.email.in_([user_email1, user_email2]))
        ).delete()
        Teacher.query.filter(
            Teacher.email.in_([teacher_email1, teacher_email2])
        ).delete()
        db.session.commit()
        
        # Create two teachers
        teacher1 = Teacher(
            name=teacher_name1,
            email=teacher_email1,
            department="Department 1"
        )
        teacher2 = Teacher(
            name=teacher_name2,
            email=teacher_email2,
            department="Department 2"
        )
        db.session.add(teacher1)
        db.session.add(teacher2)
        db.session.commit()
        teacher1_id = teacher1.id
        teacher2_id = teacher2.id
        
        # Create two users with different initial roles
        user1 = User(
            username=username1,
            email=user_email1,
            role='student'
        )
        user1.set_password(password1)
        
        user2 = User(
            username=username2,
            email=user_email2,
            role='admin'
        )
        user2.set_password(password2)
        
        db.session.add(user1)
        db.session.add(user2)
        db.session.commit()
        user1_id = user1.id
        user2_id = user2.id
        
        # Get admin token
        admin = User.query.filter_by(role='admin').first()
        if not admin or admin.id == user2_id:
            admin = User(
                username='admin_for_test',
                email='admin@test.com',
                role='admin'
            )
            admin.set_password('admin123')
            db.session.add(admin)
            db.session.commit()
        
        from flask_jwt_extended import create_access_token
        admin_token = create_access_token(identity=str(admin.id))
    
    # Link first user to first teacher
    response1 = client.post(
        f'/api/teachers/{teacher1_id}/link-user',
        json={'user_id': user1_id},
        headers={'Authorization': f'Bearer {admin_token}'}
    )
    assert response1.status_code == 200
    
    # Link second user to second teacher
    response2 = client.post(
        f'/api/teachers/{teacher2_id}/link-user',
        json={'user_id': user2_id},
        headers={'Authorization': f'Bearer {admin_token}'}
    )
    assert response2.status_code == 200
    
    # Property: Both users should have teacher role
    with app.app_context():
        user1 = User.query.get(user1_id)
        user2 = User.query.get(user2_id)
        
        assert user1.role == 'teacher', \
            f"User 1 should have role 'teacher', but got '{user1.role}'"
        assert user2.role == 'teacher', \
            f"User 2 should have role 'teacher', but got '{user2.role}'"
        
        # Verify links are correct
        assert user1.teacher_profile.id == teacher1_id
        assert user2.teacher_profile.id == teacher2_id


@settings(max_examples=100, deadline=None, suppress_health_check=[HealthCheck.function_scoped_fixture, HealthCheck.filter_too_much])
@given(
    username=valid_username(),
    user_email=valid_email(),
    teacher_email=valid_email(),
    password=valid_password(),
    teacher_name=valid_teacher_name()
)
def test_property_role_change_reflected_in_api_response(client, app, username, user_email, 
                                                        teacher_email, password, teacher_name):
    """
    Feature: teacher-role, Property 2: 教师角色自动设置
    
    For any user account linked to a teacher profile, the API response should reflect
    the automatic role change to 'teacher'.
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
        
        # Create teacher and user
        teacher = Teacher(
            name=teacher_name,
            email=teacher_email,
            department="Test Department"
        )
        db.session.add(teacher)
        db.session.commit()
        teacher_id = teacher.id
        
        user = User(
            username=username,
            email=user_email,
            role='student'
        )
        user.set_password(password)
        db.session.add(user)
        db.session.commit()
        user_id = user.id
        
        # Get admin token
        admin = User.query.filter_by(role='admin').first()
        if not admin:
            admin = User(
                username='admin_for_test',
                email='admin@test.com',
                role='admin'
            )
            admin.set_password('admin123')
            db.session.add(admin)
            db.session.commit()
        
        from flask_jwt_extended import create_access_token
        admin_token = create_access_token(identity=str(admin.id))
    
    # Link user to teacher
    link_response = client.post(
        f'/api/teachers/{teacher_id}/link-user',
        json={'user_id': user_id},
        headers={'Authorization': f'Bearer {admin_token}'}
    )
    
    assert link_response.status_code == 200
    link_data = link_response.get_json()
    
    # Property: API response should include user with teacher role
    assert 'teacher' in link_data
    assert 'user' in link_data['teacher']
    assert link_data['teacher']['user']['role'] == 'teacher', \
        f"API response should show role 'teacher', but got '{link_data['teacher']['user']['role']}'"
    
    # Verify by querying the teacher endpoint
    teacher_response = client.get(f'/api/teachers/{teacher_id}')
    assert teacher_response.status_code == 200
    teacher_data = teacher_response.get_json()
    
    # The teacher should have a user_id set
    assert teacher_data['teacher']['user_id'] == user_id
