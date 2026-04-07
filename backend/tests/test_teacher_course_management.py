"""
Unit tests for teacher course management functionality.
Tests teacher course listing, details, and updates.
"""
import pytest
from app import db
from app.models.user import User
from app.models.teacher import Teacher
from app.models.course import Course
from app.models.category import CourseCategory
from app.models.enrollment import Enrollment
from flask_jwt_extended import create_access_token


@pytest.fixture
def teacher_user_with_profile(app):
    """Create a teacher user with linked teacher profile"""
    with app.app_context():
        # Create teacher profile
        teacher = Teacher(
            name='Dr. Alice Johnson',
            email='alice.johnson@university.edu',
            phone='555-1234',
            department='Computer Science',
            title='Professor'
        )
        db.session.add(teacher)
        db.session.flush()
        
        # Create user account linked to teacher
        user = User(
            username='teacher_alice',
            email='alice.johnson@university.edu',
            role='teacher'
        )
        user.set_password('password123')
        user.teacher_profile = teacher
        db.session.add(user)
        db.session.commit()
        
        return user.id, teacher.id


@pytest.fixture
def teacher_token(app, teacher_user_with_profile):
    """Create JWT token for teacher user"""
    with app.app_context():
        user_id, _ = teacher_user_with_profile
        return create_access_token(identity=str(user_id), additional_claims={'role': 'teacher'})


@pytest.fixture
def student_token(app):
    """Create JWT token for student user"""
    with app.app_context():
        student = User(
            username='student_test',
            email='student@test.com',
            role='student'
        )
        student.set_password('password123')
        db.session.add(student)
        db.session.commit()
        return create_access_token(identity=str(student.id))


@pytest.fixture
def sample_category(app):
    """Create a sample category for testing"""
    with app.app_context():
        category = CourseCategory(
            name='Computer Science',
            description='CS courses'
        )
        db.session.add(category)
        db.session.commit()
        return category.id


@pytest.fixture
def teacher_courses(app, teacher_user_with_profile, sample_category):
    """Create courses for the teacher"""
    with app.app_context():
        _, teacher_id = teacher_user_with_profile
        
        course1 = Course(
            code='CS101',
            name='Introduction to Programming',
            description='Basic programming concepts',
            credits=3,
            capacity=30,
            teacher_id=teacher_id,
            category_id=sample_category,
            schedule='Mon/Wed 10:00-11:30',
            location='Room 101',
            status='active'
        )
        course2 = Course(
            code='CS201',
            name='Data Structures',
            description='Advanced data structures',
            credits=4,
            capacity=25,
            teacher_id=teacher_id,
            category_id=sample_category,
            schedule='Tue/Thu 14:00-15:30',
            location='Room 202',
            status='active'
        )
        
        db.session.add(course1)
        db.session.add(course2)
        db.session.commit()
        
        return [course1.id, course2.id]


@pytest.fixture
def other_teacher_course(app, sample_category):
    """Create a course for a different teacher"""
    with app.app_context():
        # Create another teacher
        other_teacher = Teacher(
            name='Dr. Bob Smith',
            email='bob.smith@university.edu',
            department='Mathematics'
        )
        db.session.add(other_teacher)
        db.session.flush()
        
        course = Course(
            code='MATH101',
            name='Calculus I',
            description='Introduction to calculus',
            credits=4,
            capacity=40,
            teacher_id=other_teacher.id,
            category_id=sample_category
        )
        db.session.add(course)
        db.session.commit()
        
        return course.id


