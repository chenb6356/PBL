"""Custom exceptions for the application"""


class APIException(Exception):
    """Base exception for API errors"""
    status_code = 500
    error_code = 'INTERNAL_ERROR'
    message = 'An unexpected error occurred'
    
    def __init__(self, message=None, details=None):
        super().__init__()
        if message:
            self.message = message
        self.details = details or {}
    
    def to_dict(self):
        """Convert exception to dictionary format"""
        error_dict = {
            'error': {
                'code': self.error_code,
                'message': self.message
            }
        }
        if self.details:
            error_dict['error']['details'] = self.details
        return error_dict


class ValidationError(APIException):
    """Validation error (400)"""
    status_code = 400
    error_code = 'VALIDATION_ERROR'
    message = 'Validation failed'


class AuthenticationError(APIException):
    """Authentication error (401)"""
    status_code = 401
    error_code = 'AUTHENTICATION_ERROR'
    message = 'Authentication failed'


class AuthorizationError(APIException):
    """Authorization error (403)"""
    status_code = 403
    error_code = 'AUTHORIZATION_ERROR'
    message = 'Insufficient permissions'


class NotFoundError(APIException):
    """Resource not found error (404)"""
    status_code = 404
    error_code = 'NOT_FOUND'
    message = 'Resource not found'


class ConflictError(APIException):
    """Conflict error (409)"""
    status_code = 409
    error_code = 'CONFLICT'
    message = 'Resource conflict'


class DatabaseError(APIException):
    """Database error (500)"""
    status_code = 500
    error_code = 'DATABASE_ERROR'
    message = 'Database operation failed'
