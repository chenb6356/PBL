"""
认证路由模块

本模块提供用户认证相关的API端点，包括：
- 用户注册
- 用户登录
- Token刷新
- 用户资料获取
- 教师资料获取

所有端点都使用JSON格式进行数据交互，并返回统一的错误响应格式。
"""

from flask import Blueprint, request, jsonify  # 导入Flask核心组件：蓝图、请求对象、JSON响应
from flask_jwt_extended import create_access_token, create_refresh_token, jwt_required, get_jwt_identity  # 导入JWT相关函数：创建访问令牌、创建刷新令牌、JWT验证装饰器、获取用户身份
from app import db  # 导入数据库实例，用于数据库操作
from app.models.user import User  # 导入用户模型
from datetime import datetime  # 导入日期时间模块，用于记录登录时间
from sqlalchemy.exc import IntegrityError  # 导入SQLAlchemy完整性错误异常，用于处理数据库约束冲突

# 创建认证蓝图，所有路由前缀为 /api/auth
bp = Blueprint('auth', __name__, url_prefix='/api/auth')  # 定义蓝图对象，设置URL前缀


@bp.route('/register', methods=['POST'])
def register():
    """
    用户注册接口
    
    接收用户注册信息，验证数据有效性，创建新用户账户。
    
    请求方法: POST
    请求路径: /api/auth/register
    
    请求体 (JSON):
        {
            "username": "用户名（必填，3-50字符，仅字母数字下划线）",
            "email": "邮箱地址（必填，有效邮箱格式）",
            "password": "密码（必填，至少6字符）",
            "role": "角色（可选，默认student，可选值：student/admin）",
            "full_name": "真实姓名（可选）"
        }
    
    成功响应 (201):
        {
            "message": "User registered successfully",
            "user": {用户信息对象}
        }
    
    错误响应:
        - 400: 请求数据无效或格式错误
        - 409: 用户名或邮箱已存在
        - 500: 服务器内部错误
    
    流程:
        1. 获取并验证请求数据
        2. 验证必填字段
        3. 验证用户名、邮箱、密码格式
        4. 检查用户名和邮箱唯一性
        5. 创建用户对象并加密密码
        6. 保存到数据库
        7. 返回成功响应
    """
    try:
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
        
        # 提取并清理字段
        username = data.get('username', '').strip()
        email = data.get('email', '').strip()
        password = data.get('password', '')
        role = data.get('role', 'student')
        full_name = data.get('full_name', '').strip() if data.get('full_name') else None
        
        # 验证必填字段 - 用户名
        if not username:
            return jsonify({
                'error': {
                    'code': 'MISSING_FIELD',
                    'message': 'Username is required',
                    'details': {'field': 'username'}
                }
            }), 400
        
        # 验证必填字段 - 邮箱
        if not email:
            return jsonify({
                'error': {
                    'code': 'MISSING_FIELD',
                    'message': 'Email is required',
                    'details': {'field': 'email'}
                }
            }), 400
        
        # 验证必填字段 - 密码
        if not password:
            return jsonify({
                'error': {
                    'code': 'MISSING_FIELD',
                    'message': 'Password is required',
                    'details': {'field': 'password'}
                }
            }), 400
        
        # 验证用户名格式（3-50字符，仅字母数字下划线）
        if not User.validate_username(username):
            return jsonify({
                'error': {
                    'code': 'INVALID_USERNAME',
                    'message': 'Username must be 3-50 characters and contain only letters, numbers, and underscores',
                    'details': {'field': 'username'}
                }
            }), 400
        
        # 验证邮箱格式
        if not User.validate_email(email):
            return jsonify({
                'error': {
                    'code': 'INVALID_EMAIL',
                    'message': 'Invalid email format',
                    'details': {'field': 'email'}
                }
            }), 400
        
        # 验证密码长度（至少6字符）
        if len(password) < 6:
            return jsonify({
                'error': {
                    'code': 'INVALID_PASSWORD',
                    'message': 'Password must be at least 6 characters long',
                    'details': {'field': 'password'}
                }
            }), 400
        
        # 验证角色值（仅允许student或admin）
        if role not in ['student', 'admin']:
            return jsonify({
                'error': {
                    'code': 'INVALID_ROLE',
                    'message': 'Role must be either student or admin',
                    'details': {'field': 'role'}
                }
            }), 400
        
        # 检查用户名是否已存在
        existing_user = User.query.filter_by(username=username).first()
        if existing_user:
            return jsonify({
                'error': {
                    'code': 'USERNAME_EXISTS',
                    'message': 'Username already exists',
                    'details': {'field': 'username'}
                }
            }), 409
        
        # 检查邮箱是否已存在
        existing_email = User.query.filter_by(email=email).first()
        if existing_email:
            return jsonify({
                'error': {
                    'code': 'EMAIL_EXISTS',
                    'message': 'Email already exists',
                    'details': {'field': 'email'}
                }
            }), 409
        
        # 创建新用户对象
        new_user = User(
            username=username,
            email=email,
            role=role,
            full_name=full_name
        )
        # 使用bcrypt加密密码
        new_user.set_password(password)
        
        # 保存到数据库
        db.session.add(new_user)
        db.session.commit()
        
        # 返回成功响应
        return jsonify({
            'message': 'User registered successfully',
            'user': new_user.to_dict()
        }), 201
        
    except IntegrityError as e:
        # 数据库完整性错误（如唯一约束冲突）
        db.session.rollback()
        return jsonify({
            'error': {
                'code': 'DUPLICATE_ENTRY',
                'message': 'Username or email already exists',
                'details': str(e)
            }
        }), 409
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
                'message': 'An error occurred during registration',
                'details': str(e)
            }
        }), 500


