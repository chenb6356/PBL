"""
Integration tests for teacher course management functionality.
Tests the complete course management workflow including listing, details,
and updates with proper permission validation.

Validates Requirements: 3.1, 3.2, 5.1, 5.2
"""
import pytest
from app import db
from app.models.user import User
from app.models.teacher import Teacher
from app.models.course import Course
from app.models.category import CourseCategory
from app.models.enrollment import Enrollment


class TestCourseManagementIntegration:
    """Integration tests for teacher course management workflow"""
    
    def test_complete_course_management_workflow(self, client, app):
        """
        Test complete course management workflow from teacher creation to course updates.
        Validates Requirements: 3.1, 3.2, 5.1, 5.2
        """
        with app.app_context():
            # Step 1: Create teacher with user account
            teacher = Teacher(
                name='Dr. Course Manager',
                email='course.manager@university.edu',
                department='Computer Science'
            )
            db.session.add(teacher)
            db.session.flush()
            
            user = User(
                username='course_manager',
                email='course.manager@university.edu',
                role='teacher'
            )
            user.set_password('Password123')
            user.teacher_profile = teacher
            db.session.add(user)
            db.session.flush()
            
            # Step 2: Create category
            category = CourseCategory(
                name='Computer Science',
                description='CS courses'
            )
            db.session.add(category)
            db.session.flush()
            
            # Step 3: Create courses for the teacher
            course1 = Course(
                code='CS101',
                name='Introduction to Programming',
                description='Basic programming',
                credits=3,
                capacity=30,
                teacher_id=teacher.id,
                category_id=category.id,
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
                teacher_id=teacher.id,
                category_id=category.id,
                schedule='Tue/Thu 14:00-15:30',
                location='Room 202',
                status='active'
            )
            db.session.add_all([course1, course2])
            db.session.commit()
            
            course1_id = course1.id
            course2_id = course2.id
        
        # Step 4: Login as teacher
        login_response = client.post('/api/auth/login', json={
            'username': 'course_manager',
            'password': 'Password123'
        })
        
        assert login_response.status_code == 200
        token = login_response.get_json()['access_token']
        headers = {'Authorization': f'Bearer {token}'}
        
        # Step 5: Get course list (Requirement 3.1)
        list_response = client.get('/api/teacher/courses', headers=headers)
        
        assert list_response.status_code == 200
        list_data = list_response.get_json()
        assert list_data['count'] == 2
        assert len(list_data['courses']) == 2
        
        course_codes = [c['code'] for c in list_data['courses']]
        assert 'CS101' in course_codes
        assert 'CS201' in course_codes
        
        # Step 6: Get course details (Requirement 3.2)
        detail_response = client.get(
            f'/api/teacher/courses/{course1_id}',
            headers=headers
        )
        
        assert detail_response.status_code == 200
        detail_data = detail_response.get_json()
        assert detail_data['course']['code'] == 'CS101'
        assert detail_data['course']['name'] == 'Introduction to Programming'
        assert detail_data['course']['schedule'] == 'Mon/Wed 10:00-11:30'
        assert detail_data['course']['location'] == 'Room 101'
        
        # Step 7: Update course information (Requirement 5.1, 5.2)
        update_response = client.put(
            f'/api/teacher/courses/{course1_id}',
            json={
                'description': 'Updated: Comprehensive programming course',
                'schedule': 'Mon/Wed/Fri 09:00-10:00',
                'location': 'Lab 305',
                'capacity': 35
            },
            headers=headers
        )
        
        assert update_response.status_code == 200
        update_data = update_response.get_json()
        assert update_data['message'] == 'Course updated successfully'
        assert update_data['course']['description'] == 'Updated: Comprehensive programming course'
        assert update_data['course']['schedule'] == 'Mon/Wed/Fri 09:00-10:00'
        assert update_data['course']['location'] == 'Lab 305'
        assert update_data['course']['capacity'] == 35
        
        # Step 8: Verify updates persisted
        verify_response = client.get(
            f'/api/teacher/courses/{course1_id}',
            headers=headers
        )
        
        assert verify_response.status_code == 200
        verify_data = verify_response.get_json()
        assert verify_data['course']['description'] == 'Updated: Comprehensive programming course'
        assert verify_data['course']['schedule'] == 'Mon/Wed/Fri 09:00-10:00'
    
    def test_course_list_with_statistics(self, client, app):
        """
        Test that course list includes enrollment statistics.
        Validates Requirement: 3.1
        """
        with app.app_context():
            # Create teacher and courses
            teacher = Teacher(
                name='Dr. Stats Teacher',
                email='stats@university.edu'
            )
            db.session.add(teacher)
            db.session.flush()
            
            user = User(
                username='stats_teacher',
                email='stats@university.edu',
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
                code='TEST101',
                name='Test Course',
                description='Test',
                credits=3,
                capacity=20,
                teacher_id=teacher.id,
                category_id=category.id
            )
            db.session.add(course)
            db.session.flush()
            
            # Create students and enroll them
            for i in range(5):
                student = User(
                    username=f'student_stats_{i}',
                    email=f'student_stats_{i}@test.com',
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
        
        # Login and get course list
        login_response = client.post('/api/auth/login', json={
            'username': 'stats_teacher',
            'password': 'Password123'
        })
        token = login_response.get_json()['access_token']
        
        response = client.get(
            '/api/teacher/courses',
            headers={'Authorization': f'Bearer {token}'}
        )
        
        assert response.status_code == 200
        data = response.get_json()
        
        # Verify statistics are included
        course_data = data['courses'][0]
        assert 'enrolled_count' in course_data
        assert course_data['enrolled_count'] == 5
        assert 'capacity_utilization' in course_data
        assert course_data['capacity_utilization'] == 25.0  # 5/20 * 100
        assert 'is_full' in course_data
        assert course_data['is_full'] is False
    
    def test_course_detail_with_enrollment_info(self, client, app):
        """
        Test that course details include enrollment information.
        Validates Requirement: 3.2
        """
        with app.app_context():
            # Setup teacher and course
            teacher = Teacher(name='Dr. Detail', email='detail@university.edu')
            db.session.add(teacher)
            db.session.flush()
            
            user = User(
                username='detail_teacher',
                email='detail@university.edu',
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
                code='DETAIL101',
                name='Detail Course',
                description='Test course',
                credits=3,
                capacity=10,
                teacher_id=teacher.id,
                category_id=category.id
            )
            db.session.add(course)
            db.session.flush()
            course_id = course.id
            
            # Enroll 3 students
            for i in range(3):
                student = User(
                    username=f'student_detail_{i}',
                    email=f'student_detail_{i}@test.com',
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
        
        # Login and get course details
        login_response = client.post('/api/auth/login', json={
            'username': 'detail_teacher',
            'password': 'Password123'
        })
        token = login_response.get_json()['access_token']
        
        response = client.get(
            f'/api/teacher/courses/{course_id}',
            headers={'Authorization': f'Bearer {token}'}
        )
        
        assert response.status_code == 200
        data = response.get_json()
        
        # Verify enrollment info is included
        assert data['course']['enrolled_count'] == 3
        assert data['course']['capacity_utilization'] == 30.0
        assert data['course']['is_full'] is False
    
    def test_update_course_capacity_validation(self, client, app):
        """
        Test that course capacity cannot be set below enrollment count.
        Validates Requirement: 5.4
        """
        with app.app_context():
            # Setup teacher and course
            teacher = Teacher(name='Dr. Capacity', email='capacity@university.edu')
            db.session.add(teacher)
            db.session.flush()
            
            user = User(
                username='capacity_teacher',
                email='capacity@university.edu',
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
                code='CAP101',
                name='Capacity Test',
                description='Test',
                credits=3,
                capacity=20,
                teacher_id=teacher.id,
                category_id=category.id
            )
            db.session.add(course)
            db.session.flush()
            course_id = course.id
            
            # Enroll 10 students
            for i in range(10):
                student = User(
                    username=f'student_cap_{i}',
                    email=f'student_cap_{i}@test.com',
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
            'username': 'capacity_teacher',
            'password': 'Password123'
        })
        token = login_response.get_json()['access_token']
        
        # Try to set capacity below enrollment count
        response = client.put(
            f'/api/teacher/courses/{course_id}',
            json={'capacity': 5},  # Less than 10 enrolled
            headers={'Authorization': f'Bearer {token}'}
        )
        
        assert response.status_code == 409
        data = response.get_json()
        assert data['error']['code'] == 'CAPACITY_BELOW_ENROLLMENT'
        assert '10' in data['error']['message']
        
        # Verify capacity can be set to equal enrollment count
        response2 = client.put(
            f'/api/teacher/courses/{course_id}',
            json={'capacity': 10},
            headers={'Authorization': f'Bearer {token}'}
        )
        
        assert response2.status_code == 200
        
        # Verify capacity can be set above enrollment count
        response3 = client.put(
            f'/api/teacher/courses/{course_id}',
            json={'capacity': 15},
            headers={'Authorization': f'Bearer {token}'}
        )
        
        assert response3.status_code == 200
    
    def test_permission_validation_other_teacher_course(self, client, app):
        """
        Test that teacher cannot access or modify other teacher's courses.
        Validates Requirements: 5.3, 8.1, 8.2
        """
        with app.app_context():
            # Create two teachers
            teacher1 = Teacher(name='Dr. Teacher One', email='teacher1@university.edu')
            teacher2 = Teacher(name='Dr. Teacher Two', email='teacher2@university.edu')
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
            db.session.commit()
            course_id = course.id
        
        # Login as teacher1
        login_response = client.post('/api/auth/login', json={
            'username': 'teacher_one',
            'password': 'Password123'
        })
        token = login_response.get_json()['access_token']
        headers = {'Authorization': f'Bearer {token}'}
        
        # Try to get details of teacher2's course
        detail_response = client.get(
            f'/api/teacher/courses/{course_id}',
            headers=headers
        )
        
        assert detail_response.status_code == 403
        assert detail_response.get_json()['error']['code'] == 'COURSE_OWNERSHIP_REQUIRED'
        
        # Try to update teacher2's course
        update_response = client.put(
            f'/api/teacher/courses/{course_id}',
            json={'description': 'Trying to update'},
            headers=headers
        )
        
        assert update_response.status_code == 403
        assert update_response.get_json()['error']['code'] == 'COURSE_OWNERSHIP_REQUIRED'
    
    def test_student_cannot_access_teacher_endpoints(self, client, app):
        """
        Test that student users cannot access teacher course management endpoints.
        Validates Requirement: 2.5
        """
        with app.app_context():
            # Create student
            student = User(
                username='student_perm',
                email='student_perm@test.com',
                role='student'
            )
            student.set_password('Password123')
            db.session.add(student)
            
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
            db.session.commit()
            course_id = course.id
        
        # Login as student
        login_response = client.post('/api/auth/login', json={
            'username': 'student_perm',
            'password': 'Password123'
        })
        token = login_response.get_json()['access_token']
        headers = {'Authorization': f'Bearer {token}'}
        
        # Try to access course list
        list_response = client.get('/api/teacher/courses', headers=headers)
        assert list_response.status_code == 403
        assert list_response.get_json()['error']['code'] == 'TEACHER_REQUIRED'
        
        # Try to access course details
        detail_response = client.get(
            f'/api/teacher/courses/{course_id}',
            headers=headers
        )
        assert detail_response.status_code == 403
        assert detail_response.get_json()['error']['code'] == 'TEACHER_REQUIRED'
        
        # Try to update course
        update_response = client.put(
            f'/api/teacher/courses/{course_id}',
            json={'description': 'Trying to update'},
            headers=headers
        )
        assert update_response.status_code == 403
        assert update_response.get_json()['error']['code'] == 'TEACHER_REQUIRED'
    
    def test_course_status_update(self, client, app):
        """
        Test updating course status between active and inactive.
        Validates Requirement: 5.5
        """
        with app.app_context():
            # Setup teacher and course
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
                category_id=category.id,
                status='active'
            )
            db.session.add(course)
            db.session.commit()
            course_id = course.id
        
        # Login
        login_response = client.post('/api/auth/login', json={
            'username': 'status_teacher',
            'password': 'Password123'
        })
        token = login_response.get_json()['access_token']
        headers = {'Authorization': f'Bearer {token}'}
        
        # Update status to inactive
        response1 = client.put(
            f'/api/teacher/courses/{course_id}',
            json={'status': 'inactive'},
            headers=headers
        )
        
        assert response1.status_code == 200
        assert response1.get_json()['course']['status'] == 'inactive'
        
        # Update status back to active
        response2 = client.put(
            f'/api/teacher/courses/{course_id}',
            json={'status': 'active'},
            headers=headers
        )
        
        assert response2.status_code == 200
        assert response2.get_json()['course']['status'] == 'active'
    
    def test_empty_course_list(self, client, app):
        """
        Test that teacher with no courses gets empty list.
        Validates Requirement: 3.3
        """
        with app.app_context():
            # Create teacher with no courses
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
            db.session.commit()
        
        # Login
        login_response = client.post('/api/auth/login', json={
            'username': 'empty_teacher',
            'password': 'Password123'
        })
        token = login_response.get_json()['access_token']
        
        # Get course list
        response = client.get(
            '/api/teacher/courses',
            headers={'Authorization': f'Bearer {token}'}
        )
        
        assert response.status_code == 200
        data = response.get_json()
        assert data['count'] == 0
        assert len(data['courses']) == 0
