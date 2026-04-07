"""
选课管理路由模块

本模块提供选课管理相关的API端点，包括：
- 获取选课列表
- 获取我的选课
- 选课（创建选课记录）
- 退课（删除选课记录）

所有端点都需要用户认证，学生只能管理自己的选课记录。
"""

from flask import Blueprint, request, jsonify
from flask_jwt_extended import get_jwt_identity
from app import db
from app.models.enrollment import Enrollment
from app.models.course import Course
from app.models.user import User
from app.utils.decorators import jwt_required_custom, get_current_user

# 创建选课蓝图，所有路由前缀为 /api/enrollments
bp = Blueprint('enrollments', __name__, url_prefix='/api/enrollments')


@bp.route('', methods=['GET'])
@jwt_required_custom
def get_enrollments():
    """
    获取选课列表接口
    
    根据用户角色返回不同的选课列表：
    - 管理员：返回所有选课记录
    - 普通用户：返回自己的选课记录
    
    请求方法: GET
    请求路径: /api/enrollments
    请求头: Authorization: Bearer <access_token>
    
    成功响应 (200):
        {
            "enrollments": [选课记录数组（包含课程详情）],
            "count": 选课记录总数
        }
    
    错误响应:
        - 401: 未认证或Token无效
        - 404: 用户不存在
        - 500: 服务器内部错误
    
    流程:
        1. 获取当前用户
        2. 验证用户是否存在
        3. 根据角色查询选课记录
        4. 返回选课列表（包含课程详情）
    """
    try:
        # 获取当前用户
        current_user = get_current_user()
        if not current_user:
            return jsonify({
                'error': {
                    'code': 'USER_NOT_FOUND',
                    'message': 'User not found'
                }
            }), 404
        
        # 根据用户角色查询选课记录
        # 管理员可以查看所有选课记录，普通用户只能查看自己的
        if current_user.role == 'admin':
            enrollments = Enrollment.query.all()
        else:
            enrollments = Enrollment.query.filter_by(user_id=current_user.id).all()
        
        # 转换为字典格式，包含课程详情
        enrollments_data = [enrollment.to_dict(include_course=True) for enrollment in enrollments]
        
        return jsonify({
            'enrollments': enrollments_data,
            'count': len(enrollments_data)
        }), 200
        
    except Exception as e:
        return jsonify({
            'error': {
                'code': 'INTERNAL_ERROR',
                'message': 'An error occurred while fetching enrollments',
                'details': str(e)
            }
        }), 500


@bp.route('/my', methods=['GET'])
@jwt_required_custom
def get_my_enrollments():
    """
    获取我的选课列表接口
    
    返回当前登录用户的所有选课记录。
    
    请求方法: GET
    请求路径: /api/enrollments/my
    请求头: Authorization: Bearer <access_token>
    
    成功响应 (200):
        {
            "enrollments": [选课记录数组（包含课程详情）],
            "count": 选课记录总数
        }
    
    错误响应:
        - 401: 未认证或Token无效
        - 500: 服务器内部错误
    
    流程:
        1. 从Token中获取用户ID
        2. 验证用户ID格式
        3. 查询用户的所有选课记录
        4. 返回选课列表（包含课程详情）
    """
    try:
        # 从Token中获取当前用户ID
        current_user_id = get_jwt_identity()
        
        # 确保用户ID是整数类型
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
        
        # 查询用户的所有选课记录（包含课程详情）
        enrollments = Enrollment.query.filter_by(user_id=current_user_id).all()
        
        # 转换为字典格式，包含课程详情
        enrollments_data = [enrollment.to_dict(include_course=True) for enrollment in enrollments]
        
        return jsonify({
            'enrollments': enrollments_data,
            'count': len(enrollments_data)
        }), 200
        
    except Exception as e:
        return jsonify({
            'error': {
                'code': 'INTERNAL_ERROR',
                'message': 'An error occurred while fetching enrollments',
                'details': str(e)
            }
        }), 500