@bp.route('/login', methods=['POST'])
def login():
    """
    用户登录接口
    
    验证用户凭据，生成JWT访问令牌和刷新令牌。
    
    请求方法: POST
    请求路径: /api/auth/login
    
    请求体 (JSON):
        {
            "username": "用户名（必填）",
            "password": "密码（必填）"
        }
    
    成功响应 (200):
        {
            "message": "Login successful",
            "access_token": "JWT访问令牌",
            "refresh_token": "JWT刷新令牌",
            "user": {用户信息对象},
            "teacher_profile": {教师信息对象（仅教师角色）}
        }
    
    错误响应:
        - 400: 缺少必填字段
        - 401: 用户名或密码错误
        - 500: 服务器内部错误
    
    流程:
        1. 获取用户名和密码
        2. 验证必填字段
        3. 查找用户
        4. 验证密码
        5. 更新最后登录时间
        6. 生成JWT令牌（包含角色信息）
        7. 返回令牌和用户信息
        8. 如果是教师，附加教师资料
    """
    try:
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
        
        # 提取登录凭据
        username = data.get('username', '').strip()
        password = data.get('password', '')
        
        # 验证必填字段 - 用户名
        if not username:
            return jsonify({
                'error': {
                    'code': 'MISSING_FIELD',
                    'message': 'Username is required',
                    'details': {'field': 'username'}
                }
            }), 400
        
        # 验证必填字段 - 密码
        if not password:
            return jsonify({
                'error': {
                    'code': 'MISSING_FIELD',
                    'message': 'Password is required',
                    'details': {'field': 'password'}
                }
            }), 400
        
        # 根据用户名查找用户
        user = User.query.filter_by(username=username).first()
        
        # 验证用户存在性和密码正确性
        if not user or not user.check_password(password):
            return jsonify({
                'error': {
                    'code': 'INVALID_CREDENTIALS',
                    'message': 'Invalid username or password'
                }
            }), 401
        
        # 更新最后登录时间
        user.last_login = datetime.utcnow()
        db.session.commit()
        
        # 生成JWT访问令牌（包含用户ID和角色信息）
        # 注意：identity必须是字符串类型
        access_token = create_access_token(
            identity=str(user.id),
            additional_claims={'role': user.role}
        )
        # 生成JWT刷新令牌
        refresh_token = create_refresh_token(identity=str(user.id))
        
        # 准备响应数据
        response_data = {
            'message': 'Login successful',
            'access_token': access_token,
            'refresh_token': refresh_token,
            'user': user.to_dict()
        }
        
        # 如果用户是教师角色，附加教师资料信息
        if user.role == 'teacher' and user.teacher_profile:
            response_data['teacher_profile'] = user.teacher_profile.to_dict()
        
        return jsonify(response_data), 200
        
    except Exception as e:
        # 发生错误时回滚数据库事务
        db.session.rollback()
        return jsonify({
            'error': {
                'code': 'INTERNAL_ERROR',
                'message': 'An error occurred during login',
                'details': str(e)
            }
        }), 500


