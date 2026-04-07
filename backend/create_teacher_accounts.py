"""
创建教师用户账户脚本 - 任务 19.2

这个脚本为现有教师创建用户账户:
1. 查找所有没有关联用户账户的教师
2. 为每个教师创建用户账户
3. 设置默认密码
4. 建立用户-教师关联
5. 生成账户信息报告
"""
import os
import sys
from datetime import datetime
from werkzeug.security import generate_password_hash
from app import create_app, db
from app.config import config
from app.models.user import User
from app.models.teacher import Teacher

# Get environment
env = os.getenv('FLASK_ENV', 'development')
app = create_app(config[env])

# 默认密码
DEFAULT_PASSWORD = 'Teacher123!'


def find_teachers_without_accounts():
    """查找没有用户账户的教师"""
    print("\n" + "="*60)
    print("步骤 1: 查找没有用户账户的教师")
    print("="*60)
    
    with app.app_context():
        try:
            # 查询所有教师
            all_teachers = Teacher.query.all()
            print(f"\n总教师数: {len(all_teachers)}")
            
            # 查找没有用户账户的教师
            teachers_without_accounts = [t for t in all_teachers if t.user_id is None]
            print(f"没有用户账户的教师: {len(teachers_without_accounts)}")
            
            if teachers_without_accounts:
                print("\n教师列表:")
                for teacher in teachers_without_accounts:
                    print(f"  - ID: {teacher.id}, 姓名: {teacher.name}, 邮箱: {teacher.email}")
            
            return teachers_without_accounts
            
        except Exception as e:
            print(f"✗ 查询失败: {e}")
            return []


def generate_username(teacher):
    """为教师生成用户名"""
    # 使用教师邮箱的用户名部分
    if teacher.email:
        username = teacher.email.split('@')[0]
    else:
        # 如果没有邮箱，使用teacher_id
        username = f"teacher_{teacher.id}"
    
    # 检查用户名是否已存在
    with app.app_context():
        existing = User.query.filter_by(username=username).first()
        if existing:
            # 如果存在，添加数字后缀
            counter = 1
            while True:
                new_username = f"{username}_{counter}"
                if not User.query.filter_by(username=new_username).first():
                    return new_username
                counter += 1
        return username


def create_user_account(teacher, password=DEFAULT_PASSWORD):
    """为教师创建用户账户"""
    try:
        # 生成用户名
        username = generate_username(teacher)
        
        # 使用教师邮箱或生成一个
        email = teacher.email if teacher.email else f"{username}@example.com"
        
        # 创建用户
        user = User(
            username=username,
            email=email,
            password_hash=generate_password_hash(password),
            role='teacher',
            full_name=teacher.name
        )
        
        db.session.add(user)
        db.session.flush()  # 获取user.id
        
        # 关联教师
        teacher.user_id = user.id
        
        db.session.commit()
        
        return user, username, password
        
    except Exception as e:
        db.session.rollback()
        raise e


def create_accounts_for_teachers(teachers):
    """为教师列表创建用户账户"""
    print("\n" + "="*60)
    print("步骤 2: 创建用户账户")
    print("="*60)
    
    if not teachers:
        print("\n没有需要创建账户的教师")
        return []
    
    created_accounts = []
    
    with app.app_context():
        for i, teacher in enumerate(teachers, 1):
            try:
                print(f"\n[{i}/{len(teachers)}] 为教师 {teacher.name} 创建账户...")
                
                user, username, password = create_user_account(teacher)
                
                created_accounts.append({
                    'teacher_id': teacher.id,
                    'teacher_name': teacher.name,
                    'teacher_email': teacher.email,
                    'user_id': user.id,
                    'username': username,
                    'password': password,
                    'email': user.email
                })
                
                print(f"  ✓ 用户名: {username}")
                print(f"  ✓ 邮箱: {user.email}")
                print(f"  ✓ 密码: {password}")
                
            except Exception as e:
                print(f"  ✗ 创建失败: {e}")
                continue
    
    return created_accounts


def generate_report(created_accounts):
    """生成账户信息报告"""
    print("\n" + "="*60)
    print("步骤 3: 生成账户信息报告")
    print("="*60)
    
    if not created_accounts:
        print("\n没有创建新账户")
        return None
    
    timestamp = datetime.now().strftime('%Y%m%d_%H%M%S')
    report_file = f"teacher_accounts_{timestamp}.txt"
    
    try:
        with open(report_file, 'w', encoding='utf-8') as f:
            f.write("="*60 + "\n")
            f.write("教师用户账户信息\n")
            f.write("="*60 + "\n")
            f.write(f"生成时间: {datetime.now().strftime('%Y-%m-%d %H:%M:%S')}\n")
            f.write(f"创建账户数: {len(created_accounts)}\n")
            f.write("="*60 + "\n\n")
            
            for i, account in enumerate(created_accounts, 1):
                f.write(f"{i}. 教师: {account['teacher_name']}\n")
                f.write(f"   教师ID: {account['teacher_id']}\n")
                f.write(f"   教师邮箱: {account['teacher_email']}\n")
                f.write(f"   用户ID: {account['user_id']}\n")
                f.write(f"   用户名: {account['username']}\n")
                f.write(f"   密码: {account['password']}\n")
                f.write(f"   登录邮箱: {account['email']}\n")
                f.write("\n")
            
            f.write("="*60 + "\n")
            f.write("重要提示:\n")
            f.write("1. 请妥善保管此文件，包含敏感信息\n")
            f.write("2. 请通知教师修改默认密码\n")
            f.write("3. 教师可以使用用户名或邮箱登录\n")
            f.write("="*60 + "\n")
        
        print(f"\n✓ 报告已生成: {report_file}")
        return report_file
        
    except Exception as e:
        print(f"✗ 报告生成失败: {e}")
        return None


