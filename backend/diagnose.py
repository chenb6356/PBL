"""
诊断脚本 - 检查数据库连接和表结构
"""
import sys
import os

# 添加当前目录到 Python 路径
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))

from app import create_app, db
from app.models.user import User
from app.models.category import CourseCategory
from app.models.teacher import Teacher
from app.models.course import Course
from app.models.enrollment import Enrollment

def diagnose():
    """运行诊断检查"""
    print("=" * 60)
    print("数据库诊断")
    print("=" * 60)
    
    app = create_app()
    
    with app.app_context():
        try:
            # 检查数据库连接
            print("\n[1/5] 检查数据库连接...")
            db.engine.connect()
            print("✓ 数据库连接成功")
            
            # 检查表是否存在
            print("\n[2/5] 检查数据库表...")
            from sqlalchemy import inspect
            inspector = inspect(db.engine)
            tables = inspector.get_table_names()
            
            required_tables = ['users', 'course_categories', 'teachers', 'courses', 'enrollments']
            for table in required_tables:
                if table in tables:
                    print(f"✓ 表 '{table}' 存在")
                else:
                    print(f"✗ 表 '{table}' 不存在")
            
            # 检查用户数量
            print("\n[3/5] 检查数据...")
            user_count = User.query.count()
            print(f"✓ 用户数量: {user_count}")
            
            category_count = CourseCategory.query.count()
            print(f"✓ 课程类别数量: {category_count}")
            
            teacher_count = Teacher.query.count()
            print(f"✓ 教师数量: {teacher_count}")
            
            course_count = Course.query.count()
            print(f"✓ 课程数量: {course_count}")
            
            enrollment_count = Enrollment.query.count()
            print(f"✓ 选课记录数量: {enrollment_count}")
            
            # 测试查询
            print("\n[4/5] 测试查询...")
            users = User.query.all()
            print(f"✓ 成功查询 {len(users)} 个用户")
            
            categories = CourseCategory.query.all()
            print(f"✓ 成功查询 {len(categories)} 个类别")
            
            teachers = Teacher.query.all()
            print(f"✓ 成功查询 {len(teachers)} 个教师")
            
            # 测试 to_dict 方法
            print("\n[5/5] 测试 to_dict 方法...")
            if users:
                user_dict = users[0].to_dict()
                print(f"✓ User.to_dict() 工作正常: {user_dict.get('username')}")
            
            if categories:
                category_dict = categories[0].to_dict()
                print(f"✓ CourseCategory.to_dict() 工作正常: {category_dict.get('name')}")
            
            if teachers:
                teacher_dict = teachers[0].to_dict()
                print(f"✓ Teacher.to_dict() 工作正常: {teacher_dict.get('name')}")
            
            print("\n" + "=" * 60)
            print("✓ 所有诊断检查通过！")
            print("=" * 60)
            
        except Exception as e:
            print(f"\n✗ 错误: {str(e)}")
            import traceback
            traceback.print_exc()
            return False
    
    return True

if __name__ == "__main__":
    success = diagnose()
    sys.exit(0 if success else 1)
