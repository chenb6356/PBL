"""
教师课程管理路由模块

本模块提供教师管理自己课程的API端点，包括：
- 获取教师的所有课程列表
- 获取单个课程详情
- 更新课程信息
- 获取课程学生列表
- 获取教师资料
- 获取课程统计信息
- 获取教师整体统计信息
- 更新教师资料

所有端点都需要教师角色权限，部分端点还需要验证课程所有权。
"""

from flask import Blueprint, request, jsonify  # 导入Flask核心组件：蓝图、请求对象、JSON响应
from flask_jwt_extended import get_jwt_identity  # 导入JWT身份验证函数，用于获取当前登录用户ID
from app import db  # 导入数据库实例，用于数据库操作
from app.models.user import User  # 导入用户模型
from app.models.teacher import Teacher  # 导入教师模型
from app.models.course import Course  # 导入课程模型
from app.models.enrollment import Enrollment  # 导入选课记录模型
from app.utils.decorators import teacher_required, course_owner_required  # 导入装饰器：教师权限验证、课程所有权验证

# 创建教师课程蓝图，所有路由前缀为 /api/teacher
bp = Blueprint('teacher_courses', __name__, url_prefix='/api/teacher')  # 定义蓝图对象，设置URL前缀


@bp.route('/courses', methods=['GET'])  # 定义路由：GET /api/teacher/courses
@teacher_required  # 应用装饰器：要求教师角色权限
def get_my_courses():  # 定义函数：获取教师的所有课程列表
    """获取教师的所有课程列表（包含统计信息）"""
    try:  # 开始异常处理
        # 从Token获取当前用户ID
        current_user_id = int(get_jwt_identity())  # 从JWT令牌中提取用户ID并转换为整数
        
        # 查询用户信息
        user = User.query.get(current_user_id)  # 根据用户ID从数据库查询用户对象
        
        # 验证用户是否是教师角色
        if not user or user.role != 'teacher':  # 检查用户是否存在且角色为教师
            return jsonify({  # 返回JSON错误响应
                'error': {  # 错误对象
                    'code': 'TEACHER_REQUIRED',  # 错误代码
                    'message': 'Teacher role required'  # 错误消息
                }
            }), 403  # HTTP状态码403：禁止访问
        
        # 检查是否有教师资料
        if not user.teacher_profile:  # 检查用户是否关联了教师资料
            return jsonify({  # 返回JSON错误响应
                'error': {  # 错误对象
                    'code': 'TEACHER_PROFILE_NOT_FOUND',  # 错误代码
                    'message': 'Teacher profile not found'  # 错误消息
                }
            }), 404  # HTTP状态码404：未找到
        
        # 查询该教师的所有课程
        courses = Course.query.filter_by(teacher_id=user.teacher_profile.id).all()  # 根据教师ID查询所有课程
        
        # 转换为字典格式并添加统计信息
        courses_data = []  # 初始化课程数据列表
        for course in courses:  # 遍历每个课程
            course_dict = course.to_dict()  # 将课程对象转换为字典
            # 添加选课统计信息
            course_dict['enrolled_count'] = course.get_enrolled_count()  # 添加已选人数
            course_dict['is_full'] = course.is_full()  # 添加是否已满标志
            course_dict['capacity_utilization'] = (  # 计算容量利用率
                (course.get_enrolled_count() / course.capacity * 100)  # 已选人数除以容量乘以100
                if course.capacity > 0 else 0  # 如果容量大于0则计算，否则为0
            )
            courses_data.append(course_dict)  # 将课程字典添加到列表
        
        return jsonify({  # 返回JSON成功响应
            'courses': courses_data,  # 课程列表
            'count': len(courses_data)  # 课程总数
        }), 200  # HTTP状态码200：成功
        
    except Exception as e:  # 捕获所有异常
        return jsonify({  # 返回JSON错误响应
            'error': {  # 错误对象
                'code': 'INTERNAL_ERROR',  # 错误代码
                'message': 'An error occurred while fetching courses',  # 错误消息
                'details': str(e)  # 异常详情
            }
        }), 500  # HTTP状态码500：服务器内部错误


