"""
数据库示例数据初始化脚本

此脚本用于创建示例数据，包括：
- 管理员账户
- 示例教师
- 课程类别
- 示例课程
- 示例学生账户

使用方法：
1. 确保数据库已创建并迁移完成
2. 运行: python init_sample_data.py
"""

import os
import sys
from datetime import datetime

# 添加项目根目录到 Python 路径
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))

from app import create_app, db
from app.config import config
from app.models.user import User
from app.models.teacher import Teacher
from app.models.category import CourseCategory
from app.models.course import Course
from app.models.enrollment import Enrollment


def init_admin_account():
    """创建默认管理员账户"""
    print("\n=== 创建管理员账户 ===")
    
    # 检查管理员是否已存在
    admin = User.query.filter_by(username='admin').first()
    if admin:
        print("✓ 管理员账户已存在")
        return admin
    
    # 创建管理员
    admin = User(
        username='admin',
        email='admin@example.com',
        full_name='系统管理员',
        role='admin'
    )
    admin.set_password('admin123')
    
    db.session.add(admin)
    db.session.commit()
    
    print("✓ 管理员账户创建成功")
    print("  用户名: admin")
    print("  密码: admin123")
    print("  ⚠️  请在首次登录后立即修改密码！")
    
    return admin


def init_sample_students():
    """创建示例学生账户"""
    print("\n=== 创建示例学生账户 ===")
    
    students_data = [
        {'username': 'student1', 'email': 'student1@example.com', 'full_name': '张三', 'password': 'student123'},
        {'username': 'student2', 'email': 'student2@example.com', 'full_name': '李四', 'password': 'student123'},
        {'username': 'student3', 'email': 'student3@example.com', 'full_name': '王五', 'password': 'student123'},
        {'username': 'student4', 'email': 'student4@example.com', 'full_name': '赵六', 'password': 'student123'},
        {'username': 'student5', 'email': 'student5@example.com', 'full_name': '钱七', 'password': 'student123'},
    ]
    
    students = []
    for data in students_data:
        # 检查学生是否已存在
        student = User.query.filter_by(username=data['username']).first()
        if student:
            print(f"✓ 学生 {data['username']} 已存在")
            students.append(student)
            continue
        
        # 创建学生
        student = User(
            username=data['username'],
            email=data['email'],
            full_name=data['full_name'],
            role='student'
        )
        student.set_password(data['password'])
        
        db.session.add(student)
        students.append(student)
        print(f"✓ 创建学生: {data['username']} ({data['full_name']})")
    
    db.session.commit()
    print(f"✓ 共创建 {len(students_data)} 个学生账户")
    print("  默认密码: student123")
    
    return students


def init_teachers():
    """创建示例教师"""
    print("\n=== 创建示例教师 ===")
    
    teachers_data = [
        {
            'name': '李明教授',
            'email': 'liming@example.com',
            'phone': '13800138001',
            'department': '计算机科学系',
            'title': '教授',
            'bio': '计算机科学博士，专注于人工智能和机器学习研究，发表论文50余篇。'
        },
        {
            'name': '王芳副教授',
            'email': 'wangfang@example.com',
            'phone': '13800138002',
            'department': '数学系',
            'title': '副教授',
            'bio': '数学博士，研究方向为应用数学和数据分析。'
        },
        {
            'name': '张伟讲师',
            'email': 'zhangwei@example.com',
            'phone': '13800138003',
            'department': '物理系',
            'title': '讲师',
            'bio': '物理学硕士，擅长实验物理和理论物理教学。'
        },
        {
            'name': '刘洋教授',
            'email': 'liuyang@example.com',
            'phone': '13800138004',
            'department': '经济学系',
            'title': '教授',
            'bio': '经济学博士，专注于宏观经济和金融市场研究。'
        },
        {
            'name': '陈静副教授',
            'email': 'chenjing@example.com',
            'phone': '13800138005',
            'department': '外语系',
            'title': '副教授',
            'bio': '英语语言文学博士，研究方向为跨文化交际。'
        },
    ]
    
    teachers = []
    for data in teachers_data:
        # 检查教师是否已存在
        teacher = Teacher.query.filter_by(email=data['email']).first()
        if teacher:
            print(f"✓ 教师 {data['name']} 已存在")
            teachers.append(teacher)
            continue
        
        # 创建教师
        teacher = Teacher(**data)
        db.session.add(teacher)
        teachers.append(teacher)
        print(f"✓ 创建教师: {data['name']} ({data['department']})")
    
    db.session.commit()
    print(f"✓ 共创建 {len(teachers_data)} 位教师")
    
    return teachers


