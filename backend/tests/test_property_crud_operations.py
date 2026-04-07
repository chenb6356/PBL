"""
Property-Based Tests for CRUD Operations

Feature: online-course-selection, Property 7: CRUD 操作完整性
Validates: Requirements 3.1, 3.2, 3.3, 3.4, 4.1, 4.2, 4.3, 4.4, 6.1, 6.2, 6.3, 6.4, 7.1, 7.2, 7.3, 7.4

对于任何实体（用户、课程、教师、类别、选课记录），创建操作应该增加记录数，
读取操作应该返回正确数据，更新操作应该修改指定字段，删除操作应该移除记录
"""

import pytest
from hypothesis import given, strategies as st, settings, assume
from app.models import User, Course, Teacher, CourseCategory, Enrollment
from app import db


# Custom strategies for generating valid model data
@st.composite
def user_data(draw):
    """Generate valid user data"""
    username = draw(st.text(
        alphabet=st.characters(whitelist_categories=('Lu', 'Ll', 'Nd'), whitelist_characters='_'),
        min_size=3,
        max_size=20
    ))
    email_local = draw(st.text(
        alphabet=st.characters(whitelist_categories=('Lu', 'Ll', 'Nd')),
        min_size=3,
        max_size=10
    ))
    email = f"{email_local}@example.com"
    password = draw(st.text(min_size=6, max_size=20))
    role = draw(st.sampled_from(['student', 'admin']))
    full_name = draw(st.text(min_size=1, max_size=50) | st.none())
    
    return {
        'username': username,
        'email': email,
        'password': password,
        'role': role,
        'full_name': full_name
    }


@st.composite
def category_data(draw):
    """Generate valid category data"""
    name = draw(st.text(min_size=1, max_size=50))
    description = draw(st.text(min_size=0, max_size=200) | st.none())
    
    return {
        'name': name,
        'description': description
    }


@st.composite
def teacher_data(draw):
    """Generate valid teacher data"""
    name = draw(st.text(min_size=1, max_size=50))
    email_local = draw(st.text(
        alphabet=st.characters(whitelist_categories=('Lu', 'Ll', 'Nd')),
        min_size=3,
        max_size=10
    ))
    email = f"{email_local}@example.com"
    phone = draw(st.text(min_size=0, max_size=20) | st.none())
    department = draw(st.text(min_size=0, max_size=50) | st.none())
    title = draw(st.text(min_size=0, max_size=30) | st.none())
    bio = draw(st.text(min_size=0, max_size=200) | st.none())
    
    return {
        'name': name,
        'email': email,
        'phone': phone,
        'department': department,
        'title': title,
        'bio': bio
    }


@st.composite
def course_data(draw):
    """Generate valid course data"""
    code = draw(st.text(
        alphabet=st.characters(whitelist_categories=('Lu', 'Nd')),
        min_size=3,
        max_size=10
    ))
    name = draw(st.text(min_size=1, max_size=100))
    description = draw(st.text(min_size=0, max_size=200) | st.none())
    credits = draw(st.integers(min_value=1, max_value=10))
    capacity = draw(st.integers(min_value=1, max_value=500))
    schedule = draw(st.text(min_size=0, max_size=50) | st.none())
    location = draw(st.text(min_size=0, max_size=50) | st.none())
    status = draw(st.sampled_from(['active', 'inactive']))
    
    return {
        'code': code,
        'name': name,
        'description': description,
        'credits': credits,
        'capacity': capacity,
        'schedule': schedule,
        'location': location,
        'status': status
    }


# ============================================================================
# User CRUD Tests
# ============================================================================

@given(data=user_data())
@settings(max_examples=100)
def test_property_user_create_increases_count(app, data):
    """
    Feature: online-course-selection, Property 7: CRUD 操作完整性
    
    Property: Creating a user should increase the user count by 1.
    
    Validates: Requirements 3.2
    """
    with app.app_context():
        # Get initial count
        initial_count = User.query.count()
        
        # Create user
        user = User()
        user.username = data['username']
        user.email = data['email']
        user.set_password(data['password'])
        user.role = data['role']
        user.full_name = data['full_name']
        
        db.session.add(user)
        db.session.commit()
        
        # Verify count increased
        final_count = User.query.count()
        assert final_count == initial_count + 1
        
        # Cleanup
        db.session.delete(user)
        db.session.commit()