@bp.route('/courses/<int:course_id>', methods=['GET'])  # 定义路由：GET /api/teacher/courses/<课程ID>
@course_owner_required  # 应用装饰器：验证课程所有权
def get_course_detail(course_id):  # 定义函数：获取课程详情，参数为课程ID
    
    try:  # 开始异常处理
        # Get course from database (ownership already verified by decorator)
        course = Course.query.get(course_id)  # 根据课程ID从数据库查询课程对象（所有权已由装饰器验证）
        
        if not course:  # 检查课程是否存在
            return jsonify({  # 返回JSON错误响应
                'error': {  # 错误对象
                    'code': 'COURSE_NOT_FOUND',  # 错误代码
                    'message': 'Course not found'  # 错误消息
                }
            }), 404  # HTTP状态码404：未找到
        
        # Get course details with statistics
        course_dict = course.to_dict()  # 将课程对象转换为字典
        course_dict['enrolled_count'] = course.get_enrolled_count()  # 添加已选人数
        course_dict['is_full'] = course.is_full()  # 添加是否已满标志
        course_dict['capacity_utilization'] = (  # 计算容量利用率
            (course.get_enrolled_count() / course.capacity * 100)  # 已选人数除以容量乘以100
            if course.capacity > 0 else 0  # 如果容量大于0则计算，否则为0
        )
        
        return jsonify({  # 返回JSON成功响应
            'course': course_dict  # 课程详情
        }), 200  # HTTP状态码200：成功
        
    except Exception as e:  # 捕获所有异常
        return jsonify({  # 返回JSON错误响应
            'error': {  # 错误对象
                'code': 'INTERNAL_ERROR',  # 错误代码
                'message': 'An error occurred while fetching course details',  # 错误消息
                'details': str(e)  # 异常详情
            }
        }), 500  # HTTP状态码500：服务器内部错误


