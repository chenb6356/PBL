"""
Authentication and authorization decorators for route protection.
"""
from functools import wraps
from flask import jsonify
from flask_jwt_extended import verify_jwt_in_request, get_jwt_identity
from app.models.user import User
from app.models.course import Course


def jwt_required_custom(fn):
    """
    Custom JWT verification decorator that provides consistent error responses.
    
    This decorator verifies that a valid JWT token is present in the request.
    """
    @wraps(fn)
    def wrapper(*args, **kwargs):
        try:
            verify_jwt_in_request()
            return fn(*args, **kwargs)
        except Exception as e:
            return jsonify({
                'error': {
                    'code': 'UNAUTHORIZED',
                    'message': 'Valid authentication token is required',
                    'details': str(e)
                }
            }), 401
    return wrapper


def admin_required(fn):
    """
    Decorator to require admin role for accessing an endpoint.
    
    This decorator must be used after @jwt_required() or @jwt_required_custom.
    It verifies that the authenticated user has admin role.
    """
    @wraps(fn)
    def wrapper(*args, **kwargs):
        try:
            # Verify JWT is present
            verify_jwt_in_request()
            
            # Get current user identity
            current_user_id = get_jwt_identity()
            
            # Ensure current_user_id is an integer
            if isinstance(current_user_id, str):
                try:
                    current_user_id = int(current_user_id)
                except (ValueError, TypeError):
                    return jsonify({
                        'error': {
                            'code': 'INVALID_TOKEN',
                            'message': 'Invalid user identity in token'
                        }
                    }), 401
            
            # Get user from database
            user = User.query.get(current_user_id)
            
            if not user:
                return jsonify({
                    'error': {
                        'code': 'USER_NOT_FOUND',
                        'message': 'User not found'
                    }
                }), 404
            
            # Check if user is admin
            if user.role != 'admin':
                return jsonify({
                    'error': {
                        'code': 'ADMIN_REQUIRED',
                        'message': 'Admin privileges required'
                    }
                }), 403
            
            return fn(*args, **kwargs)
            
        except Exception as e:
            # Check if it's a JWT error (missing or invalid token)
            error_msg = str(e).lower()
            if 'authorization' in error_msg or 'token' in error_msg or 'jwt' in error_msg:
                return jsonify({
                    'error': {
                        'code': 'UNAUTHORIZED',
                        'message': 'Valid authentication token is required'
                    }
                }), 401
            
            # Other errors
            return jsonify({
                'error': {
                    'code': 'AUTHORIZATION_ERROR',
                    'message': 'Authorization check failed',
                    'details': str(e)
                }
            }), 500
    
    return wrapper


def get_current_user():
    """
    Helper function to get the current authenticated user.
    
    Returns:
        User: The current authenticated user object
        None: If user not found or not authenticated
    """
    try:
        current_user_id = get_jwt_identity()
        if current_user_id:
            # Convert to int if it's a string
            if isinstance(current_user_id, str):
                current_user_id = int(current_user_id)
            return User.query.get(current_user_id)
        return None
    except:
        return None


def teacher_required(fn):
    """
    Decorator to require teacher role for accessing an endpoint.
    
    This decorator verifies that the authenticated user has teacher role.
    It should be used on endpoints that are only accessible to teachers.
    """
    @wraps(fn)
    def wrapper(*args, **kwargs):
        try:
            # Verify JWT is present
            verify_jwt_in_request()
            
            # Get current user identity
            current_user_id = get_jwt_identity()
            
            # Ensure current_user_id is an integer
            if isinstance(current_user_id, str):
                try:
                    current_user_id = int(current_user_id)
                except (ValueError, TypeError):
                    return jsonify({
                        'error': {
                            'code': 'INVALID_TOKEN',
                            'message': 'Invalid user identity in token'
                        }
                    }), 401
            
            # Get user from database
            user = User.query.get(current_user_id)
            
            if not user:
                return jsonify({
                    'error': {
                        'code': 'USER_NOT_FOUND',
                        'message': 'User not found'
                    }
                }), 404
            
            # Check if user is teacher
            if user.role != 'teacher':
                return jsonify({
                    'error': {
                        'code': 'TEACHER_REQUIRED',
                        'message': 'Teacher role required'
                    }
                }), 403
            
            return fn(*args, **kwargs)
            
        except Exception as e:
            # Check if it's a JWT error (missing or invalid token)
            error_msg = str(e).lower()
            if 'authorization' in error_msg or 'token' in error_msg or 'jwt' in error_msg:
                return jsonify({
                    'error': {
                        'code': 'UNAUTHORIZED',
                        'message': 'Valid authentication token is required'
                    }
                }), 401
            
            # Other errors
            return jsonify({
                'error': {
                    'code': 'AUTHORIZATION_ERROR',
                    'message': 'Authorization check failed',
                    'details': str(e)
                }
            }), 500
    
    return wrapper



def course_owner_required(fn):
    """
    Decorator to require course ownership for accessing an endpoint.
    
    This decorator verifies that:
    1. The user is authenticated and has teacher role
    2. The course exists
    3. The course belongs to the teacher
    
    The course_id must be passed as a parameter to the decorated function.
    """
    @wraps(fn)
    def wrapper(course_id, *args, **kwargs):
        try:
            # Verify JWT is present
            verify_jwt_in_request()
            
            # Get current user identity
            current_user_id = get_jwt_identity()
            
            # Ensure current_user_id is an integer
            if isinstance(current_user_id, str):
                try:
                    current_user_id = int(current_user_id)
                except (ValueError, TypeError):
                    return jsonify({
                        'error': {
                            'code': 'INVALID_TOKEN',
                            'message': 'Invalid user identity in token'
                        }
                    }), 401
            
            # Get user from database
            user = User.query.get(current_user_id)
            
            if not user:
                return jsonify({
                    'error': {
                        'code': 'USER_NOT_FOUND',
                        'message': 'User not found'
                    }
                }), 404
            
            # Check if user is teacher
            if user.role != 'teacher':
                return jsonify({
                    'error': {
                        'code': 'TEACHER_REQUIRED',
                        'message': 'Teacher role required'
                    }
                }), 403
            
            # Check if user has teacher profile
            if not user.teacher_profile:
                return jsonify({
                    'error': {
                        'code': 'TEACHER_PROFILE_NOT_FOUND',
                        'message': 'Teacher profile not found'
                    }
                }), 404
            
            # Get course from database
            course = Course.query.get(course_id)
            
            if not course:
                return jsonify({
                    'error': {
                        'code': 'COURSE_NOT_FOUND',
                        'message': 'Course not found'
                    }
                }), 404
            
            # Check if course belongs to this teacher
            if course.teacher_id != user.teacher_profile.id:
                return jsonify({
                    'error': {
                        'code': 'COURSE_OWNERSHIP_REQUIRED',
                        'message': 'You can only access your own courses'
                    }
                }), 403
            
            return fn(course_id, *args, **kwargs)
            
        except Exception as e:
            # Check if it's a JWT error (missing or invalid token)
            error_msg = str(e).lower()
            if 'authorization' in error_msg or 'token' in error_msg or 'jwt' in error_msg:
                return jsonify({
                    'error': {
                        'code': 'UNAUTHORIZED',
                        'message': 'Valid authentication token is required'
                    }
                }), 401
            
            # Other errors
            return jsonify({
                'error': {
                    'code': 'AUTHORIZATION_ERROR',
                    'message': 'Authorization check failed',
                    'details': str(e)
                }
            }), 500
    
    return wrapper
