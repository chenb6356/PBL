"""
Property-based tests for student list data isolation in teacher course management.

Feature: teacher-role, Property 5: 学生列表数据隔离
对于任何教师，查询课程学生列表时，只能获取选修该教师课程的学生信息
Validates: Requirements 4.2, 8.4
"""
import pytest
from hypothesis import given, strategies as st, settings, assume, HealthCheck
from app.models.user import User
from app.models.teacher import Teacher
from app.models.course import Course
from app.models.category import CourseCategory
from app.models.enrollment import Enrollment
from app import db
from flask_jwt_extended import create_access_token


@settings(max_examples=100, deadline=None, suppress_health_check=[HealthCheck.function_scoped_fixture])
@given(
    num_teacher1_students=st.integers(min_value=1, max_value=5),
    num_teacher2_students=st.integers(min_value=1, max_value=5),
    num_shared_students=st.integers(min_value=0, max_value=3)
)
def test_property_student_list_isolation(app, client, num_teacher1_students, 
                                         num_teacher2_students, num_shared_students):
    """
    Feature: teacher-role, Property 5: 学生列表数据隔离
    
    For any teacher, querying course student lists should only return students 
    enrolled in that teacher's courses, not students from other teachers' courses.
    
    This property tests that:
    1. Teacher A can only see students enrolled in Teacher A's courses
    2. Teacher B can only see students enrolled in Teacher B's courses
    3. Students enrolled in both teachers' courses appear in both lists
    4. No cross-contamination of student data between teachers
    """
    # Create category
    category = CourseCategory(
        name='Computer Science',
        description='CS courses'
    )
    db.session.add(category)
    db.session.flush()
    
    # Create teacher 1 with user account
    teacher1 = Teacher(
        name='Dr. Teacher 1',
        email='teacher1@university.edu',
        phone='555-1',
        department='Computer Science',
        title='Professor'
    )
    db.session.add(teacher1)
    db.session.flush()
    
    user1 = User(
        username='teacher_1',
        email='teacher1@university.edu',
        role='teacher'
    )
    user1.set_password('password123')
    user1.teacher_profile = teacher1
    db.session.add(user1)
    db.session.flush()
    
    # Create teacher 2 with user account
    teacher2 = Teacher(
        name='Dr. Teacher 2',
        email='teacher2@university.edu',
        phone='555-2',
        department='Mathematics',
        title='Professor'
    )
    db.session.add(teacher2)
    db.session.flush()
    
    user2 = User(
        username='teacher_2',
        email='teacher2@university.edu',
        role='teacher'
    )
    user2.set_password('password123')
    user2.teacher_profile = teacher2
    db.session.add(user2)
    db.session.flush()
    
    # Create courses for each teacher
    course1 = Course(
        code='CS101',
        name='Programming',
        description='Course CS101',
        credits=3,
        capacity=30,
        teacher_id=teacher1.id,
        category_id=category.id,
        status='active'
    )
    db.session.add(course1)
    db.session.flush()
    
    course2 = Course(
        code='MATH101',
        name='Calculus',
        description='Course MATH101',
        credits=3,
        capacity=30,
        teacher_id=teacher2.id,
        category_id=category.id,
        status='active'
    )
    db.session.add(course2)
    db.session.flush()
    
    # Create students for teacher 1 only
    teacher1_only_students = []
    for i in range(num_teacher1_students):
        student = User(
            username=f'student_t1_{i}',
            email=f'student_t1_{i}@test.com',
            full_name=f'Student T1 {i}',
            role='student'
        )
        student.set_password('password123')
        db.session.add(student)
        db.session.flush()
        teacher1_only_students.append(student.id)
        
        enrollment = Enrollment(
            user_id=student.id,
            course_id=course1.id,
            status='enrolled'
        )
        db.session.add(enrollment)
    
    # Create students for teacher 2 only
    teacher2_only_students = []
    for i in range(num_teacher2_students):
        student = User(
            username=f'student_t2_{i}',
            email=f'student_t2_{i}@test.com',
            full_name=f'Student T2 {i}',
            role='student'
        )
        student.set_password('password123')
        db.session.add(student)
        db.session.flush()
        teacher2_only_students.append(student.id)
        
        enrollment = Enrollment(
            user_id=student.id,
            course_id=course2.id,
            status='enrolled'
        )
        db.session.add(enrollment)
    
    # Create students enrolled in both teachers' courses
    shared_students = []
    for i in range(num_shared_students):
        student = User(
            username=f'student_shared_{i}',
            email=f'student_shared_{i}@test.com',
            full_name=f'Student Shared {i}',
            role='student'
        )
        student.set_password('password123')
        db.session.add(student)
        db.session.flush()
        shared_students.append(student.id)
        
        enrollment1 = Enrollment(
            user_id=student.id,
            course_id=course1.id,
            status='enrolled'
        )
        db.session.add(enrollment1)
        
        enrollment2 = Enrollment(
            user_id=student.id,
            course_id=course2.id,
            status='enrolled'
        )
        db.session.add(enrollment2)
    
    db.session.commit()
    
    # Create JWT tokens for both teachers
    teacher1_token = create_access_token(
        identity=str(user1.id),
        additional_claims={'role': 'teacher'}
    )
    teacher2_token = create_access_token(
        identity=str(user2.id),
        additional_claims={'role': 'teacher'}
    )
    
    # Teacher 1 queries their course students
    response1 = client.get(
        f'/api/teacher/courses/{course1.id}/students',
        headers={'Authorization': f'Bearer {teacher1_token}'}
    )
    
    assert response1.status_code == 200, \
        f"Teacher 1 should be able to access their course students, got {response1.status_code}"
    
    data1 = response1.get_json()
    teacher1_student_ids = {s['id'] for s in data1['students']}
    
    # Teacher 2 queries their course students
    response2 = client.get(
        f'/api/teacher/courses/{course2.id}/students',
        headers={'Authorization': f'Bearer {teacher2_token}'}
    )
    
    assert response2.status_code == 200, \
        f"Teacher 2 should be able to access their course students, got {response2.status_code}"
    
    data2 = response2.get_json()
    teacher2_student_ids = {s['id'] for s in data2['students']}
    
    # Property 1: Teacher 1 should see exactly their students + shared students
    expected_teacher1_students = set(teacher1_only_students + shared_students)
    assert teacher1_student_ids == expected_teacher1_students, \
        f"Teacher 1 should see {len(expected_teacher1_students)} students, " \
        f"but saw {len(teacher1_student_ids)}"
    
    # Property 2: Teacher 2 should see exactly their students + shared students
    expected_teacher2_students = set(teacher2_only_students + shared_students)
    assert teacher2_student_ids == expected_teacher2_students, \
        f"Teacher 2 should see {len(expected_teacher2_students)} students, " \
        f"but saw {len(teacher2_student_ids)}"
    
    # Property 3: Teacher 1 should NOT see teacher 2's exclusive students
    teacher2_exclusive = set(teacher2_only_students)
    assert len(teacher1_student_ids & teacher2_exclusive) == 0, \
        "Teacher 1 should not see students enrolled only in Teacher 2's courses"
    
    # Property 4: Teacher 2 should NOT see teacher 1's exclusive students
    teacher1_exclusive = set(teacher1_only_students)
    assert len(teacher2_student_ids & teacher1_exclusive) == 0, \
        "Teacher 2 should not see students enrolled only in Teacher 1's courses"
    
    # Property 5: Shared students should appear in both lists
    shared_student_set = set(shared_students)
    assert shared_student_set.issubset(teacher1_student_ids), \
        "All shared students should appear in Teacher 1's list"
    assert shared_student_set.issubset(teacher2_student_ids), \
        "All shared students should appear in Teacher 2's list"
    
    # Property 6: Teacher 1 cannot access Teacher 2's course
    response_cross = client.get(
        f'/api/teacher/courses/{course2.id}/students',
        headers={'Authorization': f'Bearer {teacher1_token}'}
    )
    
    assert response_cross.status_code == 403, \
        f"Teacher 1 should not be able to access Teacher 2's course, " \
        f"got {response_cross.status_code}"
    
    if response_cross.status_code == 403:
        error_data = response_cross.get_json()
        assert error_data['error']['code'] == 'COURSE_OWNERSHIP_REQUIRED', \
            "Should return COURSE_OWNERSHIP_REQUIRED error"
    
    # Property 7: Verify count matches actual students
    assert data1['count'] == len(teacher1_student_ids), \
        "Teacher 1's count should match number of students returned"
    assert data2['count'] == len(teacher2_student_ids), \
        "Teacher 2's count should match number of students returned"