def init_categories():
    """创建课程类别"""
    print("\n=== 创建课程类别 ===")
    
    categories_data = [
        {'name': '计算机科学', 'description': '计算机科学与技术相关课程'},
        {'name': '数学', 'description': '数学及应用数学相关课程'},
        {'name': '物理', 'description': '物理学相关课程'},
        {'name': '经济学', 'description': '经济学与金融相关课程'},
        {'name': '外语', 'description': '外语语言学习课程'},
        {'name': '通识教育', 'description': '通识教育和素质教育课程'},
    ]
    
    categories = []
    for data in categories_data:
        # 检查类别是否已存在
        category = CourseCategory.query.filter_by(name=data['name']).first()
        if category:
            print(f"✓ 类别 {data['name']} 已存在")
            categories.append(category)
            continue
        
        # 创建类别
        category = CourseCategory(**data)
        db.session.add(category)
        categories.append(category)
        print(f"✓ 创建类别: {data['name']}")
    
    db.session.commit()
    print(f"✓ 共创建 {len(categories_data)} 个课程类别")
    
    return categories


def init_courses(teachers, categories):
    """创建示例课程"""
    print("\n=== 创建示例课程 ===")
    
    # 确保有足够的教师和类别
    if not teachers or not categories:
        print("✗ 需要先创建教师和类别")
        return []
    
    courses_data = [
        {
            'code': 'CS101',
            'name': '计算机科学导论',
            'description': '介绍计算机科学的基本概念、编程基础和算法思维。适合零基础学生。',
            'credits': 3,
            'capacity': 50,
            'teacher_id': teachers[0].id,
            'category_id': categories[0].id,
            'schedule': '周一、周三 9:00-10:30',
            'location': '教学楼 A101',
            'status': 'active'
        },
        {
            'code': 'CS201',
            'name': '数据结构与算法',
            'description': '深入学习常用数据结构和算法，培养算法设计和分析能力。',
            'credits': 4,
            'capacity': 40,
            'teacher_id': teachers[0].id,
            'category_id': categories[0].id,
            'schedule': '周二、周四 10:00-11:30',
            'location': '教学楼 A102',
            'status': 'active'
        },
        {
            'code': 'MATH101',
            'name': '高等数学 I',
            'description': '学习微积分基础知识，包括极限、导数、积分等内容。',
            'credits': 4,
            'capacity': 60,
            'teacher_id': teachers[1].id,
            'category_id': categories[1].id,
            'schedule': '周一、周三、周五 8:00-9:30',
            'location': '教学楼 B201',
            'status': 'active'
        },
        {
            'code': 'MATH201',
            'name': '线性代数',
            'description': '学习向量空间、矩阵理论、线性变换等内容。',
            'credits': 3,
            'capacity': 50,
            'teacher_id': teachers[1].id,
            'category_id': categories[1].id,
            'schedule': '周二、周四 14:00-15:30',
            'location': '教学楼 B202',
            'status': 'active'
        },
        {
            'code': 'PHY101',
            'name': '大学物理 I',
            'description': '学习力学、热学基础知识，培养物理思维和实验能力。',
            'credits': 4,
            'capacity': 45,
            'teacher_id': teachers[2].id,
            'category_id': categories[2].id,
            'schedule': '周一、周三 14:00-15:30',
            'location': '教学楼 C301',
            'status': 'active'
        },
        {
            'code': 'ECON101',
            'name': '微观经济学',
            'description': '学习市场供需、消费者行为、企业理论等微观经济学基础。',
            'credits': 3,
            'capacity': 55,
            'teacher_id': teachers[3].id,
            'category_id': categories[3].id,
            'schedule': '周二、周四 9:00-10:30',
            'location': '教学楼 D401',
            'status': 'active'
        },
        {
            'code': 'ECON201',
            'name': '宏观经济学',
            'description': '学习国民收入、通货膨胀、失业、经济增长等宏观经济问题。',
            'credits': 3,
            'capacity': 55,
            'teacher_id': teachers[3].id,
            'category_id': categories[3].id,
            'schedule': '周一、周三 10:00-11:30',
            'location': '教学楼 D402',
            'status': 'active'
        },
        {
            'code': 'ENG101',
            'name': '大学英语 I',
            'description': '提高英语听说读写综合能力，学习实用英语表达。',
            'credits': 3,
            'capacity': 40,
            'teacher_id': teachers[4].id,
            'category_id': categories[4].id,
            'schedule': '周一、周三、周五 10:00-11:00',
            'location': '教学楼 E501',
            'status': 'active'
        },
        {
            'code': 'GE101',
            'name': '批判性思维',
            'description': '培养逻辑思维和批判性分析能力，学习论证和推理方法。',
            'credits': 2,
            'capacity': 60,
            'teacher_id': teachers[0].id,
            'category_id': categories[5].id,
            'schedule': '周五 14:00-16:00',
            'location': '教学楼 F601',
            'status': 'active'
        },
        {
            'code': 'GE102',
            'name': '科学史',
            'description': '了解科学发展历程，学习科学方法和科学精神。',
            'credits': 2,
            'capacity': 50,
            'teacher_id': teachers[2].id,
            'category_id': categories[5].id,
            'schedule': '周四 16:00-18:00',
            'location': '教学楼 F602',
            'status': 'active'
        },
    ]
    
    courses = []
    for data in courses_data:
        # 检查课程是否已存在
        course = Course.query.filter_by(code=data['code']).first()
        if course:
            print(f"✓ 课程 {data['code']} 已存在")
            courses.append(course)
            continue
        
        # 创建课程
        course = Course(**data)
        db.session.add(course)
        courses.append(course)
        print(f"✓ 创建课程: {data['code']} - {data['name']}")
    
    db.session.commit()
    print(f"✓ 共创建 {len(courses_data)} 门课程")
    
    return courses


