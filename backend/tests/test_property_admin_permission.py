"""
Property-based tests for admin permission verification.

Feature: online-course-selection, Property 6: 管理员权限验证
对于任何需要管理员权限的操作（创建/更新/删除用户、课程、教师、类别），
只有角色为 admin 的用户应该能够执行，普通用户应该被拒绝
Validates: Requirements 3.2, 3.3, 3.4, 3.5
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
    admin_username=valid_username(),
    admin_email=valid_email(),
    admin_password=valid_password(),
    target_username=valid_username(),
    target_email=valid_email(),
    target_password=valid_password()
)
def test_property_admin_can_create_user(client, app, admin_username, admin_email, admin_password, 
                                        target_username, target_email, target_password):
    """
    Feature: online-course-selection, Property 6: 管理员权限验证
    
    For any admin user, they should be able to create new users.
    """
    # Ensure inputs are valid
    assume(User.validate_username(admin_username))
    assume(User.validate_email(admin_email))
    assume(len(admin_password) >= 6)
    assume(User.validate_username(target_username))
    assume(User.validate_email(target_email))
    assume(len(target_password) >= 6)
    
    # Ensure usernames and emails are different
    assume(admin_username != target_username)
    assume(admin_email != target_email)
    
    with app.app_context():
        # Clean up any existing users
        User.query.filter(
            (User.username.in_([admin_username, target_username])) |
            (User.email.in_([admin_email, target_email]))
        ).delete()
        db.session.commit()
        
        # Register admin user
        register_response = client.post('/api/auth/register', json={
            'username': admin_username,
            'email': admin_email,
            'password': admin_password,
            'role': 'admin'
        })
        
        assert register_response.status_code == 201, f"Admin registration failed: {register_response.get_json()}"
        
        # Login as admin
        login_response = client.post('/api/auth/login', json={
            'username': admin_username,
            'password': admin_password
        })
        
        assert login_response.status_code == 200, f"Admin login failed: {login_response.get_json()}"
        
        admin_token = login_response.get_json()['access_token']
        
        # Property: Admin should be able to create a new user
        create_response = client.post('/api/users', 
            headers={'Authorization': f'Bearer {admin_token}'},
            json={
                'username': target_username,
                'email': target_email,
                'password': target_password,
                'role': 'student'
            }
        )
        
        assert create_response.status_code == 201, \
            f"Expected 201 for admin creating user, got {create_response.status_code}: {create_response.get_json()}"
        
        data = create_response.get_json()
        assert 'user' in data
        assert data['user']['username'] == target_username
        assert data['user']['email'] == target_email


@settings(max_examples=100, deadline=None, suppress_health_check=[HealthCheck.function_scoped_fixture, HealthCheck.filter_too_much])
@given(
    student_username=valid_username(),
    student_email=valid_email(),
    student_password=valid_password(),
    target_username=valid_username(),
    target_email=valid_email(),
    target_password=valid_password()
)
def test_property_student_cannot_create_user(client, app, student_username, student_email, student_password,
                                             target_username, target_email, target_password):
    """
    Feature: online-course-selection, Property 6: 管理员权限验证
    
    For any student (non-admin) user, they should NOT be able to create new users.
    """
    # Ensure inputs are valid
    assume(User.validate_username(student_username))
    assume(User.validate_email(student_email))
    assume(len(student_password) >= 6)
    assume(User.validate_username(target_username))
    assume(User.validate_email(target_email))
    assume(len(target_password) >= 6)
    
    # Ensure usernames and emails are different
    assume(student_username != target_username)
    assume(student_email != target_email)
    
    with app.app_context():
        # Clean up any existing users
        User.query.filter(
            (User.username.in_([student_username, target_username])) |
            (User.email.in_([student_email, target_email]))
        ).delete()
        db.session.commit()
        
        # Register student user
        register_response = client.post('/api/auth/register', json={
            'username': student_username,
            'email': student_email,
            'password': student_password,
            'role': 'student'
        })
        
        assert register_response.status_code == 201, f"Student registration failed: {register_response.get_json()}"
        
        # Login as student
        login_response = client.post('/api/auth/login', json={
            'username': student_username,
            'password': student_password
        })
        
        assert login_response.status_code == 200, f"Student login failed: {login_response.get_json()}"
        
        student_token = login_response.get_json()['access_token']
        
        # Property: Student should NOT be able to create a new user
        create_response = client.post('/api/users',
            headers={'Authorization': f'Bearer {student_token}'},
            json={
                'username': target_username,
                'email': target_email,
                'password': target_password,
                'role': 'student'
            }
        )
        
        # Should be rejected with 403 Forbidden
        assert create_response.status_code == 403, \
            f"Expected 403 for student creating user, got {create_response.status_code}: {create_response.get_json()}"
        
        data = create_response.get_json()
        assert 'error' in data


@settings(max_examples=100, deadline=None, suppress_health_check=[HealthCheck.function_scoped_fixture, HealthCheck.filter_too_much])
@given(
    admin_username=valid_username(),
    admin_email=valid_email(),
    admin_password=valid_password(),
    target_username=valid_username(),
    target_email=valid_email(),
    target_password=valid_password(),
    new_full_name=st.text(min_size=1, max_size=100, alphabet=st.characters(blacklist_categories=('Cs',)))
)
def test_property_admin_can_update_user(client, app, admin_username, admin_email, admin_password,
                                        target_username, target_email, target_password, new_full_name):
    """
    Feature: online-course-selection, Property 6: 管理员权限验证
    
    For any admin user, they should be able to update existing users.
    """
    # Ensure inputs are valid
    assume(User.validate_username(admin_username))
    assume(User.validate_email(admin_email))
    assume(len(admin_password) >= 6)
    assume(User.validate_username(target_username))
    assume(User.validate_email(target_email))
    assume(len(target_password) >= 6)
    
    # Ensure usernames and emails are different
    assume(admin_username != target_username)
    assume(admin_email != target_email)
    
    with app.app_context():
        # Clean up any existing users
        User.query.filter(
            (User.username.in_([admin_username, target_username])) |
            (User.email.in_([admin_email, target_email]))
        ).delete()
        db.session.commit()
        
        # Register admin user
        client.post('/api/auth/register', json={
            'username': admin_username,
            'email': admin_email,
            'password': admin_password,
            'role': 'admin'
        })
        
        # Register target user
        client.post('/api/auth/register', json={
            'username': target_username,
            'email': target_email,
            'password': target_password,
            'role': 'student'
        })
        
        # Login as admin
        login_response = client.post('/api/auth/login', json={
            'username': admin_username,
            'password': admin_password
        })
        
        admin_token = login_response.get_json()['access_token']
        
        # Get target user ID
        target_user = User.query.filter_by(username=target_username).first()
        target_user_id = target_user.id
        
        # Property: Admin should be able to update the user
        update_response = client.put(f'/api/users/{target_user_id}',
            headers={'Authorization': f'Bearer {admin_token}'},
            json={
                'full_name': new_full_name
            }
        )
        
        assert update_response.status_code == 200, \
            f"Expected 200 for admin updating user, got {update_response.status_code}: {update_response.get_json()}"
        
        data = update_response.get_json()
        assert 'user' in data
        assert data['user']['full_name'] == new_full_name


@settings(max_examples=100, deadline=None, suppress_health_check=[HealthCheck.function_scoped_fixture, HealthCheck.filter_too_much])
@given(
    student_username=valid_username(),
    student_email=valid_email(),
    student_password=valid_password(),
    target_username=valid_username(),
    target_email=valid_email(),
    target_password=valid_password(),
    new_full_name=st.text(min_size=1, max_size=100, alphabet=st.characters(blacklist_categories=('Cs',)))
)
def test_property_student_cannot_update_other_user(client, app, student_username, student_email, student_password,
                                                   target_username, target_email, target_password, new_full_name):
    """
    Feature: online-course-selection, Property 6: 管理员权限验证
    
    For any student (non-admin) user, they should NOT be able to update other users.
    """
    # Ensure inputs are valid
    assume(User.validate_username(student_username))
    assume(User.validate_email(student_email))
    assume(len(student_password) >= 6)
    assume(User.validate_username(target_username))
    assume(User.validate_email(target_email))
    assume(len(target_password) >= 6)
    
    # Ensure usernames and emails are different
    assume(student_username != target_username)
    assume(student_email != target_email)
    
    with app.app_context():
        # Clean up any existing users
        User.query.filter(
            (User.username.in_([student_username, target_username])) |
            (User.email.in_([student_email, target_email]))
        ).delete()
        db.session.commit()
        
        # Register student user
        client.post('/api/auth/register', json={
            'username': student_username,
            'email': student_email,
            'password': student_password,
            'role': 'student'
        })
        
        # Register target user
        client.post('/api/auth/register', json={
            'username': target_username,
            'email': target_email,
            'password': target_password,
            'role': 'student'
        })
        
        # Login as student
        login_response = client.post('/api/auth/login', json={
            'username': student_username,
            'password': student_password
        })
        
        student_token = login_response.get_json()['access_token']
        
        # Get target user ID
        target_user = User.query.filter_by(username=target_username).first()
        target_user_id = target_user.id
        
        # Property: Student should NOT be able to update another user
        update_response = client.put(f'/api/users/{target_user_id}',
            headers={'Authorization': f'Bearer {student_token}'},
            json={
                'full_name': new_full_name
            }
        )
        
        # Should be rejected with 403 Forbidden
        assert update_response.status_code == 403, \
            f"Expected 403 for student updating other user, got {update_response.status_code}: {update_response.get_json()}"
        
        data = update_response.get_json()
        assert 'error' in data


@settings(max_examples=100, deadline=None, suppress_health_check=[HealthCheck.function_scoped_fixture, HealthCheck.filter_too_much])
@given(
    admin_username=valid_username(),
    admin_email=valid_email(),
    admin_password=valid_password(),
    target_username=valid_username(),
    target_email=valid_email(),
    target_password=valid_password()
)
def test_property_admin_can_delete_user(client, app, admin_username, admin_email, admin_password,
                                        target_username, target_email, target_password):
    """
    Feature: online-course-selection, Property 6: 管理员权限验证
    
    For any admin user, they should be able to delete existing users.
    """
    # Ensure inputs are valid
    assume(User.validate_username(admin_username))
    assume(User.validate_email(admin_email))
    assume(len(admin_password) >= 6)
    assume(User.validate_username(target_username))
    assume(User.validate_email(target_email))
    assume(len(target_password) >= 6)
    
    # Ensure usernames and emails are different
    assume(admin_username != target_username)
    assume(admin_email != target_email)
    
    with app.app_context():
        # Clean up any existing users
        User.query.filter(
            (User.username.in_([admin_username, target_username])) |
            (User.email.in_([admin_email, target_email]))
        ).delete()
        db.session.commit()
        
        # Register admin user
        client.post('/api/auth/register', json={
            'username': admin_username,
            'email': admin_email,
            'password': admin_password,
            'role': 'admin'
        })
        
        # Register target user
        client.post('/api/auth/register', json={
            'username': target_username,
            'email': target_email,
            'password': target_password,
            'role': 'student'
        })
        
        # Login as admin
        login_response = client.post('/api/auth/login', json={
            'username': admin_username,
            'password': admin_password
        })
        
        admin_token = login_response.get_json()['access_token']
        
        # Get target user ID
        target_user = User.query.filter_by(username=target_username).first()
        target_user_id = target_user.id
        
        # Property: Admin should be able to delete the user
        delete_response = client.delete(f'/api/users/{target_user_id}',
            headers={'Authorization': f'Bearer {admin_token}'}
        )
        
        assert delete_response.status_code == 200, \
            f"Expected 200 for admin deleting user, got {delete_response.status_code}: {delete_response.get_json()}"
        
        # Verify user is actually deleted
        deleted_user = User.query.get(target_user_id)
        assert deleted_user is None, "User should be deleted from database"


@settings(max_examples=100, deadline=None, suppress_health_check=[HealthCheck.function_scoped_fixture, HealthCheck.filter_too_much])
@given(
    student_username=valid_username(),
    student_email=valid_email(),
    student_password=valid_password(),
    target_username=valid_username(),
    target_email=valid_email(),
    target_password=valid_password()
)
def test_property_student_cannot_delete_user(client, app, student_username, student_email, student_password,
                                             target_username, target_email, target_password):
    """
    Feature: online-course-selection, Property 6: 管理员权限验证
    
    For any student (non-admin) user, they should NOT be able to delete users.
    """
    # Ensure inputs are valid
    assume(User.validate_username(student_username))
    assume(User.validate_email(student_email))
    assume(len(student_password) >= 6)
    assume(User.validate_username(target_username))
    assume(User.validate_email(target_email))
    assume(len(target_password) >= 6)
    
    # Ensure usernames and emails are different
    assume(student_username != target_username)
    assume(student_email != target_email)
    
    with app.app_context():
        # Clean up any existing users
        User.query.filter(
            (User.username.in_([student_username, target_username])) |
            (User.email.in_([student_email, target_email]))
        ).delete()
        db.session.commit()
        
        # Register student user
        client.post('/api/auth/register', json={
            'username': student_username,
            'email': student_email,
            'password': student_password,
            'role': 'student'
        })
        
        # Register target user
        client.post('/api/auth/register', json={
            'username': target_username,
            'email': target_email,
            'password': target_password,
            'role': 'student'
        })
        
        # Login as student
        login_response = client.post('/api/auth/login', json={
            'username': student_username,
            'password': student_password
        })
        
        student_token = login_response.get_json()['access_token']
        
        # Get target user ID
        target_user = User.query.filter_by(username=target_username).first()
        target_user_id = target_user.id
        
        # Property: Student should NOT be able to delete a user
        delete_response = client.delete(f'/api/users/{target_user_id}',
            headers={'Authorization': f'Bearer {student_token}'}
        )
        
        # Should be rejected with 403 Forbidden
        assert delete_response.status_code == 403, \
            f"Expected 403 for student deleting user, got {delete_response.status_code}: {delete_response.get_json()}"
        
        data = delete_response.get_json()
        assert 'error' in data
        
        # Verify user is NOT deleted
        still_exists = User.query.get(target_user_id)
        assert still_exists is not None, "User should still exist in database"


@settings(max_examples=100, deadline=None, suppress_health_check=[HealthCheck.function_scoped_fixture, HealthCheck.filter_too_much])
@given(
    admin_username=valid_username(),
    admin_email=valid_email(),
    admin_password=valid_password()
)
def test_property_admin_can_list_users(client, app, admin_username, admin_email, admin_password):
    """
    Feature: online-course-selection, Property 6: 管理员权限验证
    
    For any admin user, they should be able to list all users.
    """
    # Ensure inputs are valid
    assume(User.validate_username(admin_username))
    assume(User.validate_email(admin_email))
    assume(len(admin_password) >= 6)
    
    with app.app_context():
        # Clean up any existing users
        User.query.filter(
            (User.username == admin_username) | (User.email == admin_email)
        ).delete()
        db.session.commit()
        
        # Register admin user
        client.post('/api/auth/register', json={
            'username': admin_username,
            'email': admin_email,
            'password': admin_password,
            'role': 'admin'
        })
        
        # Login as admin
        login_response = client.post('/api/auth/login', json={
            'username': admin_username,
            'password': admin_password
        })
        
        admin_token = login_response.get_json()['access_token']
        
        # Property: Admin should be able to list all users
        list_response = client.get('/api/users',
            headers={'Authorization': f'Bearer {admin_token}'}
        )
        
        assert list_response.status_code == 200, \
            f"Expected 200 for admin listing users, got {list_response.status_code}: {list_response.get_json()}"
        
        data = list_response.get_json()
        assert 'users' in data
        assert 'count' in data
        assert isinstance(data['users'], list)


@settings(max_examples=100, deadline=None, suppress_health_check=[HealthCheck.function_scoped_fixture, HealthCheck.filter_too_much])
@given(
    student_username=valid_username(),
    student_email=valid_email(),
    student_password=valid_password()
)
def test_property_student_cannot_list_users(client, app, student_username, student_email, student_password):
    """
    Feature: online-course-selection, Property 6: 管理员权限验证
    
    For any student (non-admin) user, they should NOT be able to list all users.
    """
    # Ensure inputs are valid
    assume(User.validate_username(student_username))
    assume(User.validate_email(student_email))
    assume(len(student_password) >= 6)
    
    with app.app_context():
        # Clean up any existing users
        User.query.filter(
            (User.username == student_username) | (User.email == student_email)
        ).delete()
        db.session.commit()
        
        # Register student user
        client.post('/api/auth/register', json={
            'username': student_username,
            'email': student_email,
            'password': student_password,
            'role': 'student'
        })
        
        # Login as student
        login_response = client.post('/api/auth/login', json={
            'username': student_username,
            'password': student_password
        })
        
        student_token = login_response.get_json()['access_token']
        
        # Property: Student should NOT be able to list all users
        list_response = client.get('/api/users',
            headers={'Authorization': f'Bearer {student_token}'}
        )
        
        # Should be rejected with 403 Forbidden
        assert list_response.status_code == 403, \
            f"Expected 403 for student listing users, got {list_response.status_code}: {list_response.get_json()}"
        
        data = list_response.get_json()
        assert 'error' in data
