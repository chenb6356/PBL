"""
课程管理路由模块

本模块提供课程管理相关的API端点，包括：
- 获取课程列表（支持分类筛选）
- 获取单个课程详情
- 创建课程（仅管理员）
- 更新课程（仅管理员）
- 删除课程（仅管理员）

所有管理操作需要管理员权限，查询操作对所有用户开放。
"""

from flask import Blueprint, request, jsonify
from flask_jwt_extended import jwt_required
from app import db
from app.models.course import Course
from app.models.category import CourseCategory
from app.models.teacher import Teacher
from app.utils.decorators import admin_required

# 创建课程蓝图，所有路由前缀为 /api/courses
bp = Blueprint('courses', __name__, url_prefix='/api/courses')


@bp.route('', methods=['GET'])
def get_courses():
    """
    获取课程列表接口
    
    返回所有课程列表，支持按分类筛选。
    所有用户均可访问（无需认证）。
    
    请求方法: GET
    请求路径: /api/courses
    
    查询参数:
        category_id (int, 可选): 课程分类ID，用于筛选特定分类的课程
    
    成功响应 (200):
        {
            "courses": [课程对象数组],
            "count": 课程总数
        }
    
    错误响应:
        - 500: 服务器内部错误
    
    流程:
        1. 获取查询参数（分类ID）
        2. 构建查询条件
        3. 如果提供分类ID，按分类筛选
        4. 获取所有符合条件的课程
        5. 转换为字典格式并返回
    """
    try:
        # 获取查询参数 - 分类ID（可选）
        category_id = request.args.get('category_id', type=int)
        
        # 构建查询
        query = Course.query
        
        # 如果提供了分类ID，按分类筛选
        if category_id:
            query = query.filter_by(category_id=category_id)
        
        # 获取所有符合条件的课程
        courses = query.all()
        
        # 转换为字典格式
        courses_data = [course.to_dict() for course in courses]
        
        return jsonify({
            'courses': courses_data,
            'count': len(courses_data)
        }), 200
        
    except Exception as e:
        return jsonify({
            'error': {
                'code': 'INTERNAL_ERROR',
                'message': 'An error occurred while fetching courses',
                'details': str(e)
            }
        }), 500


@bp.route('/<int:course_id>', methods=['GET'])
def get_course(course_id):
    """
    获取单个课程详情接口
    
    根据课程ID获取课程详细信息，包括选课学生列表。
    所有用户均可访问（无需认证）。
    
    请求方法: GET
    请求路径: /api/courses/<course_id>
    
    路径参数:
        course_id (int): 课程ID
    
    成功响应 (200):
        {
            "course": {
                课程信息对象（包含选课学生列表）
            }
        }
    
    错误响应:
        - 404: 课程不存在
        - 500: 服务器内部错误
    
    流程:
        1. 根据ID查询课程
        2. 验证课程是否存在
        3. 返回课程详情（包含选课信息）
    """
    try:
        # 根据ID查询课程
        course = Course.query.get(course_id)
        if not course:
            return jsonify({
                'error': {
                    'code': 'COURSE_NOT_FOUND',
                    'message': 'Course not found'
                }
            }), 404
        
        # 返回课程详情（包含选课学生列表）
        return jsonify({
            'course': course.to_dict(include_enrollments=True)
        }), 200
        
    except Exception as e:
        return jsonify({
            'error': {
                'code': 'INTERNAL_ERROR',
                'message': 'An error occurred while fetching course',
                'details': str(e)
            }
        }), 500