class TestTeacherCourseList:
    """Test teacher course listing functionality"""
    
    def test_get_my_courses_empty(self, client, teacher_token):
        """Test getting courses when teacher has no courses"""
        response = client.get(
            '/api/teacher/courses',
            headers={'Authorization': f'Bearer {teacher_token}'}
        )
        
        assert response.status_code == 200
        data = response.get_json()
        assert 'courses' in data
        assert data['count'] == 0
        assert len(data['courses']) == 0
    
    def test_get_my_courses_with_courses(self, client, teacher_token, teacher_courses):
        """Test getting courses when teacher has courses"""
        response = client.get(
            '/api/teacher/courses',
            headers={'Authorization': f'Bearer {teacher_token}'}
        )
        
        assert response.status_code == 200
        data = response.get_json()
        assert data['count'] == 2
        assert len(data['courses']) == 2
        
        # Verify course details
        course_codes = [c['code'] for c in data['courses']]
        assert 'CS101' in course_codes
        assert 'CS201' in course_codes
        
        # Verify statistics are included
        for course in data['courses']:
            assert 'enrolled_count' in course
            assert 'is_full' in course
            assert 'capacity_utilization' in course
    
    def test_get_my_courses_with_enrollments(self, client, teacher_token, teacher_courses, app):
        """Test that course statistics reflect enrollments"""
        with app.app_context():
            # Create a student and enroll in first course
            student = User(
                username='student1',
                email='student1@test.com',
                role='student'
            )
            student.set_password('password123')
            db.session.add(student)
            db.session.flush()
            
            enrollment = Enrollment(
                user_id=student.id,
                course_id=teacher_courses[0],
                status='enrolled'
            )
            db.session.add(enrollment)
            db.session.commit()
        
        response = client.get(
            '/api/teacher/courses',
            headers={'Authorization': f'Bearer {teacher_token}'}
        )
        
        assert response.status_code == 200
        data = response.get_json()
        
        # Find CS101 course
        cs101 = next(c for c in data['courses'] if c['code'] == 'CS101')
        assert cs101['enrolled_count'] == 1
        assert cs101['capacity_utilization'] > 0
    
    def test_get_my_courses_without_token(self, client):
        """Test that unauthenticated user cannot access courses"""
        response = client.get('/api/teacher/courses')
        
        assert response.status_code == 401
    
    def test_get_my_courses_as_student(self, client, student_token):
        """Test that student cannot access teacher courses endpoint"""
        response = client.get(
            '/api/teacher/courses',
            headers={'Authorization': f'Bearer {student_token}'}
        )
        
        assert response.status_code == 403
        data = response.get_json()
        assert data['error']['code'] == 'TEACHER_REQUIRED'


class TestTeacherCourseDetail:
    """Test teacher course detail functionality"""
    
    def test_get_course_detail_own_course(self, client, teacher_token, teacher_courses):
        """Test getting details of own course"""
        course_id = teacher_courses[0]
        response = client.get(
            f'/api/teacher/courses/{course_id}',
            headers={'Authorization': f'Bearer {teacher_token}'}
        )
        
        assert response.status_code == 200
        data = response.get_json()
        assert 'course' in data
        assert data['course']['code'] == 'CS101'
        assert data['course']['name'] == 'Introduction to Programming'
        assert 'enrolled_count' in data['course']
        assert 'is_full' in data['course']
        assert 'capacity_utilization' in data['course']
    
    def test_get_course_detail_other_teacher_course(self, client, teacher_token, other_teacher_course):
        """Test that teacher cannot access other teacher's course"""
        response = client.get(
            f'/api/teacher/courses/{other_teacher_course}',
            headers={'Authorization': f'Bearer {teacher_token}'}
        )
        
        assert response.status_code == 403
        data = response.get_json()
        assert data['error']['code'] == 'COURSE_OWNERSHIP_REQUIRED'
    
    def test_get_course_detail_nonexistent(self, client, teacher_token):
        """Test getting details of nonexistent course"""
        response = client.get(
            '/api/teacher/courses/99999',
            headers={'Authorization': f'Bearer {teacher_token}'}
        )
        
        assert response.status_code == 404
        data = response.get_json()
        assert data['error']['code'] == 'COURSE_NOT_FOUND'
    
    def test_get_course_detail_without_token(self, client, teacher_courses):
        """Test that unauthenticated user cannot access course details"""
        course_id = teacher_courses[0]
        response = client.get(f'/api/teacher/courses/{course_id}')
        
        assert response.status_code == 401


