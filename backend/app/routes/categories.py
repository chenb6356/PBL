from flask import Blueprint, request, jsonify  # 导入Flask核心组件：蓝图、请求对象、JSON响应
from flask_jwt_extended import jwt_required  # 导入JWT验证装饰器
from app import db  # 导入数据库实例
from app.models.category import CourseCategory  # 导入课程分类模型
from app.utils.decorators import admin_required  # 导入管理员权限装饰器

bp = Blueprint('categories', __name__, url_prefix='/api/categories')  # 创建分类蓝图，URL前缀为/api/categories


@bp.route('', methods=['GET'])  # 定义路由：GET /api/categories
def get_categories():  # 定义函数：获取所有分类
    """Get all categories"""
    try:  # 开始异常处理
        # Get all categories from database
        categories = CourseCategory.query.all()  # 从数据库查询所有分类
        
        # Convert to dictionary format
        categories_data = [category.to_dict() for category in categories]  # 将分类对象列表转换为字典列表
        
        return jsonify({  # 返回JSON成功响应
            'categories': categories_data,  # 分类列表
            'count': len(categories_data)  # 分类总数
        }), 200  # HTTP状态码200：成功
        
    except Exception as e:  # 捕获所有异常
        return jsonify({  # 返回JSON错误响应
            'error': {  # 错误对象
                'code': 'INTERNAL_ERROR',  # 错误代码
                'message': 'An error occurred while fetching categories',  # 错误消息
                'details': str(e)  # 异常详情
            }
        }), 500  # HTTP状态码500：服务器内部错误


@bp.route('/<int:category_id>', methods=['GET'])
def get_category(category_id):
    """Get category by ID"""
    try:
        # Get category from database
        category = CourseCategory.query.get(category_id)
        if not category:
            return jsonify({
                'error': {
                    'code': 'CATEGORY_NOT_FOUND',
                    'message': 'Category not found'
                }
            }), 404
        
        return jsonify({
            'category': category.to_dict()
        }), 200
        
    except Exception as e:
        return jsonify({
            'error': {
                'code': 'INTERNAL_ERROR',
                'message': 'An error occurred while fetching category',
                'details': str(e)
            }
        }), 500


@bp.route('', methods=['POST'])
@admin_required
def create_category():
    """Create new category (admin only)"""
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
        description = data.get('description', '').strip() if data.get('description') else None
        
        # Validate required fields
        if not name:
            return jsonify({
                'error': {
                    'code': 'MISSING_FIELD',
                    'message': 'Name is required',
                    'details': {'field': 'name'}
                }
            }), 400
        
        # Validate name format
        if not CourseCategory.validate_name(name):
            return jsonify({
                'error': {
                    'code': 'INVALID_NAME',
                    'message': 'Name must be 1-100 characters',
                    'details': {'field': 'name'}
                }
            }), 400
        
        # Create new category
        new_category = CourseCategory(
            name=name,
            description=description
        )
        
        # Save to database
        db.session.add(new_category)
        db.session.commit()
        
        # Return success response
        return jsonify({
            'message': 'Category created successfully',
            'category': new_category.to_dict()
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
                'message': 'An error occurred while creating category',
                'details': str(e)
            }
        }), 500


@bp.route('/<int:category_id>', methods=['PUT'])
@admin_required
def update_category(category_id):
    """Update category (admin only)"""
    try:
        # Get category from database
        category = CourseCategory.query.get(category_id)
        if not category:
            return jsonify({
                'error': {
                    'code': 'CATEGORY_NOT_FOUND',
                    'message': 'Category not found'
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
                if not CourseCategory.validate_name(name):
                    return jsonify({
                        'error': {
                            'code': 'INVALID_NAME',
                            'message': 'Name must be 1-100 characters',
                            'details': {'field': 'name'}
                        }
                    }), 400
                
                category.name = name
        
        # Update description if provided
        if 'description' in data:
            category.description = data['description'].strip() if data['description'] else None
        
        # Save changes
        db.session.commit()
        
        return jsonify({
            'message': 'Category updated successfully',
            'category': category.to_dict()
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
                'message': 'An error occurred while updating category',
                'details': str(e)
            }
        }), 500


@bp.route('/<int:category_id>', methods=['DELETE'])
@admin_required
def delete_category(category_id):
    """Delete category (admin only)"""
    try:
        # Get category from database
        category = CourseCategory.query.get(category_id)
        if not category:
            return jsonify({
                'error': {
                    'code': 'CATEGORY_NOT_FOUND',
                    'message': 'Category not found'
                }
            }), 404
        
        # Delete category
        db.session.delete(category)
        db.session.commit()
        
        return jsonify({
            'message': 'Category deleted successfully'
        }), 200
        
    except Exception as e:
        db.session.rollback()
        return jsonify({
            'error': {
                'code': 'INTERNAL_ERROR',
                'message': 'An error occurred while deleting category',
                'details': str(e)
            }
        }), 500
