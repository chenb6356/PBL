"""
自动创建教师用户账户脚本 - 任务 19.2

这个脚本自动为现有教师创建用户账户（无需交互）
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


def create_teacher_accounts():
    """为所有没有用户账户的教师创建账户"""
    print("\n" + "="*60)
    print("自动创建教师用户账户")
    print("="*60)
    
    with app.app_context():
        try:
            # 查找所有没有用户账户的教师
            teachers = Teacher.query.filter(Teacher.user_id.is_(None)).all()
            
            print(f"\n找到 {len(teachers)} 个没有用户账户的教师")
            
            if not teachers:
                print("✓ 所有教师都已有用户账户")
                return []
            
            created_accounts = []
            
            for i, teacher in enumerate(teachers, 1):
                try:
                    print(f"\n[{i}/{len(teachers)}] 创建账户: {teacher.name}")
                    
                    # 生成用户名
                    if teacher.email:
                        username = teacher.email.split('@')[0]
                    else:
                        username = f"teacher_{teacher.id}"
                    
                    # 检查用户名是否已存在
                    counter = 0
                    original_username = username
                    while User.query.filter_by(username=username).first():
                        counter += 1
                        username = f"{original_username}_{counter}"
                    
                    # 使用教师邮箱或生成一个
                    email = teacher.email if teacher.email else f"{username}@example.com"
                    
                    # 创建用户
                    user = User(
                        username=username,
                        email=email,
                        password_hash=generate_password_hash(DEFAULT_PASSWORD),
                        role='teacher',
                        full_name=teacher.name
                    )
                    
                    db.session.add(user)
                    db.session.flush()
                    
                    # 关联教师
                    teacher.user_id = user.id
                    
                    db.session.commit()
                    
                    created_accounts.append({
                        'teacher_id': teacher.id,
                        'teacher_name': teacher.name,
                        'teacher_email': teacher.email,
                        'user_id': user.id,
                        'username': username,
                        'password': DEFAULT_PASSWORD,
                        'email': user.email
                    })
                    
                    print(f"  ✓ 用户名: {username}")
                    print(f"  ✓ 邮箱: {user.email}")
                    
                except Exception as e:
                    db.session.rollback()
                    print(f"  ✗ 失败: {e}")
                    continue
            
            return created_accounts
            
        except Exception as e:
            print(f"✗ 错误: {e}")
            return []


def generate_report(created_accounts):
    """生成账户信息报告"""
    if not created_accounts:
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
                f.write(f"   用户ID: {account['user_id']}\n")
                f.write(f"   用户名: {account['username']}\n")
                f.write(f"   密码: {account['password']}\n")
                f.write(f"   邮箱: {account['email']}\n")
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


def verify_accounts():
    """验证账户创建"""
    print("\n" + "="*60)
    print("验证账户创建")
    print("="*60)
    
    with app.app_context():
        try:
            # 统计
            teacher_users = User.query.filter_by(role='teacher').all()
            linked_teachers = Teacher.query.filter(Teacher.user_id.isnot(None)).all()
            unlinked_teachers = Teacher.query.filter(Teacher.user_id.is_(None)).all()
            
            print(f"\n教师用户总数: {len(teacher_users)}")
            print(f"已关联用户的教师: {len(linked_teachers)}")
            print(f"未关联用户的教师: {len(unlinked_teachers)}")
            
            if unlinked_teachers:
                print("\n⚠ 仍有未关联的教师:")
                for teacher in unlinked_teachers:
                    print(f"  - ID: {teacher.id}, 姓名: {teacher.name}")
            else:
                print("\n✓ 所有教师都已关联用户账户")
            
            return True
            
        except Exception as e:
            print(f"✗ 验证失败: {e}")
            return False


def main():
    """主函数"""
    print("\n" + "="*60)
    print("教师账户自动创建脚本")
    print("="*60)
    print(f"环境: {env}")
    print(f"默认密码: {DEFAULT_PASSWORD}")
    
    # 创建账户
    created_accounts = create_teacher_accounts()
    
    if created_accounts:
        print(f"\n✓ 成功创建 {len(created_accounts)} 个账户")
        
        # 生成报告
        report_file = generate_report(created_accounts)
        
        # 显示账户信息
        print("\n" + "="*60)
        print("创建的账户:")
        print("="*60)
        for account in created_accounts:
            print(f"\n教师: {account['teacher_name']}")
            print(f"  用户名: {account['username']}")
            print(f"  密码: {account['password']}")
            print(f"  邮箱: {account['email']}")
        
        if report_file:
            print(f"\n账户信息已保存到: {report_file}")
    
    # 验证
    verify_accounts()
    
    print("\n" + "="*60)
    print("✓ 完成")
    print("="*60)
    
    return True


if __name__ == '__main__':
    try:
        success = main()
        sys.exit(0 if success else 1)
    except Exception as e:
        print(f"\n✗ 发生错误: {e}")
        import traceback
        traceback.print_exc()
        sys.exit(1)