@given(data=user_data())
@settings(max_examples=100)
def test_property_user_read_returns_correct_data(app, data):
    """
    Feature: online-course-selection, Property 7: CRUD 操作完整性
    
    Property: Reading a user should return the correct data that was stored.
    
    Validates: Requirements 3.1
    """
    with app.app_context():
        # Create user
        user = User()
        user.username = data['username']
        user.email = data['email']
        user.set_password(data['password'])
        user.role = data['role']
        user.full_name = data['full_name']
        
        db.session.add(user)
        db.session.commit()
        user_id = user.id
        
        # Clear session
        db.session.expunge_all()
        
        # Read user
        retrieved_user = User.query.get(user_id)
        
        # Verify data
        assert retrieved_user is not None
        assert retrieved_user.username == data['username']
        assert retrieved_user.email == data['email']
        assert retrieved_user.role == data['role']
        assert retrieved_user.full_name == data['full_name']
        assert retrieved_user.check_password(data['password'])
        
        # Cleanup
        db.session.delete(retrieved_user)
        db.session.commit()


@given(data=user_data(), new_name=st.text(min_size=1, max_size=50))
@settings(max_examples=100)
def test_property_user_update_modifies_field(app, data, new_name):
    """
    Feature: online-course-selection, Property 7: CRUD 操作完整性
    
    Property: Updating a user field should modify only that field.
    
    Validates: Requirements 3.3
    """
    with app.app_context():
        # Create user
        user = User()
        user.username = data['username']
        user.email = data['email']
        user.set_password(data['password'])
        user.role = data['role']
        user.full_name = data['full_name']
        
        db.session.add(user)
        db.session.commit()
        user_id = user.id
        original_username = user.username
        
        # Update full_name
        user.full_name = new_name
        db.session.commit()
        
        # Clear session
        db.session.expunge_all()
        
        # Verify update
        updated_user = User.query.get(user_id)
        assert updated_user.full_name == new_name
        assert updated_user.username == original_username  # Other fields unchanged
        
        # Cleanup
        db.session.delete(updated_user)
        db.session.commit()


@given(data=user_data())
@settings(max_examples=100)
def test_property_user_delete_removes_record(app, data):
    """
    Feature: online-course-selection, Property 7: CRUD 操作完整性
    
    Property: Deleting a user should remove the record from the database.
    
    Validates: Requirements 3.4
    """
    with app.app_context():
        # Create user
        user = User()
        user.username = data['username']
        user.email = data['email']
        user.set_password(data['password'])
        user.role = data['role']
        user.full_name = data['full_name']
        
        db.session.add(user)
        db.session.commit()
        user_id = user.id
        
        # Verify user exists
        assert User.query.get(user_id) is not None
        
        # Delete user
        db.session.delete(user)
        db.session.commit()
        
        # Verify user is deleted
        assert User.query.get(user_id) is None


# ============================================================================
# CourseCategory CRUD Tests
# ============================================================================

@given(data=category_data())
@settings(max_examples=100)
def test_property_category_create_increases_count(app, data):
    """
    Feature: online-course-selection, Property 7: CRUD 操作完整性
    
    Property: Creating a category should increase the category count by 1.
    
    Validates: Requirements 7.1
    """
    with app.app_context():
        initial_count = CourseCategory.query.count()
        
        category = CourseCategory()
        category.name = data['name']
        category.description = data['description']
        
        db.session.add(category)
        db.session.commit()
        
        final_count = CourseCategory.query.count()
        assert final_count == initial_count + 1
        
        # Cleanup
        db.session.delete(category)
        db.session.commit()


@given(data=category_data())
@settings(max_examples=100)
def test_property_category_read_returns_correct_data(app, data):
    """
    Feature: online-course-selection, Property 7: CRUD 操作完整性
    
    Property: Reading a category should return the correct data.
    
    Validates: Requirements 7.1
    """
    with app.app_context():
        category = CourseCategory()
        category.name = data['name']
        category.description = data['description']
        
        db.session.add(category)
        db.session.commit()
        category_id = category.id
        
        db.session.expunge_all()
        
        retrieved = CourseCategory.query.get(category_id)
        assert retrieved is not None
        assert retrieved.name == data['name']
        assert retrieved.description == data['description']
        
        # Cleanup
        db.session.delete(retrieved)
        db.session.commit()