@bp.route('', methods=['POST'])
@admin_required
def create_course():
    """
    创建课程接口
    
    创建新的课程记录。仅限管理员访问。
    
    请求方法: POST
    请求路径: /api/courses
    请求头: Authorization: Bearer <access_token>（需要管理员权限）
    
    请求体 (JSON):
        {
            "code": "课程代码（必填，1-20字符，唯一）",
            "name": "课程名称（必填，1-200字符）",
            "description": "课程描述（可选）",
            "credits": 学分（必填，正整数）,
            "capacity": 容量（必填，正整数）,
            "category_id": 分类ID（可选）,
            "teacher_id": 教师ID（可选）,
            "schedule": "上课时间（可选）",
            "location": "上课地点（可选）",
            "status": "状态（可选，默认active，可选值：active/inactive）"
        }
    
    成功响应 (201):
        {
            "message": "Course created successfully",
            "course": {课程信息对象}
        }
    
    错误响应:
        - 400: 请求数据无效或格式错误
        - 404: 分类或教师不存在
        - 409: 课程代码已存在
        - 500: 服务器内部错误
    
    流程:
        1. 获取并验证请求数据
        2. 验证必填字段
        3. 验证字段格式（代码、名称、学分、容量）
        4. 检查课程代码唯一性
        5. 验证分类和教师是否存在（如果提供）
        6. 创建课程对象
        7. 保存到数据库
        8. 返回成功响应
    """
    try:
        # 获取请求数据
        data = request.get_json()
        
        if not data:
            return jsonify({
                'error': {
                    'code': 'INVALID_REQUEST',
                    'message': 'Request body is required'
                }
            }), 400
        
        # Extract fields
        code = data.get('code', '').strip()
        name = data.get('name', '').strip()
        description = data.get('description', '').strip() if data.get('description') else None
        credits = data.get('credits')
        capacity = data.get('capacity')
        category_id = data.get('category_id')
        teacher_id = data.get('teacher_id')
        schedule = data.get('schedule', '').strip() if data.get('schedule') else None
        location = data.get('location', '').strip() if data.get('location') else None
        status = data.get('status', 'active')
        
        # Validate required fields
        if not code:
            return jsonify({
                'error': {
                    'code': 'MISSING_FIELD',
                    'message': 'Course code is required',
                    'details': {'field': 'code'}
                }
            }), 400
        
        if not name:
            return jsonify({
                'error': {
                    'code': 'MISSING_FIELD',
                    'message': 'Course name is required',
                    'details': {'field': 'name'}
                }
            }), 400
        
        if credits is None:
            return jsonify({
                'error': {
                    'code': 'MISSING_FIELD',
                    'message': 'Credits is required',
                    'details': {'field': 'credits'}
                }
            }), 400
        
        if capacity is None:
            return jsonify({
                'error': {
                    'code': 'MISSING_FIELD',
                    'message': 'Capacity is required',
                    'details': {'field': 'capacity'}
                }
            }), 400
        
        # Validate code format
        if not Course.validate_code(code):
            return jsonify({
                'error': {
                    'code': 'INVALID_CODE',
                    'message': 'Course code must be 1-20 characters',
                    'details': {'field': 'code'}
                }
            }), 400
        
        # Validate name format
        if not Course.validate_name(name):
            return jsonify({
                'error': {
                    'code': 'INVALID_NAME',
                    'message': 'Course name must be 1-200 characters',
                    'details': {'field': 'name'}
                }
            }), 400
        
        # Validate credits
        if not Course.validate_credits(credits):
            return jsonify({
                'error': {
                    'code': 'INVALID_CREDITS',
                    'message': 'Credits must be a positive integer',
                    'details': {'field': 'credits'}
                }
            }), 400
        
        # Validate capacity
        if not Course.validate_capacity(capacity):
            return jsonify({
                'error': {
                    'code': 'INVALID_CAPACITY',
                    'message': 'Capacity must be a positive integer',
                    'details': {'field': 'capacity'}
                }
            }), 400
        
        # Check if code already exists
        existing_course = Course.query.filter_by(code=code).first()
        if existing_course:
            return jsonify({
                'error': {
                    'code': 'CODE_EXISTS',
                    'message': 'Course code already exists',
                    'details': {'field': 'code'}
                }
            }), 409
        
        # Validate category_id if provided
        if category_id:
            category = CourseCategory.query.get(category_id)
            if not category:
                return jsonify({
                    'error': {
                        'code': 'CATEGORY_NOT_FOUND',
                        'message': 'Category not found',
                        'details': {'field': 'category_id'}
                    }
                }), 404
        
        # Validate teacher_id if provided
        if teacher_id:
            teacher = Teacher.query.get(teacher_id)
            if not teacher:
                return jsonify({
                    'error': {
                        'code': 'TEACHER_NOT_FOUND',
                        'message': 'Teacher not found',
                        'details': {'field': 'teacher_id'}
                    }
                }), 404
        
        # Validate status
        if status not in ['active', 'inactive']:
            return jsonify({
                'error': {
                    'code': 'INVALID_STATUS',
                    'message': 'Status must be either "active" or "inactive"',
                    'details': {'field': 'status'}
                }
            }), 400
        
        # Create new course
        new_course = Course(
            code=code,
            name=name,
            description=description,
            credits=credits,
            capacity=capacity,
            category_id=category_id,
            teacher_id=teacher_id,
            schedule=schedule,
            location=location,
            status=status
        )
        
        # Save to database
        db.session.add(new_course)
        db.session.commit()
        
        # Return success response
        return jsonify({
            'message': 'Course created successfully',
            'course': new_course.to_dict()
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
                'message': 'An error occurred while creating course',
                'details': str(e)
            }
        }), 500