class TestTeacherCourseUpdate:
    """Test teacher course update functionality"""
    
    def test_update_course_description(self, client, teacher_token, teacher_courses):
        """Test updating course description"""
        course_id = teacher_courses[0]
        response = client.put(
            f'/api/teacher/courses/{course_id}',
            json={'description': 'Updated description for programming course'},
            headers={'Authorization': f'Bearer {teacher_token}'}
        )
        
        assert response.status_code == 200
        data = response.get_json()
        assert data['message'] == 'Course updated successfully'
        assert data['course']['description'] == 'Updated description for programming course'
    
    def test_update_course_schedule_and_location(self, client, teacher_token, teacher_courses):
        """Test updating course schedule and location"""
        course_id = teacher_courses[0]
        response = client.put(
            f'/api/teacher/courses/{course_id}',
            json={
                'schedule': 'Mon/Wed/Fri 09:00-10:00',
                'location': 'Room 305'
            },
            headers={'Authorization': f'Bearer {teacher_token}'}
        )
        
        assert response.status_code == 200
        data = response.get_json()
        assert data['course']['schedule'] == 'Mon/Wed/Fri 09:00-10:00'
        assert data['course']['location'] == 'Room 305'
    
    def test_update_course_capacity_valid(self, client, teacher_token, teacher_courses):
        """Test updating course capacity to valid value"""
        course_id = teacher_courses[0]
        response = client.put(
            f'/api/teacher/courses/{course_id}',
            json={'capacity': 40},
            headers={'Authorization': f'Bearer {teacher_token}'}
        )
        
        assert response.status_code == 200
        data = response.get_json()
        assert data['course']['capacity'] == 40
    
    def test_update_course_capacity_below_enrollment(self, client, teacher_token, teacher_courses, app):
        """Test that capacity cannot be set below current enrollment count"""
        with app.app_context():
            # Create students and enroll them
            for i in range(5):
                student = User(
                    username=f'student{i}',
                    email=f'student{i}@test.com',
                    role='student'
                )
                student.set_password('password123')
                db.session.add(student)
                db.session.flush()
                
                enrollment = Enrollment(
                    user_id=student.id,
                    course_id=teacher_courses[0],
                    status='enrolled'
                )
                db.session.add(enrollment)
            db.session.commit()
        
        course_id = teacher_courses[0]
        response = client.put(
            f'/api/teacher/courses/{course_id}',
            json={'capacity': 3},  # Less than 5 enrolled students
            headers={'Authorization': f'Bearer {teacher_token}'}
        )
        
        assert response.status_code == 409
        data = response.get_json()
        assert data['error']['code'] == 'CAPACITY_BELOW_ENROLLMENT'
        assert '5' in data['error']['message']  # Should mention current enrollment
    
    def test_update_course_capacity_invalid(self, client, teacher_token, teacher_courses):
        """Test that invalid capacity values are rejected"""
        course_id = teacher_courses[0]
        
        # Test negative capacity
        response = client.put(
            f'/api/teacher/courses/{course_id}',
            json={'capacity': -10},
            headers={'Authorization': f'Bearer {teacher_token}'}
        )
        assert response.status_code == 400
        
        # Test zero capacity
        response = client.put(
            f'/api/teacher/courses/{course_id}',
            json={'capacity': 0},
            headers={'Authorization': f'Bearer {teacher_token}'}
        )
        assert response.status_code == 400
    
    def test_update_course_status(self, client, teacher_token, teacher_courses):
        """Test updating course status"""
        course_id = teacher_courses[0]
        response = client.put(
            f'/api/teacher/courses/{course_id}',
            json={'status': 'inactive'},
            headers={'Authorization': f'Bearer {teacher_token}'}
        )
        
        assert response.status_code == 200
        data = response.get_json()
        assert data['course']['status'] == 'inactive'
    
    def test_update_course_invalid_status(self, client, teacher_token, teacher_courses):
        """Test that invalid status values are rejected"""
        course_id = teacher_courses[0]
        response = client.put(
            f'/api/teacher/courses/{course_id}',
            json={'status': 'invalid_status'},
            headers={'Authorization': f'Bearer {teacher_token}'}
        )
        
        assert response.status_code == 400
        data = response.get_json()
        assert data['error']['code'] == 'INVALID_STATUS'
    
    def test_update_course_multiple_fields(self, client, teacher_token, teacher_courses):
        """Test updating multiple course fields at once"""
        course_id = teacher_courses[0]
        response = client.put(
            f'/api/teacher/courses/{course_id}',
            json={
                'description': 'Comprehensive programming course',
                'schedule': 'Mon/Wed 11:00-12:30',
                'location': 'Lab 401',
                'capacity': 35,
                'status': 'active'
            },
            headers={'Authorization': f'Bearer {teacher_token}'}
        )
        
        assert response.status_code == 200
        data = response.get_json()
        assert data['course']['description'] == 'Comprehensive programming course'
        assert data['course']['schedule'] == 'Mon/Wed 11:00-12:30'
        assert data['course']['location'] == 'Lab 401'
        assert data['course']['capacity'] == 35
        assert data['course']['status'] == 'active'
    
    def test_update_other_teacher_course(self, client, teacher_token, other_teacher_course):
        """Test that teacher cannot update other teacher's course"""
        response = client.put(
            f'/api/teacher/courses/{other_teacher_course}',
            json={'description': 'Trying to update'},
            headers={'Authorization': f'Bearer {teacher_token}'}
        )
        
        assert response.status_code == 403
        data = response.get_json()
        assert data['error']['code'] == 'COURSE_OWNERSHIP_REQUIRED'
    
    def test_update_course_without_token(self, client, teacher_courses):
        """Test that unauthenticated user cannot update course"""
        course_id = teacher_courses[0]
        response = client.put(
            f'/api/teacher/courses/{course_id}',
            json={'description': 'Updated'}
        )
        
        assert response.status_code == 401
    
    def test_update_course_as_student(self, client, student_token, teacher_courses):
        """Test that student cannot update course"""
        course_id = teacher_courses[0]
        response = client.put(
            f'/api/teacher/courses/{course_id}',
            json={'description': 'Updated'},
            headers={'Authorization': f'Bearer {student_token}'}
        )
        
        assert response.status_code == 403
        data = response.get_json()
        assert data['error']['code'] == 'TEACHER_REQUIRED'
    
    def test_update_course_empty_body(self, client, teacher_token, teacher_courses):
        """Test updating course with empty request body"""
        course_id = teacher_courses[0]
        response = client.put(
            f'/api/teacher/courses/{course_id}',
            json={},
            headers={'Authorization': f'Bearer {teacher_token}'}
        )
        
        # Should succeed but not change anything
        assert response.status_code == 200
    
    def test_update_nonexistent_course(self, client, teacher_token):
        """Test updating a course that doesn't exist"""
        response = client.put(
            '/api/teacher/courses/99999',
            json={'description': 'Updated'},
            headers={'Authorization': f'Bearer {teacher_token}'}
        )
        
        assert response.status_code == 404
        data = response.get_json()
        assert data['error']['code'] == 'COURSE_NOT_FOUND'



