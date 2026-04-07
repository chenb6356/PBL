import pytest
from hypothesis import settings, HealthCheck
from app import create_app, db
from app.config import TestingConfig
from app.models.user import User


# 配置 Hypothesis 以抑制 function-scoped fixture 健康检查
settings.register_profile(
    "default",
    suppress_health_check=[HealthCheck.function_scoped_fixture],
    max_examples=100,
    deadline=None
)
settings.load_profile("default")


@pytest.fixture(scope="function")
def app():
    """Create application for testing"""
    app = create_app(TestingConfig)
    
    with app.app_context():
        # Drop all tables first to ensure clean state
        db.drop_all()
        # Create all tables
        db.create_all()
        yield app
        # Clean up after test
        db.session.remove()
        db.drop_all()


@pytest.fixture(scope="function")
def client(app):
    """Create test client"""
    return app.test_client()


@pytest.fixture(scope="function")
def runner(app):
    """Create test CLI runner"""
    return app.test_cli_runner()


@pytest.fixture(scope="function")
def auth_headers(client):
    """Create authentication headers for testing"""
    # Create admin user
    admin = User(username='admin', email='admin@test.com', role='admin')
    admin.set_password('admin123')
    db.session.add(admin)
    
    # Create student user
    student = User(username='student', email='student@test.com', role='student')
    student.set_password('student123')
    db.session.add(student)
    
    db.session.commit()
    
    # Login as admin
    admin_response = client.post('/api/auth/login', json={
        'username': 'admin',
        'password': 'admin123'
    })
    admin_token = admin_response.json['access_token']
    
    # Login as student
    student_response = client.post('/api/auth/login', json={
        'username': 'student',
        'password': 'student123'
    })
    student_token = student_response.json['access_token']
    
    return {
        'admin': {'Authorization': f'Bearer {admin_token}'},
        'student': {'Authorization': f'Bearer {student_token}'}
    }