@bp.route('/courses/<int:course_id>', methods=['PUT'])  # 定义路由：PUT /api/teacher/courses/<课程ID>
@course_owner_required  # 应用装饰器：验证课程所有权
def update_course(course_id):  # 定义函数：更新课程信息，参数为课程ID
  
    try:  # 开始异常处理
        course = Course.query.get(course_id)  # 根据课程ID从数据库查询课程对象（所有权已由装饰器验证）
        
        if not course:  # 检查课程是否存在
            return jsonify({  # 返回JSON错误响应
                'error': {  # 错误对象
                    'code': 'COURSE_NOT_FOUND',  # 错误代码
                    'message': 'Course not found'  # 错误消息
                }
            }), 404  # HTTP状态码404：未找到
        
        data = request.get_json()  # 从请求体获取JSON数据
        
        if data is None:  # 检查请求体是否为空
            return jsonify({  # 返回JSON错误响应
                'error': {  # 错误对象
                    'code': 'INVALID_REQUEST',  # 错误代码
                    'message': 'Request body is required'  # 错误消息
                }
            }), 400  # HTTP状态码400：错误请求
        
        if not data:  # 如果数据字典为空
            course_dict = course.to_dict()  # 将课程对象转换为字典
            course_dict['enrolled_count'] = course.get_enrolled_count()  # 添加已选人数
            course_dict['is_full'] = course.is_full()  # 添加是否已满标志
            return jsonify({  # 返回JSON成功响应
                'message': 'Course updated successfully',  # 成功消息
                'course': course_dict  # 课程信息
            }), 200  # HTTP状态码200：成功
        
      
        if 'description' in data:  # 检查是否提供了描述字段
            course.description = data['description']  # 更新课程描述
        
        
        if 'schedule' in data:  # 检查是否提供了时间安排字段
            schedule = data['schedule'].strip() if data['schedule'] else None  # 去除首尾空格，如果为空则设为None
            course.schedule = schedule  # 更新课程时间安排
        
        
        if 'location' in data:  # 检查是否提供了地点字段
            location = data['location'].strip() if data['location'] else None  # 去除首尾空格，如果为空则设为None
            course.location = location  # 更新课程地点
        
        
        if 'capacity' in data:  # 检查是否提供了容量字段
            new_capacity = data['capacity']  # 获取新容量值
            
            
            if not isinstance(new_capacity, int) or new_capacity <= 0:  # 验证容量是否为正整数
                return jsonify({  # 返回JSON错误响应
                    'error': {  # 错误对象
                        'code': 'INVALID_CAPACITY',  # 错误代码
                        'message': 'Capacity must be a positive integer',  # 错误消息
                        'details': {'field': 'capacity'}  # 错误详情：字段名
                    }
                }), 400  # HTTP状态码400：错误请求
            
            
            current_enrolled = course.get_enrolled_count()  # 获取当前已选人数
            if new_capacity < current_enrolled:  # 检查新容量是否小于当前已选人数
                return jsonify({  # 返回JSON错误响应
                    'error': {  # 错误对象
                        'code': 'CAPACITY_BELOW_ENROLLMENT',  # 错误代码
                        'message': f'New capacity ({new_capacity}) cannot be less than current enrollment count ({current_enrolled})',  # 错误消息
                        'details': {  # 错误详情
                            'field': 'capacity',  # 字段名
                            'new_capacity': new_capacity,  # 新容量
                            'current_enrolled': current_enrolled  # 当前已选人数
                        }
                    }
                }), 409  # HTTP状态码409：冲突
            
            course.capacity = new_capacity  # 更新课程容量
        
       
        if 'status' in data:  # 检查是否提供了状态字段
            status = data['status']  # 获取状态值
            if status not in ['active', 'inactive']:  # 验证状态值是否有效
                return jsonify({  # 返回JSON错误响应
                    'error': {  # 错误对象
                        'code': 'INVALID_STATUS',  # 错误代码
                        'message': 'Status must be either active or inactive',  # 错误消息
                        'details': {'field': 'status'}  # 错误详情：字段名
                    }
                }), 400  # HTTP状态码400：错误请求
            course.status = status  # 更新课程状态
        
       
        db.session.commit()  # 提交数据库事务，保存所有更改
        
        
        course_dict = course.to_dict()  # 将课程对象转换为字典
        course_dict['enrolled_count'] = course.get_enrolled_count()  # 添加已选人数
        course_dict['is_full'] = course.is_full()  # 添加是否已满标志
        
        return jsonify({  # 返回JSON成功响应
            'message': 'Course updated successfully',  # 成功消息
            'course': course_dict  # 更新后的课程信息
        }), 200  # HTTP状态码200：成功
        
    except ValueError as e:  # 捕获值错误异常
        db.session.rollback()  # 回滚数据库事务
        return jsonify({  # 返回JSON错误响应
            'error': {  # 错误对象
                'code': 'VALIDATION_ERROR',  # 错误代码
                'message': str(e)  # 异常消息
            }
        }), 400  # HTTP状态码400：错误请求
    except Exception as e:  # 捕获所有其他异常
        db.session.rollback()  # 回滚数据库事务
        return jsonify({  # 返回JSON错误响应
            'error': {  # 错误对象
                'code': 'INTERNAL_ERROR',  # 错误代码
                'message': 'An error occurred while updating course',  # 错误消息
                'details': str(e)  # 异常详情
            }
        }), 500  # HTTP状态码500：服务器内部错误