def init_sample_enrollments(students, courses):
    """创建示例选课记录"""
    print("\n=== 创建示例选课记录 ===")
    
    if not students or not courses:
        print("✗ 需要先创建学生和课程")
        return []
    
    # 为每个学生随机选择 2-4 门课程
    enrollments_data = [
        # 学生1选课
        {'user_id': students[0].id, 'course_id': courses[0].id},
        {'user_id': students[0].id, 'course_id': courses[2].id},
        {'user_id': students[0].id, 'course_id': courses[7].id},
        
        # 学生2选课
        {'user_id': students[1].id, 'course_id': courses[1].id},
        {'user_id': students[1].id, 'course_id': courses[3].id},
        {'user_id': students[1].id, 'course_id': courses[4].id},
        {'user_id': students[1].id, 'course_id': courses[8].id},
        
        # 学生3选课
        {'user_id': students[2].id, 'course_id': courses[0].id},
        {'user_id': students[2].id, 'course_id': courses[5].id},
        {'user_id': students[2].id, 'course_id': courses[7].id},
        
        # 学生4选课
        {'user_id': students[3].id, 'course_id': courses[2].id},
        {'user_id': students[3].id, 'course_id': courses[4].id},
        {'user_id': students[3].id, 'course_id': courses[6].id},
        
        # 学生5选课
        {'user_id': students[4].id, 'course_id': courses[1].id},
        {'user_id': students[4].id, 'course_id': courses[3].id},
        {'user_id': students[4].id, 'course_id': courses[9].id},
    ]
    
    enrollments = []
    for data in enrollments_data:
        # 检查选课记录是否已存在
        enrollment = Enrollment.query.filter_by(
            user_id=data['user_id'],
            course_id=data['course_id']
        ).first()
        
        if enrollment:
            continue
        
        # 创建选课记录
        enrollment = Enrollment(**data)
        db.session.add(enrollment)
        enrollments.append(enrollment)
    
    db.session.commit()
    print(f"✓ 共创建 {len(enrollments)} 条选课记录")
    
    return enrollments


def main():
    """主函数"""
    print("=" * 60)
    print("在线选课系统 - 数据库示例数据初始化")
    print("=" * 60)
    
    # 获取环境配置
    env = os.getenv('FLASK_ENV', 'development')
    app = create_app(config[env])
    
    with app.app_context():
        try:
            # 1. 创建管理员账户
            admin = init_admin_account()
            
            # 2. 创建示例学生
            students = init_sample_students()
            
            # 3. 创建教师
            teachers = init_teachers()
            
            # 4. 创建课程类别
            categories = init_categories()
            
            # 5. 创建课程
            courses = init_courses(teachers, categories)
            
            # 6. 创建选课记录
            enrollments = init_sample_enrollments(students, courses)
            
            print("\n" + "=" * 60)
            print("✓ 数据初始化完成！")
            print("=" * 60)
            print("\n账户信息：")
            print("  管理员: admin / admin123")
            print("  学生: student1-5 / student123")
            print("\n⚠️  重要提示：")
            print("  1. 请在首次登录后立即修改默认密码")
            print("  2. 这些是示例数据，仅用于开发和测试")
            print("  3. 生产环境请删除或修改这些默认账户")
            print("=" * 60)
            
        except Exception as e:
            print(f"\n✗ 初始化失败: {e}")
            import traceback
            traceback.print_exc()
            sys.exit(1)


if __name__ == '__main__':
    main()
