from flask import Blueprint, request, jsonify
from flask_jwt_extended import jwt_required, get_jwt_identity
from app import db
from app.models.user import User
from app.utils.decorators import admin_required

bp = Blueprint('users', __name__, url_prefix='/api/users')


@bp.route('', methods=['GET'])
@admin_required
def get_users():
    """Get all users (admin only)"""
    try:
        # Get all users from database
        users = User.query.all()
        
        # Convert to dictionary format
        users_data = [user.to_dict() for user in users]
        
        return jsonify({
            'users': users_data,
            'count': len(users_data)
        }), 200
        
    except Exception as e:
        return jsonify({
            'error': {
                'code': 'INTERNAL_ERROR',
                'message': 'An error occurred while fetching users',
                'details': str(e)
            }
        }), 500


@bp.route('/<int:user_id>', methods=['GET'])
@jwt_required()
def get_user(user_id):
    """Get user by ID"""
    try:
        # Get user from database
        user = User.query.get(user_id)
        if not user:
            return jsonify({
                'error': {
                    'code': 'USER_NOT_FOUND',
                    'message': 'User not found'
                }
            }), 404
        
        return jsonify({
            'user': user.to_dict()
        }), 200
        
    except Exception as e:
        return jsonify({
            'error': {
                'code': 'INTERNAL_ERROR',
                'message': 'An error occurred while fetching user',
                'details': str(e)
            }
        }), 500


@bp.route('', methods=['POST'])
@admin_required
def create_user():
    """Create new user (admin only)"""
    try:
        # Get request data
        data = request.get_json()
        
        if not data:
            return jsonify({
                'error': {
                    'code': 'INVALID_REQUEST',
                    'message': 'Request body is required'
                }
            }), 400
        
        # Extract fields
        username = data.get('username', '').strip()
        email = data.get('email', '').strip()
        password = data.get('password', '')
        role = data.get('role', 'student')
        full_name = data.get('full_name', '').strip() if data.get('full_name') else None
        
        # Validate required fields
        if not username:
            return jsonify({
                'error': {
                    'code': 'MISSING_FIELD',
                    'message': 'Username is required',
                    'details': {'field': 'username'}
                }
            }), 400
        
        if not email:
            return jsonify({
                'error': {
                    'code': 'MISSING_FIELD',
                    'message': 'Email is required',
                    'details': {'field': 'email'}
                }
            }), 400
        
        if not password:
            return jsonify({
                'error': {
                    'code': 'MISSING_FIELD',
                    'message': 'Password is required',
                    'details': {'field': 'password'}
                }
            }), 400
        
        # Validate username format
        if not User.validate_username(username):
            return jsonify({
                'error': {
                    'code': 'INVALID_USERNAME',
                    'message': 'Username must be 3-50 characters and contain only letters, numbers, and underscores',
                    'details': {'field': 'username'}
                }
            }), 400
        
        # Validate email format
        if not User.validate_email(email):
            return jsonify({
                'error': {
                    'code': 'INVALID_EMAIL',
                    'message': 'Invalid email format',
                    'details': {'field': 'email'}
                }
            }), 400
        
        # Validate password length
        if len(password) < 6:
            return jsonify({
                'error': {
                    'code': 'INVALID_PASSWORD',
                    'message': 'Password must be at least 6 characters long',
                    'details': {'field': 'password'}
                }
            }), 400
        
        # Validate role
        if role not in ['student', 'admin']:
            return jsonify({
                'error': {
                    'code': 'INVALID_ROLE',
                    'message': 'Role must be either student or admin',
                    'details': {'field': 'role'}
                }
            }), 400
        
        # Check if username already exists
        existing_user = User.query.filter_by(username=username).first()
        if existing_user:
            return jsonify({
                'error': {
                    'code': 'USERNAME_EXISTS',
                    'message': 'Username already exists',
                    'details': {'field': 'username'}
                }
            }), 409
        
        # Check if email already exists
        existing_email = User.query.filter_by(email=email).first()
        if existing_email:
            return jsonify({
                'error': {
                    'code': 'EMAIL_EXISTS',
                    'message': 'Email already exists',
                    'details': {'field': 'email'}
                }
            }), 409
        
        # Create new user
        new_user = User(
            username=username,
            email=email,
            role=role,
            full_name=full_name
        )
        new_user.set_password(password)
        
        # Save to database
        db.session.add(new_user)
        db.session.commit()
        
        # Return success response
        return jsonify({
            'message': 'User created successfully',
            'user': new_user.to_dict()
        }), 201
        
    except ValueError as e:
        db.session.rollback()
        return jsonify({
            'error': {
                'code': 'VALIDATION_ERROR',
                'message': str(e)
            }
        }), 400
    except Exception as e:
        db.session.rollback()
        return jsonify({
            'error': {
                'code': 'INTERNAL_ERROR',
                'message': 'An error occurred while creating user',
                'details': str(e)
            }
        }), 500


