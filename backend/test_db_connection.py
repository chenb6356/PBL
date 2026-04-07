"""Test database connection"""
import pymysql
import os
from dotenv import load_dotenv

load_dotenv()

try:
    connection = pymysql.connect(
        host='localhost',
        user='root',
        password='password',
        database='course_selection_test',
        connect_timeout=5
    )
    print("✓ Database connection successful!")
    connection.close()
except Exception as e:
    print(f"✗ Database connection failed: {e}")
