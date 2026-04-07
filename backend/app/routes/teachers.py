from flask import Blueprint, request, jsonify
from flask_jwt_extended import jwt_required
from app import db
from app.models.teacher import Teacher
from app.utils.decorators import admin_required

bp = Blueprint('teachers', __name__, url_prefix='/api/teachers')


@bp.route('', methods=['GET'])
def get_teachers():
    """Get all teachers"""
    try:
        # Get all teachers from database
        teachers = Teacher.query.all()
        
        # Convert to dictionary format with user info
        teachers_data = [teacher.to_dict(include_user=True) for teacher in teachers]
        
        return jsonify({
            'teachers': teachers_data,
            'count': len(teachers_data)
        }), 200
        
    except Exception as e:
        return jsonify({
            'error': {
                'code': 'INTERNAL_ERROR',
                'message': 'An error occurred while fetching teachers',
                'details': str(e)
            }
        }), 500


@bp.route('/<int:teacher_id>', methods=['GET'])
def get_teacher(teacher_id):
    """Get teacher by ID with courses"""
    try:
        # Get teacher from database
        teacher = Teacher.query.get(teacher_id)
        if not teacher:
            return jsonify({
                'error': {
                    'code': 'TEACHER_NOT_FOUND',
                    'message': 'Teacher not found'
                }
            }), 404
        
        # Return teacher with courses
        return jsonify({
            'teacher': teacher.to_dict(include_courses=True)
        }), 200
        
    except Exception as e:
        return jsonify({
            'error': {
                'code': 'INTERNAL_ERROR',
                'message': 'An error occurred while fetching teacher',
                'details': str(e)
            }
        }), 500