@bp.route('/courses/<int:course_id>/students', methods=['GET'])  # 定义路由：GET /api/teacher/courses/<课程ID>/students
@course_owner_required  # 应用装饰器：验证课程所有权
def get_course_students(course_id):  # 定义函数：获取课程学生列表，参数为课程ID
    """
    Get list of students enrolled in a specific course.
    
    Args:
        course_id (int): Course ID
    
    Returns:
        200: List of enrolled students with their information
        403: If course doesn't belong to teacher
        404: If course not found
        500: Internal server error
    
    Requirements: 4.1, 4.2, 4.4
    """
    try:  # 开始异常处理
        
        course = Course.query.get(course_id)  # 根据课程ID从数据库查询课程对象（所有权已由装饰器验证）
        
        if not course:  # 检查课程是否存在
            return jsonify({  # 返回JSON错误响应
                'error': {  # 错误对象
                    'code': 'COURSE_NOT_FOUND',  # 错误代码
                    'message': 'Course not found'  # 错误消息
                }
            }), 404  # HTTP状态码404：未找到
        
        
        enrollments = Enrollment.query.filter_by(  # 查询该课程的所有选课记录
            course_id=course_id,  # 筛选条件：课程ID
            status='enrolled'  # 筛选条件：状态为已选课
        ).all()  # 获取所有符合条件的记录
        
        
        students_data = []  # 初始化学生数据列表
        for enrollment in enrollments:  # 遍历每条选课记录
            if enrollment.user:  # 检查选课记录是否关联了用户
                student_info = {  # 构建学生信息字典
                    'id': enrollment.user.id,  # 学生ID
                    'username': enrollment.user.username,  # 学生用户名
                    'email': enrollment.user.email,  # 学生邮箱
                    'full_name': enrollment.user.full_name,  # 学生全名
                    'enrollment': {  # 选课信息
                        'id': enrollment.id,  # 选课记录ID
                        'enrolled_at': enrollment.enrolled_at.isoformat() if enrollment.enrolled_at else None,  # 选课时间（ISO格式）
                        'status': enrollment.status,  # 选课状态
                        'grade': enrollment.grade  # 成绩
                    }
                }
                students_data.append(student_info)  # 将学生信息添加到列表
        
        return jsonify({  # 返回JSON成功响应
            'students': students_data,  # 学生列表
            'count': len(students_data),  # 学生总数
            'course': {  # 课程基本信息
                'id': course.id,  # 课程ID
                'code': course.code,  # 课程代码
                'name': course.name,  # 课程名称
                'capacity': course.capacity  # 课程容量
            }
        }), 200  # HTTP状态码200：成功
        
    except Exception as e:  # 捕获所有异常
        return jsonify({  # 返回JSON错误响应
            'error': {  # 错误对象
                'code': 'INTERNAL_ERROR',  # 错误代码
                'message': 'An error occurred while fetching student list',  # 错误消息
                'details': str(e)  # 异常详情
            }
        }), 500  # HTTP状态码500：服务器内部错误


@bp.route('/profile', methods=['GET'])  # 定义路由：GET /api/teacher/profile
@teacher_required  # 应用装饰器：要求教师角色权限
def get_teacher_profile():  # 定义函数：获取教师资料
    """
    Get the current teacher's complete profile information.
    
    Returns:
        200: Teacher profile with user account information
        403: If user is not a teacher
        404: If teacher profile not found
        500: Internal server error
    
    Requirements: 6.1, 6.5
    """
    try:  # 开始异常处理
       
        current_user_id = int(get_jwt_identity())  # 从JWT令牌中提取用户ID并转换为整数
        
        
        user = User.query.get(current_user_id)  # 根据用户ID从数据库查询用户对象
        
        if not user or user.role != 'teacher':  # 检查用户是否存在且角色为教师
            return jsonify({  # 返回JSON错误响应
                'error': {  # 错误对象
                    'code': 'TEACHER_REQUIRED',  # 错误代码
                    'message': 'Teacher role required'  # 错误消息
                }
            }), 403  # HTTP状态码403：禁止访问
        
       
        if not user.teacher_profile:  # 检查用户是否关联了教师资料
            return jsonify({  # 返回JSON错误响应
                'error': {  # 错误对象
                    'code': 'TEACHER_PROFILE_NOT_FOUND',  # 错误代码
                    'message': 'Teacher profile not found'  # 错误消息
                }
            }), 404  # HTTP状态码404：未找到
        
       
        teacher = user.teacher_profile  # 获取教师资料对象
        
       
        profile_data = {  # 构建完整的资料数据
            'teacher': teacher.to_dict(),  # 教师资料字典
            'user': user.to_dict()  # 用户账户字典
        }
        
        return jsonify(profile_data), 200  # 返回JSON成功响应，HTTP状态码200：成功
        
    except Exception as e:  # 捕获所有异常
        return jsonify({  # 返回JSON错误响应
            'error': {  # 错误对象
                'code': 'INTERNAL_ERROR',  # 错误代码
                'message': 'An error occurred while fetching teacher profile',  # 错误消息
                'details': str(e)  # 异常详情
            }
        }), 500  # HTTP状态码500：服务器内部错误


