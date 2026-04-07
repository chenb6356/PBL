"""
Database Migration Setup Script

This script initializes Flask-Migrate and creates the initial migration.

Usage:
1. Ensure virtual environment is activated
2. Install dependencies: pip install -r requirements.txt
3. Initialize migrations: python migrations_setup.py init
4. Create migration: python migrations_setup.py migrate "Initial migration"
5. Apply migration: python migrations_setup.py upgrade
6. Rollback migration: python migrations_setup.py downgrade
"""

import os
import sys
from app import create_app, db
from app.config import config
from flask_migrate import Migrate, init as migrate_init, migrate as migrate_migrate, upgrade, downgrade

# Get environment
env = os.getenv('FLASK_ENV', 'development')
app = create_app(config[env])
migrate = Migrate(app, db)


def init_migrations():
    """Initialize migrations directory"""
    with app.app_context():
        try:
            migrate_init()
            print("✓ Migrations directory initialized successfully")
        except Exception as e:
            print(f"✗ Error initializing migrations: {e}")
            sys.exit(1)


def create_migration(message="Auto migration"):
    """Create a new migration"""
    with app.app_context():
        try:
            migrate_migrate(message=message)
            print(f"✓ Migration created: {message}")
        except Exception as e:
            print(f"✗ Error creating migration: {e}")
            sys.exit(1)


def apply_migrations():
    """Apply all pending migrations"""
    with app.app_context():
        try:
            upgrade()
            print("✓ Migrations applied successfully")
        except Exception as e:
            print(f"✗ Error applying migrations: {e}")
            sys.exit(1)


def rollback_migration():
    """Rollback the last migration"""
    with app.app_context():
        try:
            downgrade()
            print("✓ Migration rolled back successfully")
        except Exception as e:
            print(f"✗ Error rolling back migration: {e}")
            sys.exit(1)


if __name__ == '__main__':
    if len(sys.argv) < 2:
        print("Usage: python migrations_setup.py [init|migrate|upgrade|downgrade]")
        sys.exit(1)
    
    command = sys.argv[1]
    
    if command == 'init':
        init_migrations()
    elif command == 'migrate':
        message = sys.argv[2] if len(sys.argv) > 2 else "Auto migration"
        create_migration(message)
    elif command == 'upgrade':
        apply_migrations()
    elif command == 'downgrade':
        rollback_migration()
    else:
        print(f"Unknown command: {command}")
        print("Available commands: init, migrate, upgrade, downgrade")
        sys.exit(1)
