"""add teacher role support

Revision ID: add_teacher_role
Revises: 717144c57235
Create Date: 2024-12-20 17:00:00.000000

"""
from alembic import op
import sqlalchemy as sa
from sqlalchemy.dialects import mysql

# revision identifiers, used by Alembic.
revision = 'add_teacher_role'
down_revision = '717144c57235'
branch_labels = None
depends_on = None


def upgrade():
    """
    Upgrade database schema to support teacher role.
    
    Changes:
    1. Add 'teacher' to user_role enum
    2. Add teacher_id foreign key to users table
    3. Add user_id foreign key to teachers table
    """
    # Step 1: Add 'teacher' to the role enum
    # Note: MySQL doesn't support ALTER TYPE for ENUM, so we need to modify the column
    op.execute("ALTER TABLE users MODIFY COLUMN role ENUM('student', 'admin', 'teacher') DEFAULT 'student'")
    
    # Step 2: Add teacher_id column to users table
    op.add_column('users', sa.Column('teacher_id', sa.Integer(), nullable=True))
    op.create_index(op.f('ix_users_teacher_id'), 'users', ['teacher_id'], unique=False)
    op.create_foreign_key(
        'fk_users_teacher_id_teachers',
        'users', 'teachers',
        ['teacher_id'], ['id'],
        ondelete='SET NULL'
    )
    
    # Step 3: Add user_id column to teachers table
    op.add_column('teachers', sa.Column('user_id', sa.Integer(), nullable=True))
    op.create_index(op.f('ix_teachers_user_id'), 'teachers', ['user_id'], unique=True)
    op.create_foreign_key(
        'fk_teachers_user_id_users',
        'teachers', 'users',
        ['user_id'], ['id'],
        ondelete='SET NULL'
    )


def downgrade():
    """
    Downgrade database schema to remove teacher role support.
    
    Reverses all changes made in upgrade().
    """
    # Step 1: Remove user_id column from teachers table
    op.drop_constraint('fk_teachers_user_id_users', 'teachers', type_='foreignkey')
    op.drop_index(op.f('ix_teachers_user_id'), table_name='teachers')
    op.drop_column('teachers', 'user_id')
    
    # Step 2: Remove teacher_id column from users table
    op.drop_constraint('fk_users_teacher_id_teachers', 'users', type_='foreignkey')
    op.drop_index(op.f('ix_users_teacher_id'), table_name='users')
    op.drop_column('users', 'teacher_id')
    
    # Step 3: Remove 'teacher' from the role enum
    # First, update any teacher users to student
    op.execute("UPDATE users SET role = 'student' WHERE role = 'teacher'")
    # Then modify the enum
    op.execute("ALTER TABLE users MODIFY COLUMN role ENUM('student', 'admin') DEFAULT 'student'")
