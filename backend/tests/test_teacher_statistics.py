"""
Unit tests for teacher statistics functionality.
Tests course statistics and aggregated teacher statistics.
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
        course3 = Course(
            code='CS301',
            name='Algorithms',
            description='Algorithm design and analysis',
            credits=4,
            capacity=20,
            teacher_id=teacher_id,
            category_id=sample_category,
            status='inactive'
        )
        
        db.session.add(course1)
        db.session.add(course2)
        db.session.add(course3)
        db.session.commit()
        
        return [course1.id, course2.id, course3.id]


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


class TestCourseStatistics:
    """Test course statistics endpoint"""
    
    def test_get_course_statistics_no_enrollments(self, client, teacher_token, teacher_courses):
        """Test getting statistics for a course with no enrollments"""
        course_id = teacher_courses[0]
        response = client.get(
            f'/api/teacher/courses/{course_id}/statistics',
            headers={'Authorization': f'Bearer {teacher_token}'}
        )
        
        assert response.status_code == 200
        data = response.get_json()
        assert 'statistics' in data
        
        stats = data['statistics']
        assert stats['course_id'] == course_id
        assert stats['course_code'] == 'CS101'
        assert stats['course_name'] == 'Introduction to Programming'
        assert stats['enrolled_count'] == 0
        assert stats['capacity'] == 30
        assert stats['available_seats'] == 30
        assert stats['capacity_utilization'] == 0.0
        assert stats['is_full'] is False
        assert 'enrollment_status' in stats
    
    def test_get_course_statistics_with_enrollments(self, client, teacher_token, teacher_courses, app):
        """Test getting statistics for a course with enrollments"""
        with app.app_context():
            # Create students and enroll them
            for i in range(10):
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
        response = client.get(
            f'/api/teacher/courses/{course_id}/statistics',
            headers={'Authorization': f'Bearer {teacher_token}'}
        )
        
        assert response.status_code == 200
        data = response.get_json()
        stats = data['statistics']
        
        assert stats['enrolled_count'] == 10
        assert stats['capacity'] == 30
        assert stats['available_seats'] == 20
        assert stats['capacity_utilization'] == 33.33
        assert stats['is_full'] is False
    
    def test_get_course_statistics_full_course(self, client, teacher_token, teacher_courses, app):
        """Test getting statistics for a full course"""
        with app.app_context():
            # Enroll exactly capacity number of students
            for i in range(30):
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
        response = client.get(
            f'/api/teacher/courses/{course_id}/statistics',
            headers={'Authorization': f'Bearer {teacher_token}'}
        )
        
        assert response.status_code == 200
        data = response.get_json()
        stats = data['statistics']
        
        assert stats['enrolled_count'] == 30
        assert stats['capacity'] == 30
        assert stats['available_seats'] == 0
        assert stats['capacity_utilization'] == 100.0
        assert stats['is_full'] is True
    
    def test_get_course_statistics_enrollment_status_breakdown(self, client, teacher_token, teacher_courses, app):
        """Test that statistics include enrollment status breakdown"""
        with app.app_context():
            # Create enrollments with different statuses
            statuses = ['enrolled'] * 10 + ['dropped'] * 3 + ['completed'] * 2
            for i, status in enumerate(statuses):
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
            f'/api/teacher/courses/{course_id}/statistics',
            headers={'Authorization': f'Bearer {teacher_token}'}
        )
        
        assert response.status_code == 200
        data = response.get_json()
        stats = data['statistics']
        
        # Enrolled count should only count 'enrolled' status
        assert stats['enrolled_count'] == 10
        
        # But enrollment_status should show all statuses
        assert stats['enrollment_status']['enrolled'] == 10
        assert stats['enrollment_status']['dropped'] == 3
        assert stats['enrollment_status']['completed'] == 2
    
    def test_get_course_statistics_other_teacher_course(self, client, teacher_token, other_teacher_course):
        """Test that teacher cannot access statistics of other teacher's course"""
        response = client.get(
            f'/api/teacher/courses/{other_teacher_course}/statistics',
            headers={'Authorization': f'Bearer {teacher_token}'}
        )
        
        assert response.status_code == 403
        data = response.get_json()
        assert data['error']['code'] == 'COURSE_OWNERSHIP_REQUIRED'
    
    def test_get_course_statistics_nonexistent_course(self, client, teacher_token):
        """Test getting statistics for nonexistent course"""
        response = client.get(
            '/api/teacher/courses/99999/statistics',
            headers={'Authorization': f'Bearer {teacher_token}'}
        )
        
        assert response.status_code == 404
        data = response.get_json()
        assert data['error']['code'] == 'COURSE_NOT_FOUND'
    
    def test_get_course_statistics_without_token(self, client, teacher_courses):
        """Test that unauthenticated user cannot access statistics"""
        course_id = teacher_courses[0]
        response = client.get(f'/api/teacher/courses/{course_id}/statistics')
        
        assert response.status_code == 401
    
    def test_get_course_statistics_as_student(self, client, student_token, teacher_courses):
        """Test that student cannot access course statistics"""
        course_id = teacher_courses[0]
        response = client.get(
            f'/api/teacher/courses/{course_id}/statistics',
            headers={'Authorization': f'Bearer {student_token}'}
        )
        
        assert response.status_code == 403
        data = response.get_json()
        assert data['error']['code'] == 'TEACHER_REQUIRED'