@given(data=category_data(), new_desc=st.text(min_size=0, max_size=200))
@settings(max_examples=100)
def test_property_category_update_modifies_field(app, data, new_desc):
    """
    Feature: online-course-selection, Property 7: CRUD 操作完整性
    
    Property: Updating a category field should modify only that field.
    
    Validates: Requirements 7.2
    """
    with app.app_context():
        category = CourseCategory()
        category.name = data['name']
        category.description = data['description']
        
        db.session.add(category)
        db.session.commit()
        category_id = category.id
        original_name = category.name
        
        category.description = new_desc
        db.session.commit()
        
        db.session.expunge_all()
        
        updated = CourseCategory.query.get(category_id)
        assert updated.description == new_desc
        assert updated.name == original_name
        
        # Cleanup
        db.session.delete(updated)
        db.session.commit()


@given(data=category_data())
@settings(max_examples=100)
def test_property_category_delete_removes_record(app, data):
    """
    Feature: online-course-selection, Property 7: CRUD 操作完整性
    
    Property: Deleting a category should remove the record.
    
    Validates: Requirements 7.3
    """
    with app.app_context():
        category = CourseCategory()
        category.name = data['name']
        category.description = data['description']
        
        db.session.add(category)
        db.session.commit()
        category_id = category.id
        
        assert CourseCategory.query.get(category_id) is not None
        
        db.session.delete(category)
        db.session.commit()
        
        assert CourseCategory.query.get(category_id) is None


# ============================================================================
# Teacher CRUD Tests
# ============================================================================

@given(data=teacher_data())
@settings(max_examples=100)
def test_property_teacher_create_increases_count(app, data):
    """
    Feature: online-course-selection, Property 7: CRUD 操作完整性
    
    Property: Creating a teacher should increase the teacher count by 1.
    
    Validates: Requirements 6.1
    """
    with app.app_context():
        initial_count = Teacher.query.count()
        
        teacher = Teacher()
        teacher.name = data['name']
        teacher.email = data['email']
        teacher.phone = data['phone']
        teacher.department = data['department']
        teacher.title = data['title']
        teacher.bio = data['bio']
        
        db.session.add(teacher)
        db.session.commit()
        
        final_count = Teacher.query.count()
        assert final_count == initial_count + 1
        
        # Cleanup
        db.session.delete(teacher)
        db.session.commit()


@given(data=teacher_data())
@settings(max_examples=100)
def test_property_teacher_read_returns_correct_data(app, data):
    """
    Feature: online-course-selection, Property 7: CRUD 操作完整性
    
    Property: Reading a teacher should return the correct data.
    
    Validates: Requirements 6.1, 6.4
    """
    with app.app_context():
        teacher = Teacher()
        teacher.name = data['name']
        teacher.email = data['email']
        teacher.phone = data['phone']
        teacher.department = data['department']
        teacher.title = data['title']
        teacher.bio = data['bio']
        
        db.session.add(teacher)
        db.session.commit()
        teacher_id = teacher.id
        
        db.session.expunge_all()
        
        retrieved = Teacher.query.get(teacher_id)
        assert retrieved is not None
        assert retrieved.name == data['name']
        assert retrieved.email == data['email']
        assert retrieved.phone == data['phone']
        assert retrieved.department == data['department']
        assert retrieved.title == data['title']
        assert retrieved.bio == data['bio']
        
        # Cleanup
        db.session.delete(retrieved)
        db.session.commit()


@given(data=teacher_data(), new_title=st.text(min_size=0, max_size=30))
@settings(max_examples=100)
def test_property_teacher_update_modifies_field(app, data, new_title):
    """
    Feature: online-course-selection, Property 7: CRUD 操作完整性
    
    Property: Updating a teacher field should modify only that field.
    
    Validates: Requirements 6.2
    """
    with app.app_context():
        teacher = Teacher()
        teacher.name = data['name']
        teacher.email = data['email']
        teacher.phone = data['phone']
        teacher.department = data['department']
        teacher.title = data['title']
        teacher.bio = data['bio']
        
        db.session.add(teacher)
        db.session.commit()
        teacher_id = teacher.id
        original_name = teacher.name
        
        teacher.title = new_title
        db.session.commit()
        
        db.session.expunge_all()
        
        updated = Teacher.query.get(teacher_id)
        assert updated.title == new_title
        assert updated.name == original_name
        
        # Cleanup
        db.session.delete(updated)
        db.session.commit()