@bp.route('/courses/<int:course_id>/statistics', methods=['GET'])  # 定义路由：GET /api/teacher/courses/<课程ID>/statistics
@course_owner_required  # 应用装饰器：验证课程所有权
def get_course_statistics(course_id):  # 定义函数：获取课程统计信息，参数为课程ID
    """
    Get statistics for a specific course.
    
    Args:
        course_id (int): Course ID
    
    Returns:
        200: Course statistics including enrollment count and capacity utilization
        403: If course doesn't belong to teacher
        404: If course not found
        500: Internal server error
    
    Requirements: 7.1
    """
    try:  # 开始异常处理
        
        course = Course.query.get(course_id)  # 根据课程ID从数据库查询课程对象（所有权已由装饰器验证）
        
        if not course:  # 检查课程是否存在
            return jsonify({  # 返回JSON错误响应
                'error': {  # 错误对象
                    'code': 'COURSE_NOT_FOUND',  # 错误代码
                    'message': 'Course not found'  # 错误消息
                }
            }), 404  # HTTP状态码404：未找到
        
       
        enrolled_count = course.get_enrolled_count()  # 获取已选人数
        capacity = course.capacity  # 获取课程容量
        capacity_utilization = (enrolled_count / capacity * 100) if capacity > 0 else 0  # 计算容量利用率（百分比）
        available_seats = max(0, capacity - enrolled_count)  # 计算可用座位数（不能为负数）
        is_full = course.is_full()  # 检查课程是否已满
        
        # Get enrollment status breakdown
        enrollment_status_counts = {}  # 初始化选课状态统计字典
        for enrollment in course.enrollments:  # 遍历课程的所有选课记录
            status = enrollment.status  # 获取选课状态
            enrollment_status_counts[status] = enrollment_status_counts.get(status, 0) + 1  # 统计每种状态的数量
        
        statistics = {  # 构建统计信息字典
            'course_id': course.id,  # 课程ID
            'course_code': course.code,  # 课程代码
            'course_name': course.name,  # 课程名称
            'enrolled_count': enrolled_count,  # 已选人数
            'capacity': capacity,  # 课程容量
            'available_seats': available_seats,  # 可用座位数
            'capacity_utilization': round(capacity_utilization, 2),  # 容量利用率（保留两位小数）
            'is_full': is_full,  # 是否已满
            'enrollment_status': enrollment_status_counts  # 选课状态分布
        }
        
        return jsonify({  # 返回JSON成功响应
            'statistics': statistics  # 统计信息
        }), 200  # HTTP状态码200：成功
        
    except Exception as e:  # 捕获所有异常
        return jsonify({  # 返回JSON错误响应
            'error': {  # 错误对象
                'code': 'INTERNAL_ERROR',  # 错误代码
                'message': 'An error occurred while fetching course statistics',  # 错误消息
                'details': str(e)  # 异常详情
            }
        }), 500  # HTTP状态码500：服务器内部错误


