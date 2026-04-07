"""
创建管理员账户脚本

此脚本用于创建或重置管理员账户。

使用方法：
1. 基本用法（使用默认密码）:
   python create_admin.py

2. 指定用户名和密码:
   python create_admin.py --username admin --password your_password

3. 交互式创建:
   python create_admin.py --interactive
"""

import os
import sys
import argparse
import getpass

# 添加项目根目录到 Python 路径
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))

from app import create_app, db
from app.config import config
from app.models.user import User


def create_admin(username='admin', password='admin123', email='admin@example.com', full_name='系统管理员', force=False):
    """
    创建管理员账户
    
    Args:
        username: 用户名
        password: 密码
        email: 邮箱
        full_name: 全名
        force: 是否强制重置已存在的账户
    
    Returns:
        bool: 是否成功
    """
    try:
        # 检查管理员是否已存在
        admin = User.query.filter_by(username=username).first()
        
        if admin:
            if not force:
                print(f"✗ 用户名 '{username}' 已存在")
                print("  使用 --force 参数强制重置密码")
                return False
            
            # 重置密码
            admin.set_password(password)
            admin.email = email
            admin.full_name = full_name
            admin.role = 'admin'
            db.session.commit()
            
            print(f"✓ 管理员账户 '{username}' 密码已重置")
            print(f"  用户名: {username}")
            print(f"  新密码: {password}")
            print(f"  邮箱: {email}")
            return True
        
        # 创建新管理员
        admin = User(
            username=username,
            email=email,
            full_name=full_name,
            role='admin'
        )
        admin.set_password(password)
        
        db.session.add(admin)
        db.session.commit()
        
        print(f"✓ 管理员账户创建成功")
        print(f"  用户名: {username}")
        print(f"  密码: {password}")
        print(f"  邮箱: {email}")
        print(f"  全名: {full_name}")
        print("\n⚠️  请在首次登录后立即修改密码！")
        
        return True
        
    except Exception as e:
        print(f"✗ 创建管理员失败: {e}")
        db.session.rollback()
        return False


def interactive_create():
    """交互式创建管理员账户"""
    print("=" * 60)
    print("交互式创建管理员账户")
    print("=" * 60)
    
    # 获取用户输入
    username = input("请输入用户名 [admin]: ").strip() or 'admin'
    email = input("请输入邮箱 [admin@example.com]: ").strip() or 'admin@example.com'
    full_name = input("请输入全名 [系统管理员]: ").strip() or '系统管理员'
    
    # 获取密码（隐藏输入）
    while True:
        password = getpass.getpass("请输入密码（至少6个字符）: ")
        if len(password) < 6:
            print("✗ 密码长度至少为6个字符，请重新输入")
            continue
        
        password_confirm = getpass.getpass("请再次输入密码: ")
        if password != password_confirm:
            print("✗ 两次输入的密码不一致，请重新输入")
            continue
        
        break
    
    # 确认信息
    print("\n请确认以下信息：")
    print(f"  用户名: {username}")
    print(f"  邮箱: {email}")
    print(f"  全名: {full_name}")
    
    confirm = input("\n确认创建？(y/n): ").strip().lower()
    if confirm != 'y':
        print("✗ 已取消创建")
        return False
    
    return create_admin(username, password, email, full_name, force=True)


def main():
    """主函数"""
    parser = argparse.ArgumentParser(description='创建或重置管理员账户')
    parser.add_argument('--username', default='admin', help='用户名（默认: admin）')
    parser.add_argument('--password', default='admin123', help='密码（默认: admin123）')
    parser.add_argument('--email', default='admin@example.com', help='邮箱（默认: admin@example.com）')
    parser.add_argument('--full-name', default='系统管理员', help='全名（默认: 系统管理员）')
    parser.add_argument('--force', action='store_true', help='强制重置已存在的账户')
    parser.add_argument('--interactive', '-i', action='store_true', help='交互式创建')
    
    args = parser.parse_args()
    
    print("=" * 60)
    print("在线选课系统 - 管理员账户管理")
    print("=" * 60)
    print()
    
    # 获取环境配置
    env = os.getenv('FLASK_ENV', 'development')
    app = create_app(config[env])
    
    with app.app_context():
        if args.interactive:
            success = interactive_create()
        else:
            success = create_admin(
                username=args.username,
                password=args.password,
                email=args.email,
                full_name=args.full_name,
                force=args.force
            )
        
        if success:
            print("\n" + "=" * 60)
            print("✓ 操作完成")
            print("=" * 60)
            sys.exit(0)
        else:
            sys.exit(1)


if __name__ == '__main__':
    main()
