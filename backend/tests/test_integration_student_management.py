"""
Integration tests for teacher student management functionality.
Tests the complete student management workflow including listing students,
data isolation, and permission validation.

Validates Requirements: 4.1, 4.2, 4.3
"""
import pytest
from app import db
from app.models.user import User
from app.models.teacher import Teacher
from app.models.course import Course
from app.models.category import CourseCategory
from app.models.enrollment import Enrollment


class TestStudentManagementIntegration:
    """Integration tests for teacher student management workflow"""
    
    def test_complete_student_management_workflow(self, client, app):
        """
        Test complete student management workflow from course creation to student listing.
        Validates Requirements: 4.1, 4.2
        """
        with app.app_context():
            # Step 1: Create teacher with user account
            teacher = Teacher(
                name='Dr. Student Manager',
                email='student.manager@university.edu',
                department='Computer Science'
            )
            db.session.add(teacher)
            db.session.flush()
            
            user = User(
                username='student_manager',
                email='student.manager@university.edu',
                role='teacher'
            )
            user.set_password('Password123')
            user.teacher_profile = teacher
            db.session.add(user)
            db.session.flush()
            
            # Step 2: Create category and course
            category = CourseCategory(
                name='Computer Science',
                description='CS courses'
            )
            db.session.add(category)
            db.session.flush()
            
            course = Course(
                code='CS101',
                name='Introduction to Programming',
                description='Basic programming',
                credits=3,
                capacity=30,
                teacher_id=teacher.id,
                category_id=category.id
            )
            db.session.add(course)
            db.session.flush()
            course_id = course.id
            
            # Step 3: Create students and enroll them
            student_ids = []
            for i in range(5):
                student = User(
                    username=f'student_{i}',
                    email=f'student{i}@test.com',
                    full_name=f'Student {i}',
                    role='student'
                )
                student.set_password('Password123')
                db.session.add(student)
                db.session.flush()
                student_ids.append(student.id)
                
                enrollment = Enrollment(
                    user_id=student.id,
                    course_id=course.id,
                    status='enrolled'
                )
                db.session.add(enrollment)
            
            db.session.commit()
        
        # Step 4: Login as teacher
        login_response = client.post('/api/auth/login', json={
            'username': 'student_manager',
            'password': 'Password123'
        })
        
        assert login_response.status_code == 200
        token = login_response.get_json()['access_token']
        headers = {'Authorization': f'Bearer {token}'}
        
        # Step 5: Get student list (Requirement 4.1, 4.2)
        response = client.get(
            f'/api/teacher/courses/{course_id}/students',
            headers=headers
        )
        
        assert response.status_code == 200
        data = response.get_json()
        
        # Verify response structure
        assert 'students' in data
        assert 'count' in data
        assert 'course' in data
        
        # Verify student count
        assert data['count'] == 5
        assert len(data['students']) == 5
        
        # Verify course information
        assert data['course']['code'] == 'CS101'
        assert data['course']['name'] == 'Introduction to Programming'
        
        # Verify student information (Requirement 4.4)
        for student in data['students']:
            assert 'id' in student
            assert 'username' in student
            assert 'email' in student
            assert 'full_name' in student
            assert 'enrollment' in student
            assert student['enrollment']['status'] == 'enrolled'
            assert 'enrolled_at' in student['enrollment']
    
    def test_student_list_data_isolation(self, client, app):
        """
        Test that teacher only sees students from their own courses.
        Validates Requirements: 4.2, 8.4
        """
        with app.app_context():
            # Create two teachers
            teacher1 = Teacher(
                name='Dr. Teacher One',
                email='teacher1@university.edu'
            )
            teacher2 = Teacher(
                name='Dr. Teacher Two',
                email='teacher2@university.edu'
            )
            db.session.add_all([teacher1, teacher2])
            db.session.flush()
            
            user1 = User(
                username='teacher_one',
                email='teacher1@university.edu',
                role='teacher'
            )
            user1.set_password('Password123')
            user1.teacher_profile = teacher1
            
            user2 = User(
                username='teacher_two',
                email='teacher2@university.edu',
                role='teacher'
            )
            user2.set_password('Password123')
            user2.teacher_profile = teacher2
            
            db.session.add_all([user1, user2])
            db.session.flush()
            
            # Create category
            category = CourseCategory(name='Test', description='Test')
            db.session.add(category)
            db.session.flush()
            
            # Create courses for each teacher
            course1 = Course(
                code='COURSE1',
                name='Course One',
                description='Test',
                credits=3,
                capacity=20,
                teacher_id=teacher1.id,
                category_id=category.id
            )
            course2 = Course(
                code='COURSE2',
                name='Course Two',
                description='Test',
                credits=3,
                capacity=20,
                teacher_id=teacher2.id,
                category_id=category.id
            )
            db.session.add_all([course1, course2])
            db.session.flush()
            course1_id = course1.id
            
            # Create students for course1
            for i in range(3):
                student = User(
                    username=f'student_course1_{i}',
                    email=f'student_course1_{i}@test.com',
                    full_name=f'Course1 Student {i}',
                    role='student'
                )
                student.set_password('Password123')
                db.session.add(student)
                db.session.flush()
                
                enrollment = Enrollment(
                    user_id=student.id,
                    course_id=course1.id,
                    status='enrolled'
                )
                db.session.add(enrollment)
            
            # Create students for course2
            for i in range(4):
                student = User(
                    username=f'student_course2_{i}',
                    email=f'student_course2_{i}@test.com',
                    full_name=f'Course2 Student {i}',
                    role='student'
                )
                student.set_password('Password123')
                db.session.add(student)
                db.session.flush()
                
                enrollment = Enrollment(
                    user_id=student.id,
                    course_id=course2.id,
                    status='enrolled'
                )
                db.session.add(enrollment)
            
            db.session.commit()
        
        # Login as teacher1
        login_response = client.post('/api/auth/login', json={
            'username': 'teacher_one',
            'password': 'Password123'
        })
        token = login_response.get_json()['access_token']
        
        # Get students for course1
        response = client.get(
            f'/api/teacher/courses/{course1_id}/students',
            headers={'Authorization': f'Bearer {token}'}
        )
        
        assert response.status_code == 200
        data = response.get_json()
        
        # Should only see 3 students from course1
        assert data['count'] == 3
        
        # Verify all students are from course1
        for student in data['students']:
            assert 'course1' in student['username']
            assert 'Course1' in student['full_name']
    
    def test_permission_validation_other_teacher_students(self, client, app):
        """
        Test that teacher cannot access student list of other teacher's course.
        Validates Requirements: 4.3, 8.2
        """
        with app.app_context():
            # Create two teachers
            teacher1 = Teacher(name='Dr. Teacher One', email='teacher1@university.edu')
            teacher2 = Teacher(name='Dr. Teacher Two', email='teacher2@university.edu')
            db.session.add_all([teacher1, teacher2])
            db.session.flush()
            
            user1 = User(
                username='teacher_perm_one',
                email='teacher1@university.edu',
                role='teacher'
            )
            user1.set_password('Password123')
            user1.teacher_profile = teacher1
            
            user2 = User(
                username='teacher_perm_two',
                email='teacher2@university.edu',
                role='teacher'
            )
            user2.set_password('Password123')
            user2.teacher_profile = teacher2
            
            db.session.add_all([user1, user2])
            db.session.flush()
            
            # Create category
            category = CourseCategory(name='Test', description='Test')
            db.session.add(category)
            db.session.flush()
            
            # Create course for teacher2
            course = Course(
                code='PERM101',
                name='Permission Test',
                description='Test',
                credits=3,
                capacity=20,
                teacher_id=teacher2.id,
                category_id=category.id
            )
            db.session.add(course)
            db.session.flush()
            course_id = course.id
            
            # Add students to course
            for i in range(2):
                student = User(
                    username=f'student_perm_{i}',
                    email=f'student_perm_{i}@test.com',
                    role='student'
                )
                student.set_password('Password123')
                db.session.add(student)
                db.session.flush()
                
                enrollment = Enrollment(
                    user_id=student.id,
                    course_id=course.id,
                    status='enrolled'
                )
                db.session.add(enrollment)
            
            db.session.commit()
        
        # Login as teacher1
        login_response = client.post('/api/auth/login', json={
            'username': 'teacher_perm_one',
            'password': 'Password123'
        })
        token = login_response.get_json()['access_token']
        
        # Try to access teacher2's course students
        response = client.get(
            f'/api/teacher/courses/{course_id}/students',
            headers={'Authorization': f'Bearer {token}'}
        )
        
        assert response.status_code == 403
        data = response.get_json()
        assert data['error']['code'] == 'COURSE_OWNERSHIP_REQUIRED'
    
    def test_student_cannot_access_student_list_endpoint(self, client, app):
        """
        Test that student users cannot access teacher's student list endpoint.
        Validates Requirement: 2.5
        """
        with app.app_context():
            # Create teacher and course
            teacher = Teacher(name='Dr. Test', email='test@university.edu')
            db.session.add(teacher)
            db.session.flush()
            
            category = CourseCategory(name='Test', description='Test')
            db.session.add(category)
            db.session.flush()
            
            course = Course(
                code='TEST101',
                name='Test',
                description='Test',
                credits=3,
                capacity=20,
                teacher_id=teacher.id,
                category_id=category.id
            )
            db.session.add(course)
            db.session.flush()
            course_id = course.id
            
            # Create student
            student = User(
                username='student_access',
                email='student_access@test.com',
                role='student'
            )
            student.set_password('Password123')
            db.session.add(student)
            db.session.commit()
        
        # Login as student
        login_response = client.post('/api/auth/login', json={
            'username': 'student_access',
            'password': 'Password123'
        })
        token = login_response.get_json()['access_token']
        
        # Try to access student list
        response = client.get(
            f'/api/teacher/courses/{course_id}/students',
            headers={'Authorization': f'Bearer {token}'}
        )
        
        assert response.status_code == 403
        data = response.get_json()
        assert data['error']['code'] == 'TEACHER_REQUIRED'
    
    def test_empty_student_list(self, client, app):
        """
        Test that course with no enrolled students returns empty list.
        Validates Requirement: 4.5
        """
        with app.app_context():
            # Create teacher and course
            teacher = Teacher(name='Dr. Empty', email='empty@university.edu')
            db.session.add(teacher)
            db.session.flush()
            
            user = User(
                username='empty_teacher',
                email='empty@university.edu',
                role='teacher'
            )
            user.set_password('Password123')
            user.teacher_profile = teacher
            db.session.add(user)
            db.session.flush()
            
            category = CourseCategory(name='Test', description='Test')
            db.session.add(category)
            db.session.flush()
            
            course = Course(
                code='EMPTY101',
                name='Empty Course',
                description='Test',
                credits=3,
                capacity=20,
                teacher_id=teacher.id,
                category_id=category.id
            )
            db.session.add(course)
            db.session.commit()
            course_id = course.id
        
        # Login
        login_response = client.post('/api/auth/login', json={
            'username': 'empty_teacher',
            'password': 'Password123'
        })
        token = login_response.get_json()['access_token']
        
        # Get student list
        response = client.get(
            f'/api/teacher/courses/{course_id}/students',
            headers={'Authorization': f'Bearer {token}'}
        )
        
        assert response.status_code == 200
        data = response.get_json()
        assert data['count'] == 0
        assert len(data['students']) == 0
        assert data['course']['code'] == 'EMPTY101'
    
    def test_student_list_only_enrolled_status(self, client, app):
        """
        Test that only students with 'enrolled' status are returned.
        Validates Requirement: 4.2
        """
        with app.app_context():
            # Create teacher and course
            teacher = Teacher(name='Dr. Status', email='status@university.edu')
            db.session.add(teacher)
            db.session.flush()
            
            user = User(
                username='status_teacher',
                email='status@university.edu',
                role='teacher'
            )
            user.set_password('Password123')
            user.teacher_profile = teacher
            db.session.add(user)
            db.session.flush()
            
            category = CourseCategory(name='Test', description='Test')
            db.session.add(category)
            db.session.flush()
            
            course = Course(
                code='STATUS101',
                name='Status Test',
                description='Test',
                credits=3,
                capacity=20,
                teacher_id=teacher.id,
                category_id=category.id
            )
            db.session.add(course)
            db.session.flush()
            course_id = course.id
            
            # Create students with different enrollment statuses
            statuses = ['enrolled', 'dropped', 'completed', 'enrolled', 'dropped', 'enrolled']
            for i, status in enumerate(statuses):
                student = User(
                    username=f'student_status_{i}',
                    email=f'student_status_{i}@test.com',
                    full_name=f'Student {i}',
                    role='student'
                )
                student.set_password('Password123')
                db.session.add(student)
                db.session.flush()
                
                enrollment = Enrollment(
                    user_id=student.id,
                    course_id=course.id,
                    status=status
                )
                db.session.add(enrollment)
            
            db.session.commit()
        
        # Login
        login_response = client.post('/api/auth/login', json={
            'username': 'status_teacher',
            'password': 'Password123'
        })
        token = login_response.get_json()['access_token']
        
        # Get student list
        response = client.get(
            f'/api/teacher/courses/{course_id}/students',
            headers={'Authorization': f'Bearer {token}'}
        )
        
        assert response.status_code == 200
        data = response.get_json()
        
        # Should only return 3 students with 'enrolled' status
        assert data['count'] == 3
        assert len(data['students']) == 3
        
        # Verify all returned students have 'enrolled' status
        for student in data['students']:
            assert student['enrollment']['status'] == 'enrolled'
    
    def test_nonexistent_course_student_list(self, client, app):
        """
        Test that requesting student list for nonexistent course returns 404.
        Validates Requirement: 4.1
        """
        with app.app_context():
            # Create teacher
            teacher = Teacher(name='Dr. Test', email='test@university.edu')
            db.session.add(teacher)
            db.session.flush()
            
            user = User(
                username='test_teacher',
                email='test@university.edu',
                role='teacher'
            )
            user.set_password('Password123')
            user.teacher_profile = teacher
            db.session.add(user)
            db.session.commit()
        
        # Login
        login_response = client.post('/api/auth/login', json={
            'username': 'test_teacher',
            'password': 'Password123'
        })
        token = login_response.get_json()['access_token']
        
        # Try to get students for nonexistent course
        response = client.get(
            '/api/teacher/courses/99999/students',
            headers={'Authorization': f'Bearer {token}'}
        )
        
        assert response.status_code == 404
        data = response.get_json()
        assert data['error']['code'] == 'COURSE_NOT_FOUND'
    
    def test_student_information_completeness(self, client, app):
        """
        Test that student list includes all required student information.
        Validates Requirement: 4.4
        """
        with app.app_context():
            # Create teacher and course
            teacher = Teacher(name='Dr. Complete', email='complete@university.edu')
            db.session.add(teacher)
            db.session.flush()
            
            user = User(
                username='complete_teacher',
                email='complete@university.edu',
                role='teacher'
            )
            user.set_password('Password123')
            user.teacher_profile = teacher
            db.session.add(user)
            db.session.flush()
            
            category = CourseCategory(name='Test', description='Test')
            db.session.add(category)
            db.session.flush()
            
            course = Course(
                code='COMPLETE101',
                name='Complete Test',
                description='Test',
                credits=3,
                capacity=20,
                teacher_id=teacher.id,
                category_id=category.id
            )
            db.session.add(course)
            db.session.flush()
            course_id = course.id
            
            # Create student with complete information
            student = User(
                username='complete_student',
                email='complete.student@test.com',
                full_name='Complete Student Name',
                role='student'
            )
            student.set_password('Password123')
            db.session.add(student)
            db.session.flush()
            
            enrollment = Enrollment(
                user_id=student.id,
                course_id=course.id,
                status='enrolled'
            )
            db.session.add(enrollment)
            db.session.commit()
        
        # Login
        login_response = client.post('/api/auth/login', json={
            'username': 'complete_teacher',
            'password': 'Password123'
        })
        token = login_response.get_json()['access_token']
        
        # Get student list
        response = client.get(
            f'/api/teacher/courses/{course_id}/students',
            headers={'Authorization': f'Bearer {token}'}
        )
        
        assert response.status_code == 200
        data = response.get_json()
        
        # Verify student information completeness
        student_data = data['students'][0]
        
        # Required user fields
        assert 'id' in student_data
        assert 'username' in student_data
        assert student_data['username'] == 'complete_student'
        assert 'email' in student_data
        assert student_data['email'] == 'complete.student@test.com'
        assert 'full_name' in student_data
        assert student_data['full_name'] == 'Complete Student Name'
        
        # Required enrollment fields
        assert 'enrollment' in student_data
        assert 'status' in student_data['enrollment']
        assert student_data['enrollment']['status'] == 'enrolled'
        assert 'enrolled_at' in student_data['enrollment']
        assert student_data['enrollment']['enrolled_at'] is not None