@bp.route('/<int:course_id>', methods=['PUT'])
@admin_required
def update_course(course_id):
    """Update course (admin only)"""
    try:
        # Get course from database
        course = Course.query.get(course_id)
        if not course:
            return jsonify({
                'error': {
                    'code': 'COURSE_NOT_FOUND',
                    'message': 'Course not found'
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
        
        # Update code if provided
        if 'code' in data:
            code = data['code'].strip()
            if code:
                # Validate code format
                if not Course.validate_code(code):
                    return jsonify({
                        'error': {
                            'code': 'INVALID_CODE',
                            'message': 'Course code must be 1-20 characters',
                            'details': {'field': 'code'}
                        }
                    }), 400
                
                # Check if code already exists (excluding current course)
                existing_course = Course.query.filter(
                    Course.code == code,
                    Course.id != course_id
                ).first()
                if existing_course:
                    return jsonify({
                        'error': {
                            'code': 'CODE_EXISTS',
                            'message': 'Course code already exists',
                            'details': {'field': 'code'}
                        }
                    }), 409
                
                course.code = code
        
        # Update name if provided
        if 'name' in data:
            name = data['name'].strip()
            if name:
                # Validate name format
                if not Course.validate_name(name):
                    return jsonify({
                        'error': {
                            'code': 'INVALID_NAME',
                            'message': 'Course name must be 1-200 characters',
                            'details': {'field': 'name'}
                        }
                    }), 400
                
                course.name = name
        
        # Update credits if provided
        if 'credits' in data:
            credits = data['credits']
            if credits is not None:
                # Validate credits
                if not Course.validate_credits(credits):
                    return jsonify({
                        'error': {
                            'code': 'INVALID_CREDITS',
                            'message': 'Credits must be a positive integer',
                            'details': {'field': 'credits'}
                        }
                    }), 400
                
                course.credits = credits
        
        # Update capacity if provided
        if 'capacity' in data:
            capacity = data['capacity']
            if capacity is not None:
                # Validate capacity
                if not Course.validate_capacity(capacity):
                    return jsonify({
                        'error': {
                            'code': 'INVALID_CAPACITY',
                            'message': 'Capacity must be a positive integer',
                            'details': {'field': 'capacity'}
                        }
                    }), 400
                
                course.capacity = capacity
        
        # Update category_id if provided
        if 'category_id' in data:
            category_id = data['category_id']
            if category_id:
                category = CourseCategory.query.get(category_id)
                if not category:
                    return jsonify({
                        'error': {
                            'code': 'CATEGORY_NOT_FOUND',
                            'message': 'Category not found',
                            'details': {'field': 'category_id'}
                        }
                    }), 404
            course.category_id = category_id
        
        # Update teacher_id if provided
        if 'teacher_id' in data:
            teacher_id = data['teacher_id']
            if teacher_id:
                teacher = Teacher.query.get(teacher_id)
                if not teacher:
                    return jsonify({
                        'error': {
                            'code': 'TEACHER_NOT_FOUND',
                            'message': 'Teacher not found',
                            'details': {'field': 'teacher_id'}
                        }
                    }), 404
            course.teacher_id = teacher_id
        
        # Update optional fields if provided
        if 'description' in data:
            course.description = data['description'].strip() if data['description'] else None
        
        if 'schedule' in data:
            course.schedule = data['schedule'].strip() if data['schedule'] else None
        
        if 'location' in data:
            course.location = data['location'].strip() if data['location'] else None
        
        if 'status' in data:
            status = data['status']
            if status not in ['active', 'inactive']:
                return jsonify({
                    'error': {
                        'code': 'INVALID_STATUS',
                        'message': 'Status must be either "active" or "inactive"',
                        'details': {'field': 'status'}
                    }
                }), 400
            course.status = status
        
        # Save changes
        db.session.commit()
        
        return jsonify({
            'message': 'Course updated successfully',
            'course': course.to_dict()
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
                'message': 'An error occurred while updating course',
                'details': str(e)
            }
        }), 500


@bp.route('/<int:course_id>', methods=['DELETE'])
@admin_required
def delete_course(course_id):
    """Delete course (admin only) - cascades to enrollments"""
    try:
        # Get course from database
        course = Course.query.get(course_id)
        if not course:
            return jsonify({
                'error': {
                    'code': 'COURSE_NOT_FOUND',
                    'message': 'Course not found'
                }
            }), 404
        
        # Delete course (enrollments will be cascaded automatically)
        db.session.delete(course)
        db.session.commit()
        
        return jsonify({
            'message': 'Course deleted successfully'
        }), 200
        
    except Exception as e:
        db.session.rollback()
        return jsonify({
            'error': {
                'code': 'INTERNAL_ERROR',
                'message': 'An error occurred while deleting course',
                'details': str(e)
            }
        }), 500