@bp.route('', methods=['POST'])
@admin_required
def create_teacher():
    """Create new teacher (admin only)"""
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
        name = data.get('name', '').strip()
        email = data.get('email', '').strip()
        phone = data.get('phone', '').strip() if data.get('phone') else None
        department = data.get('department', '').strip() if data.get('department') else None
        title = data.get('title', '').strip() if data.get('title') else None
        bio = data.get('bio', '').strip() if data.get('bio') else None
        
        # Validate required fields
        if not name:
            return jsonify({
                'error': {
                    'code': 'MISSING_FIELD',
                    'message': 'Name is required',
                    'details': {'field': 'name'}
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
        
        # Validate name format
        if not Teacher.validate_name(name):
            return jsonify({
                'error': {
                    'code': 'INVALID_NAME',
                    'message': 'Name must be 1-100 characters',
                    'details': {'field': 'name'}
                }
            }), 400
        
        # Validate email format
        if not Teacher.validate_email(email):
            return jsonify({
                'error': {
                    'code': 'INVALID_EMAIL',
                    'message': 'Invalid email format',
                    'details': {'field': 'email'}
                }
            }), 400
        
        # Check if email already exists
        existing_teacher = Teacher.query.filter_by(email=email).first()
        if existing_teacher:
            return jsonify({
                'error': {
                    'code': 'EMAIL_EXISTS',
                    'message': 'Email already exists',
                    'details': {'field': 'email'}
                }
            }), 409
        
        # Create new teacher
        new_teacher = Teacher(
            name=name,
            email=email,
            phone=phone,
            department=department,
            title=title,
            bio=bio
        )
        
        # Save to database
        db.session.add(new_teacher)
        db.session.commit()
        
        # Return success response
        return jsonify({
            'message': 'Teacher created successfully',
            'teacher': new_teacher.to_dict()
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
                'message': 'An error occurred while creating teacher',
                'details': str(e)
            }
        }), 500


@bp.route('/<int:teacher_id>', methods=['PUT'])
@admin_required
def update_teacher(teacher_id):
    """Update teacher (admin only)"""
    try:
        # Get teacher from database
        teacher = Teacher.query.get(teacher_id)
        if not teacher:
            return jsonify({
                'error': {
                    'code': 'TEACHER_NOT_FOUND',
                    'message': 'Teacher not found'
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
        
        # Update name if provided
        if 'name' in data:
            name = data['name'].strip()
            if name:
                # Validate name format
                if not Teacher.validate_name(name):
                    return jsonify({
                        'error': {
                            'code': 'INVALID_NAME',
                            'message': 'Name must be 1-100 characters',
                            'details': {'field': 'name'}
                        }
                    }), 400
                
                teacher.name = name
        
        # Update email if provided
        if 'email' in data:
            email = data['email'].strip()
            if email:
                # Validate email format
                if not Teacher.validate_email(email):
                    return jsonify({
                        'error': {
                            'code': 'INVALID_EMAIL',
                            'message': 'Invalid email format',
                            'details': {'field': 'email'}
                        }
                    }), 400
                
                # Check if email already exists (excluding current teacher)
                existing_teacher = Teacher.query.filter(
                    Teacher.email == email,
                    Teacher.id != teacher_id
                ).first()
                if existing_teacher:
                    return jsonify({
                        'error': {
                            'code': 'EMAIL_EXISTS',
                            'message': 'Email already exists',
                            'details': {'field': 'email'}
                        }
                    }), 409
                
                teacher.email = email
        
        # Update optional fields if provided
        if 'phone' in data:
            teacher.phone = data['phone'].strip() if data['phone'] else None
        
        if 'department' in data:
            teacher.department = data['department'].strip() if data['department'] else None
        
        if 'title' in data:
            teacher.title = data['title'].strip() if data['title'] else None
        
        if 'bio' in data:
            teacher.bio = data['bio'].strip() if data['bio'] else None
        
        # Save changes
        db.session.commit()
        
        return jsonify({
            'message': 'Teacher updated successfully',
            'teacher': teacher.to_dict()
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
                'message': 'An error occurred while updating teacher',
                'details': str(e)
            }
        }), 500


@bp.route('/<int:teacher_id>', methods=['DELETE'])
@admin_required
def delete_teacher(teacher_id):
    """Delete teacher (admin only)"""
    try:
        # Get teacher from database
        teacher = Teacher.query.get(teacher_id)
        if not teacher:
            return jsonify({
                'error': {
                    'code': 'TEACHER_NOT_FOUND',
                    'message': 'Teacher not found'
                }
            }), 404
        
        # Delete teacher
        db.session.delete(teacher)
        db.session.commit()
        
        return jsonify({
            'message': 'Teacher deleted successfully'
        }), 200
        
    except Exception as e:
        db.session.rollback()
        return jsonify({
            'error': {
                'code': 'INTERNAL_ERROR',
                'message': 'An error occurred while deleting teacher',
                'details': str(e)
            }
        }), 500


@bp.route('/<int:teacher_id>/link-user', methods=['POST'])
@admin_required
def link_user_to_teacher(teacher_id):
    """Link a user account to a teacher (admin only)"""
    try:
        # Get teacher from database
        teacher = Teacher.query.get(teacher_id)
        if not teacher:
            return jsonify({
                'error': {
                    'code': 'TEACHER_NOT_FOUND',
                    'message': 'Teacher not found'
                }
            }), 404
        
        # Check if teacher already has a linked user
        if teacher.user is not None:
            return jsonify({
                'error': {
                    'code': 'TEACHER_ALREADY_LINKED',
                    'message': 'Teacher already has a linked user account',
                    'details': {'user_id': teacher.user.id}
                }
            }), 409
        
        # Get request data
        data = request.get_json()
        
        if data is None:
            return jsonify({
                'error': {
                    'code': 'INVALID_REQUEST',
                    'message': 'Request body is required'
                }
            }), 400
        
        # Get user_id from request
        user_id = data.get('user_id')
        
        if not user_id:
            return jsonify({
                'error': {
                    'code': 'MISSING_FIELD',
                    'message': 'user_id is required',
                    'details': {'field': 'user_id'}
                }
            }), 400
        
        # Import User model
        from app.models.user import User
        
        # Get user from database
        user = User.query.get(user_id)
        if not user:
            return jsonify({
                'error': {
                    'code': 'USER_NOT_FOUND',
                    'message': 'User not found'
                }
            }), 404
        
        # Check if user already has a teacher profile
        if user.teacher_profile is not None:
            return jsonify({
                'error': {
                    'code': 'USER_ALREADY_LINKED',
                    'message': 'User already has a linked teacher profile',
                    'details': {'teacher_id': user.teacher_profile.id}
                }
            }), 409
        
        # Link user to teacher
        teacher.user_id = user_id
        user.role = 'teacher'
        
        # Save changes
        db.session.commit()
        
        return jsonify({
            'message': 'User linked to teacher successfully',
            'teacher': teacher.to_dict(include_user=True)
        }), 200
        
    except Exception as e:
        db.session.rollback()
        return jsonify({
            'error': {
                'code': 'INTERNAL_ERROR',
                'message': 'An error occurred while linking user to teacher',
                'details': str(e)
            }
        }), 500


@bp.route('/<int:teacher_id>/unlink-user', methods=['DELETE'])
@admin_required
def unlink_user_from_teacher(teacher_id):
    """Unlink a user account from a teacher (admin only)"""
    try:
        # Get teacher from database
        teacher = Teacher.query.get(teacher_id)
        if not teacher:
            return jsonify({
                'error': {
                    'code': 'TEACHER_NOT_FOUND',
                    'message': 'Teacher not found'
                }
            }), 404
        
        # Check if teacher has a linked user
        if teacher.user_id is None:
            return jsonify({
                'error': {
                    'code': 'NO_LINKED_USER',
                    'message': 'Teacher does not have a linked user account'
                }
            }), 400
        
        # Import User model
        from app.models.user import User
        
        # Get the linked user
        user = User.query.get(teacher.user_id)
        
        # Unlink user from teacher
        teacher.user_id = None
        
        # Change user role back to student if user exists
        if user:
            user.role = 'student'
        
        # Save changes
        db.session.commit()
        
        return jsonify({
            'message': 'User unlinked from teacher successfully',
            'teacher': teacher.to_dict()
        }), 200
        
    except Exception as e:
        db.session.rollback()
        return jsonify({
            'error': {
                'code': 'INTERNAL_ERROR',
                'message': 'An error occurred while unlinking user from teacher',
                'details': str(e)
            }
        }), 500