@bp.route('', methods=['POST'])
@jwt_required_custom
def create_enrollment():
    """
    选课接口（创建选课记录）
    
    学生选择课程，创建选课记录。
    
    请求方法: POST
    请求路径: /api/enrollments
    请求头: Authorization: Bearer <access_token>
    
    请求体 (JSON):
        {
            "course_id": 课程ID（必填）
        }
    
    成功响应 (201):
        {
            "message": "Successfully enrolled in course",
            "enrollment": {选课记录对象（包含课程详情）}
        }
    
    错误响应:
        - 400: 请求数据无效、课程已满或课程未激活
        - 401: 未认证或Token无效
        - 404: 课程不存在
        - 409: 已经选过该课程
        - 500: 服务器内部错误
    
    验证规则:
        1. 课程必须存在
        2. 课程必须是激活状态
        3. 不能重复选课
        4. 课程不能已满
    
    流程:
        1. 从Token中获取用户ID
        2. 验证请求数据
        3. 验证课程存在性和状态
        4. 检查是否重复选课
        5. 检查课程容量
        6. 创建选课记录
        7. 保存到数据库
        8. 返回成功响应
    """
    try:
        # 从Token中获取当前用户ID
        current_user_id = get_jwt_identity()
        
        # 确保用户ID是整数类型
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
        
        # 获取请求数据
        data = request.get_json()
        
        # 验证请求体是否存在
        if not data:
            return jsonify({
                'error': {
                    'code': 'INVALID_REQUEST',
                    'message': 'Request body is required'
                }
            }), 400
        
        # 提取课程ID
        course_id = data.get('course_id')
        
        # 验证必填字段
        if course_id is None:
            return jsonify({
                'error': {
                    'code': 'MISSING_FIELD',
                    'message': 'Course ID is required',
                    'details': {'field': 'course_id'}
                }
            }), 400
        
        # 验证课程是否存在
        course = Course.query.get(course_id)
        if not course:
            return jsonify({
                'error': {
                    'code': 'COURSE_NOT_FOUND',
                    'message': 'Course not found'
                }
            }), 404
        
        # 检查课程是否激活
        if course.status != 'active':
            return jsonify({
                'error': {
                    'code': 'COURSE_INACTIVE',
                    'message': 'Cannot enroll in inactive course'
                }
            }), 400
        
        # 检查是否重复选课
        if Enrollment.check_duplicate(current_user_id, course_id):
            return jsonify({
                'error': {
                    'code': 'DUPLICATE_ENROLLMENT',
                    'message': 'You are already enrolled in this course'
                }
            }), 409
        
        # 检查课程是否已满
        if course.is_full():
            return jsonify({
                'error': {
                    'code': 'COURSE_FULL',
                    'message': 'Course is at full capacity'
                }
            }), 400
        
        # 创建新的选课记录
        new_enrollment = Enrollment(
            user_id=current_user_id,
            course_id=course_id,
            status='enrolled'
        )
        
        # 保存到数据库
        db.session.add(new_enrollment)
        db.session.commit()
        
        # 返回成功响应（包含课程详情）
        return jsonify({
            'message': 'Successfully enrolled in course',
            'enrollment': new_enrollment.to_dict(include_course=True)
        }), 201
        
    except ValueError as e:
        # 数据验证错误
        db.session.rollback()
        return jsonify({
            'error': {
                'code': 'VALIDATION_ERROR',
                'message': str(e)
            }
        }), 400
    except Exception as e:
        # 其他未预期的错误
        db.session.rollback()
        return jsonify({
            'error': {
                'code': 'INTERNAL_ERROR',
                'message': 'An error occurred while creating enrollment',
                'details': str(e)
            }
        }), 500


@bp.route('/<int:enrollment_id>', methods=['DELETE'])
@jwt_required_custom
def delete_enrollment(enrollment_id):
    """
    退课接口（删除选课记录）
    
    学生退选课程，删除选课记录。
    学生只能退自己的课，管理员可以退任何课。
    
    请求方法: DELETE
    请求路径: /api/enrollments/<enrollment_id>
    请求头: Authorization: Bearer <access_token>
    
    路径参数:
        enrollment_id (int): 选课记录ID
    
    成功响应 (200):
        {
            "message": "Successfully dropped course"
        }
    
    错误响应:
        - 401: 未认证或Token无效
        - 403: 无权限（只能退自己的课）
        - 404: 选课记录或用户不存在
        - 500: 服务器内部错误
    
    权限规则:
        - 学生只能退自己的课
        - 管理员可以退任何课
    
    流程:
        1. 从Token中获取用户ID
        2. 验证用户ID格式
        3. 查询选课记录
        4. 验证选课记录是否存在
        5. 获取当前用户信息
        6. 检查权限（是否是本人或管理员）
        7. 删除选课记录
        8. 提交到数据库
        9. 返回成功响应
    """
    try:
        # 从Token中获取当前用户ID
        current_user_id = get_jwt_identity()
        
        # 确保用户ID是整数类型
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
        
        # 根据ID查询选课记录
        enrollment = Enrollment.query.get(enrollment_id)
        if not enrollment:
            return jsonify({
                'error': {
                    'code': 'ENROLLMENT_NOT_FOUND',
                    'message': 'Enrollment not found'
                }
            }), 404
        
        # 获取当前用户信息
        current_user = User.query.get(current_user_id)
        if not current_user:
            return jsonify({
                'error': {
                    'code': 'USER_NOT_FOUND',
                    'message': 'User not found'
                }
            }), 404
        
        # 检查权限：用户只能退自己的课，管理员可以退任何课
        if enrollment.user_id != current_user_id and current_user.role != 'admin':
            return jsonify({
                'error': {
                    'code': 'PERMISSION_DENIED',
                    'message': 'You can only drop your own courses'
                }
            }), 403
        
        # 删除选课记录
        db.session.delete(enrollment)
        db.session.commit()
        
        return jsonify({
            'message': 'Successfully dropped course'
        }), 200
        
    except Exception as e:
        # 发生错误时回滚数据库事务
        db.session.rollback()
        return jsonify({
            'error': {
                'code': 'INTERNAL_ERROR',
                'message': 'An error occurred while deleting enrollment',
                'details': str(e)
            }
        }), 500
