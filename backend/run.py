import os
from app import create_app, db
from app.config import config

# Get environment from environment variable, default to development
env = os.getenv('FLASK_ENV', 'development')
app = create_app(config[env])


@app.shell_context_processor
def make_shell_context():
    """Make database and models available in Flask shell"""
    from app.models import User, Course, Enrollment, Teacher, CourseCategory
    return {
        'db': db,
        'User': User,
        'Course': Course,
        'Enrollment': Enrollment,
        'Teacher': Teacher,
        'CourseCategory': CourseCategory
    }


if __name__ == '__main__':
    app.run(host='0.0.0.0', port=5000, debug=True)
