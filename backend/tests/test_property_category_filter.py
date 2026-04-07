"""
Property-based tests for category filtering functionality.

Feature: online-course-selection, Property 14: 类别筛选准确性
对于任何课程类别，按该类别筛选课程应该只返回属于该类别的课程
Validates: Requirements 7.5
"""
import pytest
from hypothesis import given, strategies as st, assume
from app import db
from app.models.course import Course
from app.models.category import CourseCategory
import string


@pytest.mark.property
@given(
    category_name=st.text(
        alphabet=string.ascii_letters + string.digits + ' ',
        min_size=1,
        max_size=50
    ),
    num_courses_in_category=st.integers(min_value=1, max_value=5),
    num_courses_outside_category=st.integers(min_value=1, max_value=5)
)
def test_property_category_filter_accuracy(app, category_name, num_courses_in_category, num_courses_outside_category):
    """
    Feature: online-course-selection, Property 14: 类别筛选准确性
    
    Property: For any course category, filtering courses by that category
    should only return courses that belong to that category.
    
    Validates: Requirements 7.5
    """
    with app.app_context():
        # Filter out invalid inputs
        assume(len(category_name.strip()) > 0)
        
        try:
            # Create the target category
            target_category = CourseCategory(
                name=category_name.strip()[:100],
                description='Test category'
            )
            db.session.add(target_category)
            db.session.flush()
            
            target_category_id = target_category.id
            
            # Create another category for courses outside the target category
            other_category = CourseCategory(
                name=f"Other_{category_name.strip()[:90]}",
                description='Other category'
            )
            db.session.add(other_category)
            db.session.flush()
            
            other_category_id = other_category.id
            
            # Create courses in the target category
            courses_in_category_ids = []
            for i in range(num_courses_in_category):
                course = Course(
                    code=f"IN{target_category_id}_{i}",
                    name=f"Course in category {i}",
                    credits=3,
                    capacity=30,
                    category_id=target_category_id,
                    status='active'
                )
                db.session.add(course)
                db.session.flush()
                courses_in_category_ids.append(course.id)
            
            # Create courses outside the target category
            courses_outside_category_ids = []
            for i in range(num_courses_outside_category):
                course = Course(
                    code=f"OUT{other_category_id}_{i}",
                    name=f"Course outside category {i}",
                    credits=3,
                    capacity=30,
                    category_id=other_category_id,
                    status='active'
                )
                db.session.add(course)
                db.session.flush()
                courses_outside_category_ids.append(course.id)
            
            db.session.commit()
            
            # Query courses filtered by target category
            filtered_courses = Course.query.filter_by(category_id=target_category_id).all()
            
            # Verify the count matches
            assert len(filtered_courses) == num_courses_in_category, \
                f"Expected {num_courses_in_category} courses in category, got {len(filtered_courses)}"
            
            # Verify all returned courses belong to the target category
            for course in filtered_courses:
                assert course.category_id == target_category_id, \
                    f"Course {course.id} has category_id {course.category_id}, expected {target_category_id}"
                assert course.id in courses_in_category_ids, \
                    f"Course {course.id} should be in the target category"
            
            # Verify no courses from other category are included
            filtered_course_ids = [c.id for c in filtered_courses]
            for course_id in courses_outside_category_ids:
                assert course_id not in filtered_course_ids, \
                    f"Course {course_id} from other category should not be in filtered results"
            
        except Exception as e:
            db.session.rollback()
            # Re-raise to let hypothesis handle it
            raise


@pytest.mark.property
def test_category_filter_example(app):
    """
    Example test: Verify category filtering works with a specific example.
    
    This is a concrete example to complement the property test.
    """
    with app.app_context():
        try:
            # Create two categories
            cs_category = CourseCategory(name='Computer Science', description='CS courses')
            math_category = CourseCategory(name='Mathematics', description='Math courses')
            db.session.add(cs_category)
            db.session.add(math_category)
            db.session.flush()
            
            cs_category_id = cs_category.id
            math_category_id = math_category.id
            
            # Create CS courses
            cs101 = Course(code='CS101', name='Intro to CS', credits=3, capacity=30, 
                          category_id=cs_category_id, status='active')
            cs102 = Course(code='CS102', name='Data Structures', credits=3, capacity=30,
                          category_id=cs_category_id, status='active')
            
            # Create Math courses
            math101 = Course(code='MATH101', name='Calculus I', credits=4, capacity=40,
                            category_id=math_category_id, status='active')
            math102 = Course(code='MATH102', name='Linear Algebra', credits=4, capacity=40,
                            category_id=math_category_id, status='active')
            
            db.session.add_all([cs101, cs102, math101, math102])
            db.session.commit()
            
            # Filter by CS category
            cs_courses = Course.query.filter_by(category_id=cs_category_id).all()
            assert len(cs_courses) == 2
            assert all(c.category_id == cs_category_id for c in cs_courses)
            assert cs101 in cs_courses
            assert cs102 in cs_courses
            assert math101 not in cs_courses
            assert math102 not in cs_courses
            
            # Filter by Math category
            math_courses = Course.query.filter_by(category_id=math_category_id).all()
            assert len(math_courses) == 2
            assert all(c.category_id == math_category_id for c in math_courses)
            assert math101 in math_courses
            assert math102 in math_courses
            assert cs101 not in math_courses
            assert cs102 not in math_courses
            
        except Exception as e:
            db.session.rollback()
            raise


@pytest.mark.property
def test_category_filter_via_api(app, client):
    """
    Test category filtering through the API endpoint.
    """
    with app.app_context():
        try:
            # Create categories
            cs_category = CourseCategory(name='Computer Science')
            math_category = CourseCategory(name='Mathematics')
            db.session.add_all([cs_category, math_category])
            db.session.flush()
            
            # Create courses
            cs_course = Course(code='CS101', name='Intro to CS', credits=3, capacity=30,
                              category_id=cs_category.id, status='active')
            math_course = Course(code='MATH101', name='Calculus', credits=4, capacity=40,
                                category_id=math_category.id, status='active')
            db.session.add_all([cs_course, math_course])
            db.session.commit()
            
            # Test API filtering by CS category
            response = client.get(f'/api/courses?category_id={cs_category.id}')
            assert response.status_code == 200
            data = response.get_json()
            assert data['count'] == 1
            assert data['courses'][0]['code'] == 'CS101'
            assert data['courses'][0]['category_id'] == cs_category.id
            
            # Test API filtering by Math category
            response = client.get(f'/api/courses?category_id={math_category.id}')
            assert response.status_code == 200
            data = response.get_json()
            assert data['count'] == 1
            assert data['courses'][0]['code'] == 'MATH101'
            assert data['courses'][0]['category_id'] == math_category.id
            
        except Exception as e:
            db.session.rollback()
            raise
