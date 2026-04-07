"""
完整的数据库设置脚本
"""

import os
import sys
import subprocess

def run_cmd(command, cwd=None):
    """运行命令"""
    try:
        result = subprocess.run(
            command,
            cwd=cwd,
            shell=True,
            capture_output=True,
            text=True,
            encoding='gbk',
            errors='ignore'
        )
        return result.returncode == 0, result.stdout, result.stderr
    except Exception as e:
        return False, "", str(e)

print("="*60)
print("数据库设置")
print("="*60)

backend_dir = "backend"
venv_python = os.path.join(backend_dir, "venv", "Scripts", "python.exe")

# 检查虚拟环境是否存在
if not os.path.exists(venv_python):
    print(f"\n✗ 错误: 虚拟环境不存在")
    print(f"  期望路径: {venv_python}")
    print("\n请先创建虚拟环境:")
    print("  cd backend")
    print("  python -m venv venv")
    print("  venv\\Scripts\\activate")
    print("  pip install -r requirements.txt")
    sys.exit(1)

python_cmd = venv_python

# 1. 创建数据库
print("\n[1/5] 创建数据库...")
success, stdout, stderr = run_cmd(f'"{python_cmd}" setup_test_db.py', cwd=backend_dir)
print(stdout)
if "成功" in stdout:
    print("✓ 数据库创建成功")
elif "已存在" in stdout:
    print("✓ 数据库已存在")
else:
    print("✗ 数据库创建失败")
    print(stderr)
    print("\n请先运行: python configure_database.py")
    sys.exit(1)

# 2. 初始化迁移
print("\n[2/5] 初始化迁移...")
migrations_dir = os.path.join(backend_dir, "migrations")
if not os.path.exists(migrations_dir):
    success, stdout, stderr = run_cmd(f'"{python_cmd}" migrations_setup.py init', cwd=backend_dir)
    if success:
        print("✓ 迁移初始化成功")
    else:
        print(f"✗ 失败: {stderr}")
        sys.exit(1)
else:
    print("✓ 迁移目录已存在")

# 3. 创建迁移
print("\n[3/5] 创建迁移...")
success, stdout, stderr = run_cmd(f'"{python_cmd}" migrations_setup.py migrate "Initial migration"', cwd=backend_dir)
if "Generating" in stdout or "migrations" in stdout:
    print("✓ 迁移创建成功")
else:
    print("⚠ 迁移可能已存在")

# 4. 应用迁移
print("\n[4/5] 应用迁移...")
success, stdout, stderr = run_cmd(f'"{python_cmd}" migrations_setup.py upgrade', cwd=backend_dir)
if success or "Running upgrade" in stdout:
    print("✓ 迁移应用成功")
    print("✓ 数据库表已创建")
else:
    print(f"✗ 失败: {stderr}")
    sys.exit(1)

# 5. 创建管理员
print("\n[5/5] 创建管理员账户...")
success, stdout, stderr = run_cmd(f'"{python_cmd}" create_admin.py', cwd=backend_dir)
print(stdout)
if "成功" in stdout or "已存在" in stdout:
    print("✓ 管理员账户就绪")

print("\n" + "="*60)
print("✓ 数据库设置完成！")
print("="*60)
print("\n管理员账户:")
print("  用户名: admin")
print("  密码: admin123")
print("\n可选: 创建示例数据")
print("  cd backend")
print("  venv\\Scripts\\activate")
print("  python init_sample_data.py")
print("\n启动后端:")
print("  cd backend")
print("  venv\\Scripts\\activate")
print("  python run.py")
print("="*60)