@bp.route('/<int:user_id>', methods=['PUT'])
@admin_required
def update_user(user_id):
    """Update user (admin only)"""
    try:
        # Get user from database
        user = User.query.get(user_id)
        if not user:
            return jsonify({
                'error': {
                    'code': 'USER_NOT_FOUND',
                    'message': 'User not found'
                }
            }), 404
        
        # Get request data
        data = request.get_json()
        
        if not data:
            return jsonify({
                'error': {
                    'code': 'INVALID_REQUEST',
                    'message': 'Request body is required'
                }
            }), 400
        
        # Update username if provided
        if 'username' in data:
            username = data['username'].strip()
            if username:
                # Validate username format
                if not User.validate_username(username):
                    return jsonify({
                        'error': {
                            'code': 'INVALID_USERNAME',
                            'message': 'Username must be 3-50 characters and contain only letters, numbers, and underscores',
                            'details': {'field': 'username'}
                        }
                    }), 400
                
                # Check if username already exists (excluding current user)
                existing_user = User.query.filter(User.username == username, User.id != user_id).first()
                if existing_user:
                    return jsonify({
                        'error': {
                            'code': 'USERNAME_EXISTS',
                            'message': 'Username already exists',
                            'details': {'field': 'username'}
                        }
                    }), 409
                
                user.username = username
        
        # Update email if provided
        if 'email' in data:
            email = data['email'].strip()
            if email:
                # Validate email format
                if not User.validate_email(email):
                    return jsonify({
                        'error': {
                            'code': 'INVALID_EMAIL',
                            'message': 'Invalid email format',
                            'details': {'field': 'email'}
                        }
                    }), 400
                
                # Check if email already exists (excluding current user)
                existing_email = User.query.filter(User.email == email, User.id != user_id).first()
                if existing_email:
                    return jsonify({
                        'error': {
                            'code': 'EMAIL_EXISTS',
                            'message': 'Email already exists',
                            'details': {'field': 'email'}
                        }
                    }), 409
                
                user.email = email
        
        # Update password if provided
        if 'password' in data:
            password = data['password']
            if password:
                if len(password) < 6:
                    return jsonify({
                        'error': {
                            'code': 'INVALID_PASSWORD',
                            'message': 'Password must be at least 6 characters long',
                            'details': {'field': 'password'}
                        }
                    }), 400
                user.set_password(password)
        
        # Update role if provided
        if 'role' in data:
            role = data['role']
            if role not in ['student', 'admin']:
                return jsonify({
                    'error': {
                        'code': 'INVALID_ROLE',
                        'message': 'Role must be either student or admin',
                        'details': {'field': 'role'}
                    }
                }), 400
            user.role = role
        
        # Update full_name if provided
        if 'full_name' in data:
            user.full_name = data['full_name'].strip() if data['full_name'] else None
        
        # Save changes
        db.session.commit()
        
        return jsonify({
            'message': 'User updated successfully',
            'user': user.to_dict()
        }), 200
        
    except ValueError as e:
        db.session.rollback()
        return jsonify({
            'error': {
                'code': 'VALIDATION_ERROR',
                'message': str(e)
            }
        }), 400
    except Exception as e:
        db.session.rollback()
        return jsonify({
            'error': {
                'code': 'INTERNAL_ERROR',
                'message': 'An error occurred while updating user',
                'details': str(e)
            }
        }), 500


@bp.route('/<int:user_id>', methods=['DELETE'])
@admin_required
def delete_user(user_id):
    """Delete user (admin only)"""
    try:
        # Get user from database
        user = User.query.get(user_id)
        if not user:
            return jsonify({
                'error': {
                    'code': 'USER_NOT_FOUND',
                    'message': 'User not found'
                }
            }), 404
        
        # Delete user (cascade will handle related enrollments)
        db.session.delete(user)
        db.session.commit()
        
        return jsonify({
            'message': 'User deleted successfully'
        }), 200
        
    except Exception as e:
        db.session.rollback()
        return jsonify({
            'error': {
                'code': 'INTERNAL_ERROR',
                'message': 'An error occurred while deleting user',
                'details': str(e)
            }
        }), 500


@bp.route('/me', methods=['GET'])
@jwt_required()
def get_my_profile():
    """Get current user's personal information (Requirement 8.1)"""
    try:
        # Get current user identity from access token (convert to int)
        current_user_id = int(get_jwt_identity())
        
        # Get user from database
        user = User.query.get(current_user_id)
        if not user:
            return jsonify({
                'error': {
                    'code': 'USER_NOT_FOUND',
                    'message': 'User not found'
                }
            }), 404
        
        return jsonify({
            'user': user.to_dict()
        }), 200
        
    except Exception as e:
        return jsonify({
            'error': {
                'code': 'INTERNAL_ERROR',
                'message': 'An error occurred while fetching profile',
                'details': str(e)
            }
        }), 500