@bp.route('/statistics', methods=['GET'])  # 定义路由：GET /api/teacher/statistics
@teacher_required  # 应用装饰器：要求教师角色权限
def get_teacher_statistics():  # 定义函数：获取教师整体统计信息
    """
    Get aggregated statistics for all courses taught by the current teacher.
    
    Returns:
        200: Aggregated statistics including total students, course distribution, etc.
        403: If user is not a teacher
        404: If teacher profile not found
        500: Internal server error
    
    Requirements: 7.2, 7.3
    """
    try:  # 开始异常处理
        
        current_user_id = int(get_jwt_identity())  # 从JWT令牌中提取用户ID并转换为整数
        
        
        user = User.query.get(current_user_id)  # 根据用户ID从数据库查询用户对象
        
        if not user or user.role != 'teacher':  # 检查用户是否存在且角色为教师
            return jsonify({  # 返回JSON错误响应
                'error': {  # 错误对象
                    'code': 'TEACHER_REQUIRED',  # 错误代码
                    'message': 'Teacher role required'  # 错误消息
                }
            }), 403  # HTTP状态码403：禁止访问
        
        
        if not user.teacher_profile:  # 检查用户是否关联了教师资料
            return jsonify({  # 返回JSON错误响应
                'error': {  # 错误对象
                    'code': 'TEACHER_PROFILE_NOT_FOUND',  # 错误代码
                    'message': 'Teacher profile not found'  # 错误消息
                }
            }), 404  # HTTP状态码404：未找到
        
        
        courses = Course.query.filter_by(teacher_id=user.teacher_profile.id).all()  # 查询该教师的所有课程
        
       
        total_courses = len(courses)  # 计算课程总数
        total_capacity = sum(course.capacity for course in courses)  # 计算总容量（所有课程容量之和）
        total_enrolled = sum(course.get_enrolled_count() for course in courses)  # 计算总选课人数（所有课程已选人数之和）
        total_available = max(0, total_capacity - total_enrolled)  # 计算总可用座位数（不能为负数）
        overall_utilization = (total_enrolled / total_capacity * 100) if total_capacity > 0 else 0  # 计算整体容量利用率（百分比）
        
        
        courses_by_status = {}  # 初始化按状态分类的课程统计字典
        for course in courses:  # 遍历每个课程
            status = course.status  # 获取课程状态
            courses_by_status[status] = courses_by_status.get(status, 0) + 1  # 统计每种状态的课程数量
        
        
        student_distribution = []  # 初始化学生分布列表
        for course in courses:  # 遍历每个课程
            enrolled_count = course.get_enrolled_count()  # 获取该课程的已选人数
            capacity_utilization = (enrolled_count / course.capacity * 100) if course.capacity > 0 else 0  # 计算该课程的容量利用率
            
            student_distribution.append({  # 添加课程学生分布信息
                'course_id': course.id,  # 课程ID
                'course_code': course.code,  # 课程代码
                'course_name': course.name,  # 课程名称
                'enrolled_count': enrolled_count,  # 已选人数
                'capacity': course.capacity,  # 课程容量
                'capacity_utilization': round(capacity_utilization, 2),  # 容量利用率（保留两位小数）
                'is_full': course.is_full()  # 是否已满
            })
        
        
        student_distribution.sort(key=lambda x: x['enrolled_count'], reverse=True)  # 按已选人数降序排序
        
        statistics = {  # 构建统计信息字典
            'summary': {  # 汇总信息
                'total_courses': total_courses,  # 课程总数
                'total_capacity': total_capacity,  # 总容量
                'total_enrolled': total_enrolled,  # 总选课人数
                'total_available': total_available,  # 总可用座位数
                'overall_capacity_utilization': round(overall_utilization, 2)  # 整体容量利用率（保留两位小数）
            },
            'courses_by_status': courses_by_status,  # 按状态分类的课程统计
            'student_distribution': student_distribution  # 学生分布（按课程）
        }
        
        return jsonify({  # 返回JSON成功响应
            'statistics': statistics  # 统计信息
        }), 200  # HTTP状态码200：成功
        
    except Exception as e:  # 捕获所有异常
        return jsonify({  # 返回JSON错误响应
            'error': {  # 错误对象
                'code': 'INTERNAL_ERROR',  # 错误代码
                'message': 'An error occurred while fetching teacher statistics',  # 错误消息
                'details': str(e)  # 异常详情
            }
        }), 500  # HTTP状态码500：服务器内部错误


