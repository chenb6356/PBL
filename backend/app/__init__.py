from flask import Flask
from flask_sqlalchemy import SQLAlchemy
from flask_jwt_extended import JWTManager
from flask_cors import CORS
from flask_migrate import Migrate
from .config import Config

db = SQLAlchemy()
jwt = JWTManager()
migrate = Migrate()


def create_app(config_class=Config):
    app = Flask(__name__)
    app.config.from_object(config_class)

    # Initialize extensions
    db.init_app(app)
    jwt.init_app(app)
    migrate.init_app(app, db)
    
    # Configure CORS
    CORS(app, resources={
        r"/api/*": {
            "origins": app.config['CORS_ORIGINS'],
            "methods": ["GET", "POST", "PUT", "DELETE"],
            "allow_headers": ["Content-Type", "Authorization"]
        }
    })

    # Register blueprints
    from .routes import auth, users, courses, enrollments, teachers, categories, teacher_courses
    app.register_blueprint(auth.bp)
    app.register_blueprint(users.bp)
    app.register_blueprint(courses.bp)
    app.register_blueprint(enrollments.bp)
    app.register_blueprint(teachers.bp)
    app.register_blueprint(categories.bp)
    app.register_blueprint(teacher_courses.bp)

    # Error handlers
    from .routes import error_handlers
    error_handlers.register_error_handlers(app)
    
    # Transaction management
    @app.teardown_appcontext
    def shutdown_session(exception=None):
        """Remove database session at the end of request"""
        if exception:
            db.session.rollback()
        db.session.remove()

    return app