@bp.route('/me', methods=['PUT'])
@jwt_required()
def update_my_profile():
    """Update current user's personal information (Requirements 8.2, 8.3)"""
    try:
        # Get current user identity from access token (convert to int)
        current_user_id = int(get_jwt_identity())
        
        # Get user from database
        user = User.query.get(current_user_id)
        if not user:
            return jsonify({
                'error': {
                    'code': 'USER_NOT_FOUND',
                    'message': 'User not found'
                }
            }), 404
        
        # Get request data
        data = request.get_json()
        
        if not data:
            return jsonify({
                'error': {
                    'code': 'INVALID_REQUEST',
                    'message': 'Request body is required'
                }
            }), 400
        
        # Update username if provided
        if 'username' in data:
            username = data['username'].strip()
            if username:
                # Validate username format
                if not User.validate_username(username):
                    return jsonify({
                        'error': {
                            'code': 'INVALID_USERNAME',
                            'message': 'Username must be 3-50 characters and contain only letters, numbers, and underscores',
                            'details': {'field': 'username'}
                        }
                    }), 400
                
                # Check if username already exists (excluding current user)
                existing_user = User.query.filter(User.username == username, User.id != current_user_id).first()
                if existing_user:
                    return jsonify({
                        'error': {
                            'code': 'USERNAME_EXISTS',
                            'message': 'Username already exists',
                            'details': {'field': 'username'}
                        }
                    }), 409
                
                user.username = username
        
        # Update email if provided
        if 'email' in data:
            email = data['email'].strip()
            if email:
                # Validate email format
                if not User.validate_email(email):
                    return jsonify({
                        'error': {
                            'code': 'INVALID_EMAIL',
                            'message': 'Invalid email format',
                            'details': {'field': 'email'}
                        }
                    }), 400
                
                # Check if email already exists (excluding current user)
                existing_email = User.query.filter(User.email == email, User.id != current_user_id).first()
                if existing_email:
                    return jsonify({
                        'error': {
                            'code': 'EMAIL_EXISTS',
                            'message': 'Email already exists',
                            'details': {'field': 'email'}
                        }
                    }), 409
                
                user.email = email
        
        # Update full_name if provided
        if 'full_name' in data:
            user.full_name = data['full_name'].strip() if data['full_name'] else None
        
        # Users cannot update their own role or password through this endpoint
        # Role changes require admin privileges
        # Password changes use a separate endpoint with old password verification
        
        # Save changes
        db.session.commit()
        
        return jsonify({
            'message': 'Profile updated successfully',
            'user': user.to_dict()
        }), 200
        
    except ValueError as e:
        db.session.rollback()
        return jsonify({
            'error': {
                'code': 'VALIDATION_ERROR',
                'message': str(e)
            }
        }), 400
    except Exception as e:
        db.session.rollback()
        return jsonify({
            'error': {
                'code': 'INTERNAL_ERROR',
                'message': 'An error occurred while updating profile',
                'details': str(e)
            }
        }), 500


@bp.route('/me/password', methods=['PUT'])
@jwt_required()
def update_my_password():
    """Update current user's password (Requirement 8.4)"""
    try:
        # Get current user identity from access token (convert to int)
        current_user_id = int(get_jwt_identity())
        
        # Get user from database
        user = User.query.get(current_user_id)
        if not user:
            return jsonify({
                'error': {
                    'code': 'USER_NOT_FOUND',
                    'message': 'User not found'
                }
            }), 404
        
        # Get request data
        data = request.get_json()
        
        if not data:
            return jsonify({
                'error': {
                    'code': 'INVALID_REQUEST',
                    'message': 'Request body is required'
                }
            }), 400
        
        # Extract passwords
        old_password = data.get('old_password', '')
        new_password = data.get('new_password', '')
        
        # Validate required fields
        if not old_password:
            return jsonify({
                'error': {
                    'code': 'MISSING_FIELD',
                    'message': 'Old password is required',
                    'details': {'field': 'old_password'}
                }
            }), 400
        
        if not new_password:
            return jsonify({
                'error': {
                    'code': 'MISSING_FIELD',
                    'message': 'New password is required',
                    'details': {'field': 'new_password'}
                }
            }), 400
        
        # Verify old password
        if not user.check_password(old_password):
            return jsonify({
                'error': {
                    'code': 'INVALID_PASSWORD',
                    'message': 'Old password is incorrect',
                    'details': {'field': 'old_password'}
                }
            }), 401
        
        # Validate new password length
        if len(new_password) < 6:
            return jsonify({
                'error': {
                    'code': 'INVALID_PASSWORD',
                    'message': 'New password must be at least 6 characters long',
                    'details': {'field': 'new_password'}
                }
            }), 400
        
        # Set new password (will be encrypted)
        user.set_password(new_password)
        
        # Save changes
        db.session.commit()
        
        return jsonify({
            'message': 'Password updated successfully'
        }), 200
        
    except ValueError as e:
        db.session.rollback()
        return jsonify({
            'error': {
                'code': 'VALIDATION_ERROR',
                'message': str(e)
            }
        }), 400
    except Exception as e:
        db.session.rollback()
        return jsonify({
            'error': {
                'code': 'INTERNAL_ERROR',
                'message': 'An error occurred while updating password',
                'details': str(e)
            }
        }), 500