def display_summary(created_accounts):
    """显示摘要信息"""
    print("\n" + "="*60)
    print("账户创建摘要")
    print("="*60)
    
    if not created_accounts:
        print("\n没有创建新账户")
        return
    
    print(f"\n成功创建 {len(created_accounts)} 个教师账户\n")
    
    print("账户列表:")
    for account in created_accounts:
        print(f"  • {account['teacher_name']}")
        print(f"    用户名: {account['username']}")
        print(f"    密码: {account['password']}")
        print()


def verify_accounts():
    """验证账户创建"""
    print("\n" + "="*60)
    print("步骤 4: 验证账户创建")
    print("="*60)
    
    with app.app_context():
        try:
            # 统计教师用户
            teacher_users = User.query.filter_by(role='teacher').all()
            print(f"\n教师用户总数: {len(teacher_users)}")
            
            # 统计关联的教师
            linked_teachers = Teacher.query.filter(Teacher.user_id.isnot(None)).all()
            print(f"已关联用户的教师: {len(linked_teachers)}")
            
            # 统计未关联的教师
            unlinked_teachers = Teacher.query.filter(Teacher.user_id.is_(None)).all()
            print(f"未关联用户的教师: {len(unlinked_teachers)}")
            
            if unlinked_teachers:
                print("\n未关联的教师:")
                for teacher in unlinked_teachers:
                    print(f"  - ID: {teacher.id}, 姓名: {teacher.name}")
            
            # 验证关联关系
            print("\n验证关联关系...")
            for teacher in linked_teachers[:5]:  # 只显示前5个
                user = User.query.get(teacher.user_id)
                if user:
                    print(f"  ✓ 教师 {teacher.name} -> 用户 {user.username}")
                else:
                    print(f"  ✗ 教师 {teacher.name} 的用户不存在")
            
            if len(linked_teachers) > 5:
                print(f"  ... 还有 {len(linked_teachers) - 5} 个关联")
            
            print("\n✓ 验证完成")
            return True
            
        except Exception as e:
            print(f"✗ 验证失败: {e}")
            return False


def send_notifications(created_accounts):
    """发送账户信息通知（模拟）"""
    print("\n" + "="*60)
    print("步骤 5: 发送账户信息通知")
    print("="*60)
    
    if not created_accounts:
        print("\n没有需要通知的账户")
        return
    
    print("\n注意: 这是模拟通知，实际部署时需要实现邮件发送功能\n")
    
    for account in created_accounts:
        print(f"发送通知给: {account['teacher_name']} ({account['teacher_email']})")
        print(f"  主题: 您的教师账户已创建")
        print(f"  内容:")
        print(f"    用户名: {account['username']}")
        print(f"    临时密码: {account['password']}")
        print(f"    登录地址: http://localhost:5173")
        print(f"    请首次登录后修改密码")
        print()
    
    print("✓ 通知发送完成（模拟）")


def main():
    """主函数"""
    print("\n" + "="*60)
    print("创建教师用户账户脚本")
    print("="*60)
    print(f"环境: {env}")
    print(f"数据库: {app.config['SQLALCHEMY_DATABASE_URI']}")
    print(f"默认密码: {DEFAULT_PASSWORD}")
    
    # 步骤1: 查找没有账户的教师
    teachers = find_teachers_without_accounts()
    
    if not teachers:
        print("\n" + "="*60)
        print("✓ 所有教师都已有用户账户！")
        print("="*60)
        verify_accounts()
        return True
    
    # 确认创建
    print("\n" + "="*60)
    response = input(f"\n是否为这 {len(teachers)} 个教师创建用户账户? (y/n): ")
    if response.lower() != 'y':
        print("已取消")
        return False
    
    # 步骤2: 创建账户
    created_accounts = create_accounts_for_teachers(teachers)
    
    if not created_accounts:
        print("\n✗ 没有成功创建任何账户")
        return False
    
    # 步骤3: 生成报告
    report_file = generate_report(created_accounts)
    
    # 步骤4: 验证
    verify_accounts()
    
    # 步骤5: 发送通知（模拟）
    send_notifications(created_accounts)
    
    # 显示摘要
    display_summary(created_accounts)
    
    print("\n" + "="*60)
    print("✓ 教师账户创建完成！")
    print("="*60)
    
    if report_file:
        print(f"\n账户信息已保存到: {report_file}")
        print("请妥善保管此文件并通知教师")
    
    print("\n下一步:")
    print("1. 通知教师使用新账户登录")
    print("2. 提醒教师首次登录后修改密码")
    print("3. 测试教师功能是否正常工作")
    
    return True


if __name__ == '__main__':
    try:
        success = main()
        sys.exit(0 if success else 1)
    except KeyboardInterrupt:
        print("\n\n操作已取消")
        sys.exit(1)
    except Exception as e:
        print(f"\n✗ 发生错误: {e}")
        import traceback
        traceback.print_exc()
        sys.exit(1)