@bp.route('/profile', methods=['PUT'])  # 定义路由：PUT /api/teacher/profile
@teacher_required  # 应用装饰器：要求教师角色权限
def update_teacher_profile():  # 定义函数：更新教师资料
    """
    Update the current teacher's profile information.
    
    Returns:
        200: Profile updated successfully
        400: Invalid request data or validation error
        403: If user is not a teacher
        404: If teacher profile not found
        409: If email already exists
        500: Internal server error
    
    Requirements: 6.2, 6.3, 6.4
    """
    try:  # 开始异常处理
        
        current_user_id = int(get_jwt_identity())  # 从JWT令牌中提取用户ID并转换为整数
        
        
        user = User.query.get(current_user_id)  # 根据用户ID从数据库查询用户对象
        
        if not user or user.role != 'teacher':  # 检查用户是否存在且角色为教师
            return jsonify({  # 返回JSON错误响应
                'error': {  # 错误对象
                    'code': 'TEACHER_REQUIRED',  # 错误代码
                    'message': 'Teacher role required'  # 错误消息
                }
            }), 403  # HTTP状态码403：禁止访问
        
        
        if not user.teacher_profile:  # 检查用户是否关联了教师资料
            return jsonify({  # 返回JSON错误响应
                'error': {  # 错误对象
                    'code': 'TEACHER_PROFILE_NOT_FOUND',  # 错误代码
                    'message': 'Teacher profile not found'  # 错误消息
                }
            }), 404  # HTTP状态码404：未找到
        
        teacher = user.teacher_profile  # 获取教师资料对象
        
        
        data = request.get_json()  # 从请求体获取JSON数据
        
        if data is None:  # 检查请求体是否为空
            return jsonify({  # 返回JSON错误响应
                'error': {  # 错误对象
                    'code': 'INVALID_REQUEST',  # 错误代码
                    'message': 'Request body is required'  # 错误消息
                }
            }), 400  # HTTP状态码400：错误请求
        
        # If empty dict, just return current profile without changes
        if not data:  # 如果数据字典为空
            profile_data = {  # 构建资料数据
                'teacher': teacher.to_dict(),  # 教师资料字典
                'user': user.to_dict()  # 用户账户字典
            }
            return jsonify({  # 返回JSON成功响应
                'message': 'Profile updated successfully',  # 成功消息
                'profile': profile_data  # 资料信息
            }), 200  # HTTP状态码200：成功
        
        # Update teacher name if provided
        if 'name' in data:  # 检查是否提供了姓名字段
            name = data['name'].strip() if data['name'] else None  # 去除首尾空格，如果为空则设为None
            if not name:  # 检查姓名是否为空
                return jsonify({  # 返回JSON错误响应
                    'error': {  # 错误对象
                        'code': 'INVALID_NAME',  # 错误代码
                        'message': 'Name cannot be empty',  # 错误消息
                        'details': {'field': 'name'}  # 错误详情：字段名
                    }
                }), 400  # HTTP状态码400：错误请求
            
            if not teacher.validate_name(name):  # 验证姓名格式是否有效
                return jsonify({  # 返回JSON错误响应
                    'error': {  # 错误对象
                        'code': 'INVALID_NAME',  # 错误代码
                        'message': 'Name is invalid or too long',  # 错误消息
                        'details': {'field': 'name'}  # 错误详情：字段名
                    }
                }), 400  # HTTP状态码400：错误请求
            
            teacher.name = name  # 更新教师姓名
            # Sync to user full_name
            user.full_name = name  # 同步更新用户全名
        
        # Update email if provided (with validation)
        if 'email' in data:  # 检查是否提供了邮箱字段
            email = data['email'].strip() if data['email'] else None  # 去除首尾空格，如果为空则设为None
            if not email:  # 检查邮箱是否为空
                return jsonify({  # 返回JSON错误响应
                    'error': {  # 错误对象
                        'code': 'INVALID_EMAIL',  # 错误代码
                        'message': 'Email cannot be empty',  # 错误消息
                        'details': {'field': 'email'}  # 错误详情：字段名
                    }
                }), 400  # HTTP状态码400：错误请求
            
            # Validate email format
            if not teacher.validate_email(email):  # 验证邮箱格式是否有效
                return jsonify({  # 返回JSON错误响应
                    'error': {  # 错误对象
                        'code': 'INVALID_EMAIL_FORMAT',  # 错误代码
                        'message': 'Email format is invalid',  # 错误消息
                        'details': {'field': 'email'}  # 错误详情：字段名
                    }
                }), 400  # HTTP状态码400：错误请求
            
            # Check email uniqueness in teachers table (excluding current teacher)
            existing_teacher = db.session.query(Teacher).filter(  # 查询教师表中是否存在相同邮箱
                Teacher.email == email,  # 筛选条件：邮箱相同
                Teacher.id != teacher.id  # 筛选条件：排除当前教师
            ).first()  # 获取第一条记录
            
            if existing_teacher:  # 如果存在相同邮箱的其他教师
                return jsonify({  # 返回JSON错误响应
                    'error': {  # 错误对象
                        'code': 'EMAIL_ALREADY_EXISTS',  # 错误代码
                        'message': 'Email already exists',  # 错误消息
                        'details': {'field': 'email'}  # 错误详情：字段名
                    }
                }), 409  # HTTP状态码409：冲突
            
            # Check email uniqueness in users table (excluding current user)
            from app.models.user import User as UserModel  # 导入用户模型（避免命名冲突）
            existing_user = db.session.query(UserModel).filter(  # 查询用户表中是否存在相同邮箱
                UserModel.email == email,  # 筛选条件：邮箱相同
                UserModel.id != user.id  # 筛选条件：排除当前用户
            ).first()  # 获取第一条记录
            
            if existing_user:  # 如果存在相同邮箱的其他用户
                return jsonify({  # 返回JSON错误响应
                    'error': {  # 错误对象
                        'code': 'EMAIL_ALREADY_EXISTS',  # 错误代码
                        'message': 'Email already exists',  # 错误消息
                        'details': {'field': 'email'}  # 错误详情：字段名
                    }
                }), 409  # HTTP状态码409：冲突
            
            teacher.email = email  # 更新教师邮箱
            # Sync to user email
            user.email = email  # 同步更新用户邮箱
        
        # Update phone if provided
        if 'phone' in data:  # 检查是否提供了电话字段
            phone = data['phone'].strip() if data['phone'] else None  # 去除首尾空格，如果为空则设为N
            teacher.phone = phone  # 更新教师电话
        
        # Update department if provided
        if 'department' in data:  # 检查是否提供了部门字段
            department = data['department'].strip() if data['department'] else None  # 去除首尾空格，如果为空则设为None
            teacher.department = department  # 更新教师部门
        
        # Update title if provided
        if 'title' in data:  # 检查是否提供了职称字段
            title = data['title'].strip() if data['title'] else None  # 去除首尾空格，如果为空则设为None
            teacher.title = title  # 更新教师职称
        
        # Update bio if provided
        if 'bio' in data:  # 检查是否提供了简介字段
            bio = data['bio'].strip() if data['bio'] else None  # 去除首尾空格，如果为空则设为None
            teacher.bio = bio  # 更新教师简介
        
        # Save changes
        db.session.commit()  # 提交数据库事务，保存所有更改
        
        # Return updated profile
        profile_data = {  # 构建更新后的资料数据
            'teacher': teacher.to_dict(),  # 教师资料字典
            'user': user.to_dict()  # 用户账户字典
        }
        
        return jsonify({  # 返回JSON成功响应
            'message': 'Profile updated successfully',  # 成功消息
            'profile': profile_data  # 更新后的资料信息
        }), 200  # HTTP状态码200：成功
        
    except ValueError as e:  # 捕获值错误异常
        db.session.rollback()  # 回滚数据库事务
        return jsonify({  # 返回JSON错误响应
            'error': {  # 错误对象
                'code': 'VALIDATION_ERROR',  # 错误代码
                'message': str(e)  # 异常消息
            }
        }), 400  # HTTP状态码400：错误请求
    except Exception as e:  # 捕获所有其他异常
        db.session.rollback()  # 回滚数据库事务
        return jsonify({  # 返回JSON错误响应
            'error': {  # 错误对象
                'code': 'INTERNAL_ERROR',  # 错误代码
                'message': 'An error occurred while updating profile',  # 错误消息
                'details': str(e)  # 异常详情
            }
        }), 500  # HTTP状态码500：服务器内部错误