class TestTeacherCourseStudents:
    """Test teacher course student list functionality"""
    
    def test_get_course_students_empty(self, client, teacher_token, teacher_courses):
        """Test getting student list when no students are enrolled"""
        course_id = teacher_courses[0]
        response = client.get(
            f'/api/teacher/courses/{course_id}/students',
            headers={'Authorization': f'Bearer {teacher_token}'}
        )
        
        assert response.status_code == 200
        data = response.get_json()
        assert 'students' in data
        assert data['count'] == 0
        assert len(data['students']) == 0
        assert 'course' in data
        assert data['course']['code'] == 'CS101'
    
    def test_get_course_students_with_enrollments(self, client, teacher_token, teacher_courses, app):
        """Test getting student list with enrolled students"""
        with app.app_context():
            # Create students and enroll them
            student_ids = []
            for i in range(3):
                student = User(
                    username=f'student{i}',
                    email=f'student{i}@test.com',
                    full_name=f'Student {i}',
                    role='student'
                )
                student.set_password('password123')
                db.session.add(student)
                db.session.flush()
                student_ids.append(student.id)
                
                enrollment = Enrollment(
                    user_id=student.id,
                    course_id=teacher_courses[0],
                    status='enrolled'
                )
                db.session.add(enrollment)
            db.session.commit()
        
        course_id = teacher_courses[0]
        response = client.get(
            f'/api/teacher/courses/{course_id}/students',
            headers={'Authorization': f'Bearer {teacher_token}'}
        )
        
        assert response.status_code == 200
        data = response.get_json()
        assert data['count'] == 3
        assert len(data['students']) == 3
        
        # Verify student information is included
        for student in data['students']:
            assert 'id' in student
            assert 'username' in student
            assert 'email' in student
            assert 'full_name' in student
            assert 'enrollment' in student
            assert 'enrolled_at' in student['enrollment']
            assert student['enrollment']['status'] == 'enrolled'
    
    def test_get_course_students_only_enrolled_status(self, client, teacher_token, teacher_courses, app):
        """Test that only students with 'enrolled' status are returned"""
        with app.app_context():
            # Create students with different enrollment statuses
            for i, status in enumerate(['enrolled', 'dropped', 'completed', 'enrolled']):
                student = User(
                    username=f'student{i}',
                    email=f'student{i}@test.com',
                    role='student'
                )
                student.set_password('password123')
                db.session.add(student)
                db.session.flush()
                
                enrollment = Enrollment(
                    user_id=student.id,
                    course_id=teacher_courses[0],
                    status=status
                )
                db.session.add(enrollment)
            db.session.commit()
        
        course_id = teacher_courses[0]
        response = client.get(
            f'/api/teacher/courses/{course_id}/students',
            headers={'Authorization': f'Bearer {teacher_token}'}
        )
        
        assert response.status_code == 200
        data = response.get_json()
        # Should only return 2 students with 'enrolled' status
        assert data['count'] == 2
        assert len(data['students']) == 2
        for student in data['students']:
            assert student['enrollment']['status'] == 'enrolled'
    
    def test_get_course_students_other_teacher_course(self, client, teacher_token, other_teacher_course):
        """Test that teacher cannot access student list of other teacher's course"""
        response = client.get(
            f'/api/teacher/courses/{other_teacher_course}/students',
            headers={'Authorization': f'Bearer {teacher_token}'}
        )
        
        assert response.status_code == 403
        data = response.get_json()
        assert data['error']['code'] == 'COURSE_OWNERSHIP_REQUIRED'
    
    def test_get_course_students_nonexistent_course(self, client, teacher_token):
        """Test getting student list for nonexistent course"""
        response = client.get(
            '/api/teacher/courses/99999/students',
            headers={'Authorization': f'Bearer {teacher_token}'}
        )
        
        assert response.status_code == 404
        data = response.get_json()
        assert data['error']['code'] == 'COURSE_NOT_FOUND'
    
    def test_get_course_students_without_token(self, client, teacher_courses):
        """Test that unauthenticated user cannot access student list"""
        course_id = teacher_courses[0]
        response = client.get(f'/api/teacher/courses/{course_id}/students')
        
        assert response.status_code == 401
    
    def test_get_course_students_as_student(self, client, student_token, teacher_courses):
        """Test that student cannot access teacher's student list endpoint"""
        course_id = teacher_courses[0]
        response = client.get(
            f'/api/teacher/courses/{course_id}/students',
            headers={'Authorization': f'Bearer {student_token}'}
        )
        
        assert response.status_code == 403
        data = response.get_json()
        assert data['error']['code'] == 'TEACHER_REQUIRED'
    
    def test_get_course_students_data_isolation(self, client, teacher_token, teacher_courses, app):
        """Test that teacher only sees students from their own course"""
        with app.app_context():
            # Create students enrolled in teacher's course
            for i in range(2):
                student = User(
                    username=f'student_course1_{i}',
                    email=f'student_course1_{i}@test.com',
                    role='student'
                )
                student.set_password('password123')
                db.session.add(student)
                db.session.flush()
                
                enrollment = Enrollment(
                    user_id=student.id,
                    course_id=teacher_courses[0],
                    status='enrolled'
                )
                db.session.add(enrollment)
            
            # Create students enrolled in another course
            for i in range(3):
                student = User(
                    username=f'student_course2_{i}',
                    email=f'student_course2_{i}@test.com',
                    role='student'
                )
                student.set_password('password123')
                db.session.add(student)
                db.session.flush()
                
                enrollment = Enrollment(
                    user_id=student.id,
                    course_id=teacher_courses[1],  # Different course
                    status='enrolled'
                )
                db.session.add(enrollment)
            db.session.commit()
        
        # Get students for first course
        course_id = teacher_courses[0]
        response = client.get(
            f'/api/teacher/courses/{course_id}/students',
            headers={'Authorization': f'Bearer {teacher_token}'}
        )
        
        assert response.status_code == 200
        data = response.get_json()
        # Should only return 2 students from course 1
        assert data['count'] == 2
        
        # Verify all returned students are from course 1
        for student in data['students']:
            assert 'course1' in student['username']
