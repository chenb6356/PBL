"""Transaction management utilities"""
from functools import wraps
from flask import current_app
from sqlalchemy.exc import SQLAlchemyError
from app import db
from .exceptions import DatabaseError


class TransactionManager:
    """Context manager for database transactions"""
    
    def __init__(self):
        self.session = db.session
    
    def __enter__(self):
        """Start transaction"""
        return self.session
    
    def __exit__(self, exc_type, exc_val, exc_tb):
        """Commit or rollback transaction"""
        if exc_type is not None:
            # Exception occurred, rollback
            self.session.rollback()
            current_app.logger.error(f'Transaction rolled back due to: {exc_val}')
            return False  # Re-raise the exception
        else:
            # No exception, commit
            try:
                self.session.commit()
            except SQLAlchemyError as e:
                self.session.rollback()
                current_app.logger.error(f'Transaction commit failed: {str(e)}')
                raise DatabaseError('Failed to commit transaction') from e


def transactional(func):
    """
    Decorator to wrap a function in a database transaction.
    Automatically commits on success and rolls back on failure.
    """
    @wraps(func)
    def wrapper(*args, **kwargs):
        try:
            result = func(*args, **kwargs)
            db.session.commit()
            return result
        except SQLAlchemyError as e:
            db.session.rollback()
            current_app.logger.error(f'Transaction failed in {func.__name__}: {str(e)}')
            raise DatabaseError(f'Database operation failed: {str(e)}') from e
        except Exception as e:
            db.session.rollback()
            current_app.logger.error(f'Unexpected error in {func.__name__}: {str(e)}')
            raise
    
    return wrapper


def safe_commit():
    """
    Safely commit the current session.
    Rolls back on error and raises DatabaseError.
    """
    try:
        db.session.commit()
    except SQLAlchemyError as e:
        db.session.rollback()
        current_app.logger.error(f'Commit failed: {str(e)}')
        raise DatabaseError('Failed to save changes to database') from e


def safe_rollback():
    """
    Safely rollback the current session.
    """
    try:
        db.session.rollback()
    except Exception as e:
        current_app.logger.error(f'Rollback failed: {str(e)}')
