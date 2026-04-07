"""
配置数据库连接
"""

import pymysql
import os

print("="*60)
print("数据库配置向导")
print("="*60)

# 获取当前配置
env_file = "backend/.env"
current_password = "123456"

print(f"\n当前配置:")
print(f"  主机: localhost")
print(f"  端口: 3306")
print(f"  用户: root")
print(f"  密码: {current_password}")

print("\n请输入你的 MySQL root 密码:")
print("(如果密码为空，直接按 Enter)")
password = input("密码: ").strip()

if not password:
    password = ""
    print("使用空密码")

# 测试连接
print("\n测试数据库连接...")
try:
    connection = pymysql.connect(
        host='localhost',
        user='root',
        password=password,
        charset='utf8mb4'
    )
    print("✓ 数据库连接成功！")
    connection.close()
    
    # 更新 .env 文件
    print("\n更新配置文件...")
    with open(env_file, 'r', encoding='utf-8') as f:
        content = f.read()
    
    # 替换密码
    old_url = f"mysql+pymysql://root:{current_password}@localhost:3306"
    new_url = f"mysql+pymysql://root:{password}@localhost:3306"
    content = content.replace(old_url, new_url)
    
    with open(env_file, 'w', encoding='utf-8') as f:
        f.write(content)
    
    print("✓ 配置文件已更新")
    print("\n" + "="*60)
    print("配置完成！")
    print("="*60)
    print("\n下一步:")
    print("  python setup_database.py")
    
except pymysql.err.OperationalError as e:
    print(f"✗ 连接失败: {e}")
    print("\n请检查:")
    print("  1. MySQL 服务是否运行 (MySQL80)")
    print("  2. 密码是否正确")
    print("  3. root 用户是否有权限")
except Exception as e:
    print(f"✗ 错误: {e}")
