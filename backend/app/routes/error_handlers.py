"""
错误处理模块

本模块为Flask应用注册全局错误处理器，统一处理各种异常和HTTP错误。

支持的错误类型：
- 自定义API异常
- 数据库完整性错误
- SQLAlchemy数据库错误
- HTTP标准错误（400, 401, 403, 404, 409, 500等）
- 未捕获的异常

所有错误响应都使用统一的JSON格式。
"""

from flask import jsonify
from werkzeug.exceptions import HTTPException
from sqlalchemy.exc import SQLAlchemyError, IntegrityError
from ..utils.exceptions import APIException


def register_error_handlers(app):
    """
    注册错误处理器到Flask应用
    
    为应用注册各种错误处理器，确保所有错误都能被捕获并返回统一格式的JSON响应。
    
    参数:
        app: Flask应用实例
    
    错误响应格式:
        {
            "error": {
                "code": "错误代码",
                "message": "错误消息",
                "details": {}  # 可选的详细信息
            }
        }
    """
    
    @app.errorhandler(APIException)
    def handle_api_exception(error):
        """
        处理自定义API异常
        
        捕获并处理应用中抛出的自定义APIException异常。
        
        参数:
            error: APIException实例
        
        返回:
            JSON响应，包含错误信息和对应的HTTP状态码
        """
        response = jsonify(error.to_dict())
        response.status_code = error.status_code
        return response
    
    @app.errorhandler(IntegrityError)
    def handle_integrity_error(error):
        """
        处理数据库完整性错误
        
        捕获并处理数据库完整性约束违反错误，如：
        - 唯一约束冲突（用户名、邮箱重复等）
        - 外键约束违反
        - 其他数据库约束错误
        
        参数:
            error: IntegrityError实例
        
        返回:
            JSON响应，状态码409（冲突）
        """
        app.logger.error(f'Database integrity error: {str(error)}')
        
        # 解析常见的完整性错误
        error_msg = str(error.orig) if hasattr(error, 'orig') else str(error)
        
        # 判断错误类型并生成相应的错误消息
        if 'Duplicate entry' in error_msg:
            message = 'A record with this value already exists'
            if 'username' in error_msg:
                details = {'field': 'username', 'message': 'Username already exists'}
            elif 'email' in error_msg:
                details = {'field': 'email', 'message': 'Email already exists'}
            else:
                details = {}
        elif 'foreign key constraint' in error_msg.lower():
            message = 'Referenced resource does not exist'
            details = {}
        else:
            message = 'Database constraint violation'
            details = {}
        
        return jsonify({
            'error': {
                'code': 'INTEGRITY_ERROR',
                'message': message,
                'details': details
            }
        }), 409
    
    @app.errorhandler(SQLAlchemyError)
    def handle_sqlalchemy_error(error):
        """
        处理SQLAlchemy数据库错误
        
        捕获并处理所有SQLAlchemy相关的数据库错误。
        
        参数:
            error: SQLAlchemyError实例
        
        返回:
            JSON响应，状态码500（服务器内部错误）
        """
        app.logger.error(f'Database error: {str(error)}')
        return jsonify({
            'error': {
                'code': 'DATABASE_ERROR',
                'message': 'A database error occurred'
            }
        }), 500
    
    @app.errorhandler(400)
    def bad_request(error):
        """
        处理400错误（错误的请求）
        
        参数:
            error: HTTP异常实例
        
        返回:
            JSON响应，状态码400
        """
        return jsonify({
            'error': {
                'code': 'BAD_REQUEST',
                'message': str(error.description) if hasattr(error, 'description') else 'Bad request'
            }
        }), 400
    
    @app.errorhandler(401)
    def unauthorized(error):
        """
        处理401错误（未授权）
        
        用户未认证或Token无效时触发。
        
        参数:
            error: HTTP异常实例
        
        返回:
            JSON响应，状态码401
        """
        return jsonify({
            'error': {
                'code': 'UNAUTHORIZED',
                'message': str(error.description) if hasattr(error, 'description') else 'Unauthorized'
            }
        }), 401
    
    @app.errorhandler(403)
    def forbidden(error):
        """
        处理403错误（禁止访问）
        
        用户已认证但没有权限访问资源时触发。
        
        参数:
            error: HTTP异常实例
        
        返回:
            JSON响应，状态码403
        """
        return jsonify({
            'error': {
                'code': 'FORBIDDEN',
                'message': str(error.description) if hasattr(error, 'description') else 'Forbidden'
            }
        }), 403
    
    @app.errorhandler(404)
    def not_found(error):
        """
        处理404错误（资源未找到）
        
        请求的资源不存在时触发。
        
        参数:
            error: HTTP异常实例
        
        返回:
            JSON响应，状态码404
        """
        return jsonify({
            'error': {
                'code': 'NOT_FOUND',
                'message': str(error.description) if hasattr(error, 'description') else 'Resource not found'
            }
        }), 404
    
    @app.errorhandler(409)
    def conflict(error):
        """
        处理409错误（冲突）
        
        资源冲突时触发，如重复创建相同资源。
        
        参数:
            error: HTTP异常实例
        
        返回:
            JSON响应，状态码409
        """
        return jsonify({
            'error': {
                'code': 'CONFLICT',
                'message': str(error.description) if hasattr(error, 'description') else 'Conflict'
            }
        }), 409
    
    @app.errorhandler(500)
    def internal_error(error):
        """
        处理500错误（服务器内部错误）
        
        服务器内部发生错误时触发。
        
        参数:
            error: HTTP异常实例
        
        返回:
            JSON响应，状态码500
        """
        app.logger.error(f'Internal server error: {str(error)}')
        return jsonify({
            'error': {
                'code': 'INTERNAL_ERROR',
                'message': 'Internal server error'
            }
        }), 500
    
    @app.errorhandler(HTTPException)
    def handle_http_exception(error):
        """
        处理所有HTTP异常
        
        捕获所有Werkzeug HTTP异常的通用处理器。
        
        参数:
            error: HTTPException实例
        
        返回:
            JSON响应，包含错误信息和对应的HTTP状态码
        """
        return jsonify({
            'error': {
                'code': error.name.upper().replace(' ', '_'),
                'message': error.description
            }
        }), error.code
    
    @app.errorhandler(Exception)
    def handle_exception(error):
        """
        处理所有未捕获的异常
        
        作为最后的兜底处理器，捕获所有未被其他处理器捕获的异常。
        记录详细的错误日志以便调试。
        
        参数:
            error: Exception实例
        
        返回:
            JSON响应，状态码500
        """
        app.logger.error(f'Unhandled exception: {str(error)}', exc_info=True)
        return jsonify({
            'error': {
                'code': 'INTERNAL_ERROR',
                'message': 'An unexpected error occurred'
            }
        }), 500