class TestTeacherAggregatedStatistics:
    """Test teacher aggregated statistics endpoint"""
    
    def test_get_teacher_statistics_no_courses(self, client, app):
        """Test getting statistics when teacher has no courses"""
        with app.app_context():
            # Create a teacher with no courses
            teacher = Teacher(
                name='Dr. New Teacher',
                email='new.teacher@university.edu',
                department='Physics'
            )
            db.session.add(teacher)
            db.session.flush()
            
            user = User(
                username='teacher_new',
                email='new.teacher@university.edu',
                role='teacher'
            )
            user.set_password('password123')
            user.teacher_profile = teacher
            db.session.add(user)
            db.session.commit()
            
            token = create_access_token(identity=str(user.id))
        
        response = client.get(
            '/api/teacher/statistics',
            headers={'Authorization': f'Bearer {token}'}
        )
        
        assert response.status_code == 200
        data = response.get_json()
        assert 'statistics' in data
        
        stats = data['statistics']
        assert stats['summary']['total_courses'] == 0
        assert stats['summary']['total_capacity'] == 0
        assert stats['summary']['total_enrolled'] == 0
        assert stats['summary']['total_available'] == 0
        assert stats['summary']['overall_capacity_utilization'] == 0.0
        assert len(stats['student_distribution']) == 0
    
    def test_get_teacher_statistics_with_courses_no_enrollments(self, client, teacher_token, teacher_courses):
        """Test getting statistics with courses but no enrollments"""
        response = client.get(
            '/api/teacher/statistics',
            headers={'Authorization': f'Bearer {teacher_token}'}
        )
        
        assert response.status_code == 200
        data = response.get_json()
        stats = data['statistics']
        
        # Summary statistics
        assert stats['summary']['total_courses'] == 3
        assert stats['summary']['total_capacity'] == 75  # 30 + 25 + 20
        assert stats['summary']['total_enrolled'] == 0
        assert stats['summary']['total_available'] == 75
        assert stats['summary']['overall_capacity_utilization'] == 0.0
        
        # Courses by status
        assert stats['courses_by_status']['active'] == 2
        assert stats['courses_by_status']['inactive'] == 1
        
        # Student distribution
        assert len(stats['student_distribution']) == 3
        for course_stats in stats['student_distribution']:
            assert course_stats['enrolled_count'] == 0
            assert course_stats['capacity_utilization'] == 0.0
            assert course_stats['is_full'] is False
    
    def test_get_teacher_statistics_with_enrollments(self, client, teacher_token, teacher_courses, app):
        """Test getting statistics with enrollments"""
        with app.app_context():
            # Enroll students in different courses
            # CS101: 15 students
            for i in range(15):
                student = User(
                    username=f'student_cs101_{i}',
                    email=f'student_cs101_{i}@test.com',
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
            
            # CS201: 20 students
            for i in range(20):
                student = User(
                    username=f'student_cs201_{i}',
                    email=f'student_cs201_{i}@test.com',
                    role='student'
                )
                student.set_password('password123')
                db.session.add(student)
                db.session.flush()
                
                enrollment = Enrollment(
                    user_id=student.id,
                    course_id=teacher_courses[1],
                    status='enrolled'
                )
                db.session.add(enrollment)
            
            # CS301: 5 students
            for i in range(5):
                student = User(
                    username=f'student_cs301_{i}',
                    email=f'student_cs301_{i}@test.com',
                    role='student'
                )
                student.set_password('password123')
                db.session.add(student)
                db.session.flush()
                
                enrollment = Enrollment(
                    user_id=student.id,
                    course_id=teacher_courses[2],
                    status='enrolled'
                )
                db.session.add(enrollment)
            
            db.session.commit()
        
        response = client.get(
            '/api/teacher/statistics',
            headers={'Authorization': f'Bearer {teacher_token}'}
        )
        
        assert response.status_code == 200
        data = response.get_json()
        stats = data['statistics']
        
        # Summary statistics
        assert stats['summary']['total_courses'] == 3
        assert stats['summary']['total_capacity'] == 75
        assert stats['summary']['total_enrolled'] == 40  # 15 + 20 + 5
        assert stats['summary']['total_available'] == 35
        assert stats['summary']['overall_capacity_utilization'] == 53.33
        
        # Student distribution should be sorted by enrolled count (descending)
        assert len(stats['student_distribution']) == 3
        assert stats['student_distribution'][0]['course_code'] == 'CS201'
        assert stats['student_distribution'][0]['enrolled_count'] == 20
        assert stats['student_distribution'][1]['course_code'] == 'CS101'
        assert stats['student_distribution'][1]['enrolled_count'] == 15
        assert stats['student_distribution'][2]['course_code'] == 'CS301'
        assert stats['student_distribution'][2]['enrolled_count'] == 5
    
    def test_get_teacher_statistics_capacity_utilization_calculation(self, client, teacher_token, teacher_courses, app):
        """Test that capacity utilization is calculated correctly for each course"""
        with app.app_context():
            # CS101: 15/30 = 50%
            for i in range(15):
                student = User(
                    username=f'student_cs101_{i}',
                    email=f'student_cs101_{i}@test.com',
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
            
            # CS201: 25/25 = 100% (full)
            for i in range(25):
                student = User(
                    username=f'student_cs201_{i}',
                    email=f'student_cs201_{i}@test.com',
                    role='student'
                )
                student.set_password('password123')
                db.session.add(student)
                db.session.flush()
                
                enrollment = Enrollment(
                    user_id=student.id,
                    course_id=teacher_courses[1],
                    status='enrolled'
                )
                db.session.add(enrollment)
            
            db.session.commit()
        
        response = client.get(
            '/api/teacher/statistics',
            headers={'Authorization': f'Bearer {teacher_token}'}
        )
        
        assert response.status_code == 200
        data = response.get_json()
        stats = data['statistics']
        
        # Find specific courses in distribution
        cs101 = next(c for c in stats['student_distribution'] if c['course_code'] == 'CS101')
        cs201 = next(c for c in stats['student_distribution'] if c['course_code'] == 'CS201')
        cs301 = next(c for c in stats['student_distribution'] if c['course_code'] == 'CS301')
        
        assert cs101['capacity_utilization'] == 50.0
        assert cs101['is_full'] is False
        
        assert cs201['capacity_utilization'] == 100.0
        assert cs201['is_full'] is True
        
        assert cs301['capacity_utilization'] == 0.0
        assert cs301['is_full'] is False
    
    def test_get_teacher_statistics_without_token(self, client):
        """Test that unauthenticated user cannot access statistics"""
        response = client.get('/api/teacher/statistics')
        
        assert response.status_code == 401
    
    def test_get_teacher_statistics_as_student(self, client, student_token):
        """Test that student cannot access teacher statistics"""
        response = client.get(
            '/api/teacher/statistics',
            headers={'Authorization': f'Bearer {student_token}'}
        )
        
        assert response.status_code == 403
        data = response.get_json()
        assert data['error']['code'] == 'TEACHER_REQUIRED'
    
    def test_get_teacher_statistics_only_enrolled_status_counted(self, client, teacher_token, teacher_courses, app):
        """Test that only 'enrolled' status is counted in statistics"""
        with app.app_context():
            # Create enrollments with different statuses
            for i in range(10):
                student = User(
                    username=f'student_enrolled_{i}',
                    email=f'student_enrolled_{i}@test.com',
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
            
            # Add dropped and completed enrollments (should not be counted)
            for i in range(5):
                student = User(
                    username=f'student_dropped_{i}',
                    email=f'student_dropped_{i}@test.com',
                    role='student'
                )
                student.set_password('password123')
                db.session.add(student)
                db.session.flush()
                
                enrollment = Enrollment(
                    user_id=student.id,
                    course_id=teacher_courses[0],
                    status='dropped'
                )
                db.session.add(enrollment)
            
            db.session.commit()
        
        response = client.get(
            '/api/teacher/statistics',
            headers={'Authorization': f'Bearer {teacher_token}'}
        )
        
        assert response.status_code == 200
        data = response.get_json()
        stats = data['statistics']
        
        # Should only count 10 enrolled students, not the 5 dropped ones
        assert stats['summary']['total_enrolled'] == 10
        
        cs101 = next(c for c in stats['student_distribution'] if c['course_code'] == 'CS101')
        assert cs101['enrolled_count'] == 10