@settings(max_examples=100, deadline=None, suppress_health_check=[HealthCheck.function_scoped_fixture])
@given(
    num_courses=st.integers(min_value=2, max_value=4),
    num_students_per_course=st.integers(min_value=1, max_value=3)
)
def test_property_student_list_isolation_multiple_courses(app, client, num_courses, 
                                                          num_students_per_course):
    """
    Feature: teacher-role, Property 5: 学生列表数据隔离 (Multiple Courses)
    
    For any teacher with multiple courses, each course's student list should only 
    contain students enrolled in that specific course.
    
    This property tests that:
    1. Each course has its own isolated student list
    2. Students in course A don't appear in course B's list (unless enrolled in both)
    3. The same teacher can correctly isolate data across their own courses
    """
    # Create category
    category = CourseCategory(
        name='Computer Science',
        description='CS courses'
    )
    db.session.add(category)
    db.session.flush()
    
    # Create one teacher with user account
    teacher = Teacher(
        name='Dr. Teacher Multi',
        email='teachermulti@university.edu',
        phone='555-multi',
        department='Computer Science',
        title='Professor'
    )
    db.session.add(teacher)
    db.session.flush()
    
    user = User(
        username='teacher_multi',
        email='teachermulti@university.edu',
        role='teacher'
    )
    user.set_password('password123')
    user.teacher_profile = teacher
    db.session.add(user)
    db.session.flush()
    
    # Create multiple courses for this teacher
    courses = []
    for i in range(num_courses):
        course = Course(
            code=f'CS{100 + i}',
            name=f'Course {i}',
            description=f'Course CS{100 + i}',
            credits=3,
            capacity=30,
            teacher_id=teacher.id,
            category_id=category.id,
            status='active'
        )
        db.session.add(course)
        db.session.flush()
        courses.append(course)
    
    # Create students and enroll each in exactly one course
    course_students = {course.id: [] for course in courses}
    for course_idx, course in enumerate(courses):
        for student_idx in range(num_students_per_course):
            student = User(
                username=f'student_c{course_idx}_s{student_idx}',
                email=f'student_c{course_idx}_s{student_idx}@test.com',
                full_name=f'Student C{course_idx} S{student_idx}',
                role='student'
            )
            student.set_password('password123')
            db.session.add(student)
            db.session.flush()
            course_students[course.id].append(student.id)
            
            enrollment = Enrollment(
                user_id=student.id,
                course_id=course.id,
                status='enrolled'
            )
            db.session.add(enrollment)
    
    db.session.commit()
    
    # Create JWT token for teacher
    teacher_token = create_access_token(
        identity=str(user.id),
        additional_claims={'role': 'teacher'}
    )
    
    # Query each course and verify isolation
    for course in courses:
        response = client.get(
            f'/api/teacher/courses/{course.id}/students',
            headers={'Authorization': f'Bearer {teacher_token}'}
        )
        
        assert response.status_code == 200, \
            f"Teacher should be able to access course {course.id} students"
        
        data = response.get_json()
        returned_student_ids = {s['id'] for s in data['students']}
        expected_student_ids = set(course_students[course.id])
        
        # Property: Returned students should exactly match enrolled students
        assert returned_student_ids == expected_student_ids, \
            f"Course {course.id} should have exactly {len(expected_student_ids)} students, " \
            f"but returned {len(returned_student_ids)}"
        
        # Property: Should not contain students from other courses
        for other_course in courses:
            if other_course.id != course.id:
                other_course_students = set(course_students[other_course.id])
                overlap = returned_student_ids & other_course_students
                assert len(overlap) == 0, \
                    f"Course {course.id} should not contain students from course {other_course.id}"
        
        # Property: Count should match
        assert data['count'] == len(expected_student_ids), \
            f"Count should match number of students for course {course.id}"