@given(data=teacher_data())
@settings(max_examples=100)
def test_property_teacher_delete_removes_record(app, data):
    """
    Feature: online-course-selection, Property 7: CRUD 操作完整性
    
    Property: Deleting a teacher should remove the record.
    
    Validates: Requirements 6.3
    """
    with app.app_context():
        teacher = Teacher()
        teacher.name = data['name']
        teacher.email = data['email']
        teacher.phone = data['phone']
        teacher.department = data['department']
        teacher.title = data['title']
        teacher.bio = data['bio']
        
        db.session.add(teacher)
        db.session.commit()
        teacher_id = teacher.id
        
        assert Teacher.query.get(teacher_id) is not None
        
        db.session.delete(teacher)
        db.session.commit()
        
        assert Teacher.query.get(teacher_id) is None


# ============================================================================
# Course CRUD Tests
# ============================================================================

@given(data=course_data())
@settings(max_examples=100)
def test_property_course_create_increases_count(app, data):
    """
    Feature: online-course-selection, Property 7: CRUD 操作完整性
    
    Property: Creating a course should increase the course count by 1.
    
    Validates: Requirements 4.1
    """
    with app.app_context():
        initial_count = Course.query.count()
        
        course = Course()
        course.code = data['code']
        course.name = data['name']
        course.description = data['description']
        course.credits = data['credits']
        course.capacity = data['capacity']
        course.schedule = data['schedule']
        course.location = data['location']
        course.status = data['status']
        
        db.session.add(course)
        db.session.commit()
        
        final_count = Course.query.count()
        assert final_count == initial_count + 1
        
        # Cleanup
        db.session.delete(course)
        db.session.commit()


@given(data=course_data())
@settings(max_examples=100)
def test_property_course_read_returns_correct_data(app, data):
    """
    Feature: online-course-selection, Property 7: CRUD 操作完整性
    
    Property: Reading a course should return the correct data.
    
    Validates: Requirements 4.4
    """
    with app.app_context():
        course = Course()
        course.code = data['code']
        course.name = data['name']
        course.description = data['description']
        course.credits = data['credits']
        course.capacity = data['capacity']
        course.schedule = data['schedule']
        course.location = data['location']
        course.status = data['status']
        
        db.session.add(course)
        db.session.commit()
        course_id = course.id
        
        db.session.expunge_all()
        
        retrieved = Course.query.get(course_id)
        assert retrieved is not None
        assert retrieved.code == data['code']
        assert retrieved.name == data['name']
        assert retrieved.description == data['description']
        assert retrieved.credits == data['credits']
        assert retrieved.capacity == data['capacity']
        assert retrieved.schedule == data['schedule']
        assert retrieved.location == data['location']
        assert retrieved.status == data['status']
        
        # Cleanup
        db.session.delete(retrieved)
        db.session.commit()


@given(data=course_data(), new_capacity=st.integers(min_value=1, max_value=500))
@settings(max_examples=100)
def test_property_course_update_modifies_field(app, data, new_capacity):
    """
    Feature: online-course-selection, Property 7: CRUD 操作完整性
    
    Property: Updating a course field should modify only that field.
    
    Validates: Requirements 4.2
    """
    with app.app_context():
        course = Course()
        course.code = data['code']
        course.name = data['name']
        course.description = data['description']
        course.credits = data['credits']
        course.capacity = data['capacity']
        course.schedule = data['schedule']
        course.location = data['location']
        course.status = data['status']
        
        db.session.add(course)
        db.session.commit()
        course_id = course.id
        original_code = course.code
        
        course.capacity = new_capacity
        db.session.commit()
        
        db.session.expunge_all()
        
        updated = Course.query.get(course_id)
        assert updated.capacity == new_capacity
        assert updated.code == original_code
        
        # Cleanup
        db.session.delete(updated)
        db.session.commit()


@given(data=course_data())
@settings(max_examples=100)
def test_property_course_delete_removes_record(app, data):
    """
    Feature: online-course-selection, Property 7: CRUD 操作完整性
    
    Property: Deleting a course should remove the record.
    
    Validates: Requirements 4.3
    """
    with app.app_context():
        course = Course()
        course.code = data['code']
        course.name = data['name']
        course.description = data['description']
        course.credits = data['credits']
        course.capacity = data['capacity']
        course.schedule = data['schedule']
        course.location = data['location']
        course.status = data['status']
        
        db.session.add(course)
        db.session.commit()
        course_id = course.id
        
        assert Course.query.get(course_id) is not None
        
        db.session.delete(course)
        db.session.commit()
        
        assert Course.query.get(course_id) is None