@bp.route('/refresh', methods=['POST'])
@jwt_required(refresh=True)
def refresh():
    """
    Token刷新接口
    
    使用刷新令牌获取新的访问令牌。
    
    请求方法: POST
    请求路径: /api/auth/refresh
    请求头: Authorization: Bearer <refresh_token>
    
    成功响应 (200):
        {
            "access_token": "新的JWT访问令牌"
        }
    
    错误响应:
        - 401: 刷新令牌无效或过期
        - 404: 用户不存在
        - 500: 服务器内部错误
    
    流程:
        1. 从刷新令牌中获取用户ID
        2. 验证用户是否仍然存在
        3. 生成新的访问令牌
        4. 返回新令牌
    """
    try:
        # 从刷新令牌中获取当前用户ID（转换为整数）
        current_user_id = int(get_jwt_identity())
        
        # 验证用户是否仍然存在
        user = User.query.get(current_user_id)
        if not user:
            return jsonify({
                'error': {
                    'code': 'USER_NOT_FOUND',
                    'message': 'User not found'
                }
            }), 404
        
        # 生成新的访问令牌（identity必须是字符串）
        new_access_token = create_access_token(identity=str(current_user_id))
        
        return jsonify({
            'access_token': new_access_token
        }), 200
        
    except Exception as e:
        return jsonify({
            'error': {
                'code': 'INTERNAL_ERROR',
                'message': 'An error occurred during token refresh',
                'details': str(e)
            }
        }), 500


@bp.route('/profile', methods=['GET'])
@jwt_required()
def profile():
    """
    获取当前用户资料接口
    
    返回当前登录用户的基本信息。
    
    请求方法: GET
    请求路径: /api/auth/profile
    请求头: Authorization: Bearer <access_token>
    
    成功响应 (200):
        {
            "user": {用户信息对象}
        }
    
    错误响应:
        - 401: 访问令牌无效或过期
        - 404: 用户不存在
        - 500: 服务器内部错误
    
    流程:
        1. 从访问令牌中获取用户ID
        2. 从数据库查询用户信息
        3. 返回用户资料
    """
    try:
        # 从访问令牌中获取当前用户ID（转换为整数）
        current_user_id = int(get_jwt_identity())
        
        # 从数据库获取用户信息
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


@bp.route('/teacher-profile', methods=['GET'])
@jwt_required()
def teacher_profile():
    """
    获取教师完整资料接口
    
    返回当前登录教师的用户账户信息和教师详细信息。
    仅限教师角色访问。
    
    请求方法: GET
    请求路径: /api/auth/teacher-profile
    请求头: Authorization: Bearer <access_token>
    
    成功响应 (200):
        {
            "user": {用户信息对象},
            "teacher_profile": {教师信息对象}
        }
    
    错误响应:
        - 401: 访问令牌无效或过期
        - 403: 用户不是教师角色
        - 404: 用户或教师资料不存在
        - 500: 服务器内部错误
    
    流程:
        1. 从访问令牌中获取用户ID
        2. 查询用户信息
        3. 验证用户是否具有教师角色
        4. 验证教师资料是否存在
        5. 返回完整的教师信息
    """
    try:
        # 从访问令牌中获取当前用户ID（转换为整数）
        current_user_id = int(get_jwt_identity())
        
        # 从数据库获取用户信息
        user = User.query.get(current_user_id)
        if not user:
            return jsonify({
                'error': {
                    'code': 'USER_NOT_FOUND',
                    'message': 'User not found'
                }
            }), 404
        
        # 验证用户是否具有教师角色
        if user.role != 'teacher':
            return jsonify({
                'error': {
                    'code': 'TEACHER_ROLE_REQUIRED',
                    'message': 'User must have teacher role to access this endpoint'
                }
            }), 403
        
        # 验证教师资料是否存在
        if not user.teacher_profile:
            return jsonify({
                'error': {
                    'code': 'TEACHER_PROFILE_NOT_FOUND',
                    'message': 'Teacher profile not found for this user'
                }
            }), 404
        
        # 返回完整的教师信息
        return jsonify({
            'user': user.to_dict(),
            'teacher_profile': user.teacher_profile.to_dict()
        }), 200
        
    except Exception as e:
        return jsonify({
            'error': {
                'code': 'INTERNAL_ERROR',
                'message': 'An error occurred while fetching teacher profile',
                'details': str(e)
            }
        }), 500
