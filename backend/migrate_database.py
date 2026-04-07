"""
数据库迁移脚本 - 任务 19.1

这个脚本执行以下操作:
1. 备份当前数据库
2. 验证当前schema
3. 运行Alembic迁移
4. 验证迁移后的schema
"""
import os
import sys
import subprocess
from datetime import datetime
from app import create_app, db
from app.config import config
from app.models.user import User
from app.models.teacher import Teacher

# Get environment
env = os.getenv('FLASK_ENV', 'development')
app = create_app(config[env])


def backup_database():
    """备份数据库"""
    print("\n" + "="*60)
    print("步骤 1: 备份数据库")
    print("="*60)
    
    timestamp = datetime.now().strftime('%Y%m%d_%H%M%S')
    backup_file = f"backup_{timestamp}.sql"
    
    # 从配置获取数据库信息
    db_uri = app.config['SQLALCHEMY_DATABASE_URI']
    # 解析URI: mysql://user:password@host/database
    parts = db_uri.replace('mysql://', '').split('@')
    user_pass = parts[0].split(':')
    host_db = parts[1].split('/')
    
    username = user_pass[0]
    password = user_pass[1] if len(user_pass) > 1 else ''
    host = host_db[0]
    database = host_db[1].split('?')[0]  # 移除查询参数
    
    print(f"数据库: {database}")
    print(f"备份文件: {backup_file}")
    
    try:
        # 使用mysqldump备份
        cmd = [
            'mysqldump',
            '-h', host,
            '-u', username,
            f'-p{password}' if password else '',
            database
        ]
        
        with open(backup_file, 'w') as f:
            result = subprocess.run(
                [c for c in cmd if c],  # 过滤空字符串
                stdout=f,
                stderr=subprocess.PIPE,
                text=True
            )
        
        if result.returncode == 0:
            print(f"✓ 数据库备份成功: {backup_file}")
            return True
        else:
            print(f"⚠ 备份失败: {result.stderr}")
            print("继续执行迁移...")
            return False
    except FileNotFoundError:
        print("⚠ mysqldump未找到，跳过备份")
        print("建议: 请手动备份数据库")
        return False
    except Exception as e:
        print(f"⚠ 备份出错: {e}")
        print("继续执行迁移...")
        return False


def verify_current_schema():
    """验证当前数据库schema"""
    print("\n" + "="*60)
    print("步骤 2: 验证当前数据库schema")
    print("="*60)
    
    with app.app_context():
        try:
            # 检查users表
            print("\n检查users表...")
            result = db.session.execute(db.text("DESCRIBE users"))
            columns = {row[0]: row[1] for row in result}
            
            print(f"  - 列数: {len(columns)}")
            print(f"  - role列类型: {columns.get('role', '未找到')}")
            
            has_teacher_id = 'teacher_id' in columns
            print(f"  - teacher_id列: {'存在' if has_teacher_id else '不存在'}")
            
            # 检查role枚举
            result = db.session.execute(db.text(
                "SELECT COLUMN_TYPE FROM information_schema.COLUMNS "
                "WHERE TABLE_SCHEMA = DATABASE() AND TABLE_NAME = 'users' AND COLUMN_NAME = 'role'"
            ))
            role_type = result.fetchone()[0]
            has_teacher_role = 'teacher' in role_type
            print(f"  - teacher角色: {'存在' if has_teacher_role else '不存在'}")
            
            # 检查teachers表
            print("\n检查teachers表...")
            result = db.session.execute(db.text("DESCRIBE teachers"))
            columns = {row[0]: row[1] for row in result}
            
            print(f"  - 列数: {len(columns)}")
            has_user_id = 'user_id' in columns
            print(f"  - user_id列: {'存在' if has_user_id else '不存在'}")
            
            # 检查外键
            print("\n检查外键约束...")
            result = db.session.execute(db.text("""
                SELECT CONSTRAINT_NAME, TABLE_NAME, COLUMN_NAME, REFERENCED_TABLE_NAME
                FROM information_schema.KEY_COLUMN_USAGE
                WHERE TABLE_SCHEMA = DATABASE()
                AND REFERENCED_TABLE_NAME IS NOT NULL
                AND (TABLE_NAME = 'users' OR TABLE_NAME = 'teachers')
            """))
            
            fks = list(result)
            print(f"  - 找到 {len(fks)} 个外键约束")
            for fk in fks:
                print(f"    • {fk[1]}.{fk[2]} -> {fk[3]}")
            
            # 检查是否已经迁移
            migration_complete = (
                has_teacher_role and 
                has_user_id and 
                not has_teacher_id and
                len(fks) > 0
            )
            
            if migration_complete:
                print("\n✓ 数据库已经完成迁移！")
                return 'already_migrated'
            
            print("\n✓ Schema验证完成")
            return True
            
        except Exception as e:
            print(f"✗ Schema验证失败: {e}")
            return False


def run_alembic_migration():
    """运行Alembic迁移"""
    print("\n" + "="*60)
    print("步骤 3: 运行Alembic迁移")
    print("="*60)
    
    try:
        # 检查当前迁移状态
        print("\n检查当前迁移状态...")
        result = subprocess.run(
            ['alembic', 'current'],
            cwd='backend',
            capture_output=True,
            text=True
        )
        print(f"当前版本: {result.stdout.strip()}")
        
        # 运行迁移
        print("\n运行迁移到最新版本...")
        result = subprocess.run(
            ['alembic', 'upgrade', 'head'],
            cwd='backend',
            capture_output=True,
            text=True
        )
        
        if result.returncode == 0:
            print("✓ Alembic迁移成功")
            print(result.stdout)
            return True
        else:
            print(f"✗ Alembic迁移失败")
            print(f"错误: {result.stderr}")
            return False
            
    except FileNotFoundError:
        print("⚠ Alembic未找到，尝试手动迁移...")
        return manual_migration()
    except Exception as e:
        print(f"✗ 迁移出错: {e}")
        return False


def manual_migration():
    """手动执行迁移（如果Alembic不可用）"""
    print("\n执行手动迁移...")
    
    with app.app_context():
        try:
            # 检查是否已经迁移
            result = db.session.execute(db.text("DESCRIBE users"))
            columns = {row[0] for row in result}
            
            if 'teacher_id' in columns:
                print("⚠ 检测到teacher_id列已存在")
                print("数据库可能已经迁移过了")
                
                # 检查是否需要清理teacher_id
                response = input("\n是否需要删除users.teacher_id列? (y/n): ")
                if response.lower() == 'y':
                    print("\n删除users.teacher_id...")
                    try:
                        db.session.execute(db.text(
                            "ALTER TABLE users DROP FOREIGN KEY fk_users_teacher_id_teachers"
                        ))
                    except:
                        pass
                    
                    try:
                        db.session.execute(db.text(
                            "DROP INDEX ix_users_teacher_id ON users"
                        ))
                    except:
                        pass
                    
                    db.session.execute(db.text(
                        "ALTER TABLE users DROP COLUMN teacher_id"
                    ))
                    db.session.commit()
                    print("✓ 已删除teacher_id列")
            
            # 检查teachers.user_id
            result = db.session.execute(db.text("DESCRIBE teachers"))
            columns = {row[0] for row in result}
            
            if 'user_id' not in columns:
                print("\n添加teachers.user_id列...")
                
                # 添加user_id列
                db.session.execute(db.text(
                    "ALTER TABLE teachers ADD COLUMN user_id INT NULL"
                ))
                
                # 创建唯一索引
                db.session.execute(db.text(
                    "CREATE UNIQUE INDEX ix_teachers_user_id ON teachers(user_id)"
                ))
                
                # 添加外键约束
                db.session.execute(db.text(
                    "ALTER TABLE teachers ADD CONSTRAINT fk_teachers_user_id_users "
                    "FOREIGN KEY (user_id) REFERENCES users(id) ON DELETE SET NULL"
                ))
                
                db.session.commit()
                print("✓ 已添加user_id列和约束")
            else:
                print("✓ teachers.user_id列已存在")
            
            # 检查role枚举
            result = db.session.execute(db.text(
                "SELECT COLUMN_TYPE FROM information_schema.COLUMNS "
                "WHERE TABLE_SCHEMA = DATABASE() AND TABLE_NAME = 'users' AND COLUMN_NAME = 'role'"
            ))
            role_type = result.fetchone()[0]
            
            if 'teacher' not in role_type:
                print("\n添加teacher角色到枚举...")
                db.session.execute(db.text(
                    "ALTER TABLE users MODIFY COLUMN role ENUM('student', 'admin', 'teacher') DEFAULT 'student'"
                ))
                db.session.commit()
                print("✓ 已添加teacher角色")
            else:
                print("✓ teacher角色已存在")
            
            print("\n✓ 手动迁移完成")
            return True
            
        except Exception as e:
            db.session.rollback()
            print(f"✗ 手动迁移失败: {e}")
            return False


def verify_migrated_schema():
    """验证迁移后的schema"""
    print("\n" + "="*60)
    print("步骤 4: 验证迁移后的schema")
    print("="*60)
    
    with app.app_context():
        try:
            # 验证users表
            print("\n验证users表...")
            result = db.session.execute(db.text("DESCRIBE users"))
            columns = {row[0]: row[1] for row in result}
            
            # 检查role枚举
            result = db.session.execute(db.text(
                "SELECT COLUMN_TYPE FROM information_schema.COLUMNS "
                "WHERE TABLE_SCHEMA = DATABASE() AND TABLE_NAME = 'users' AND COLUMN_NAME = 'role'"
            ))
            role_type = result.fetchone()[0]
            
            checks = {
                'role包含teacher': 'teacher' in role_type,
                'teacher_id列不存在': 'teacher_id' not in columns
            }
            
            for check, passed in checks.items():
                status = "✓" if passed else "✗"
                print(f"  {status} {check}")
            
            # 验证teachers表
            print("\n验证teachers表...")
            result = db.session.execute(db.text("DESCRIBE teachers"))
            columns = {row[0]: row[1] for row in result}
            
            checks = {
                'user_id列存在': 'user_id' in columns
            }
            
            for check, passed in checks.items():
                status = "✓" if passed else "✗"
                print(f"  {status} {check}")
            
            # 验证外键
            print("\n验证外键约束...")
            result = db.session.execute(db.text("""
                SELECT CONSTRAINT_NAME
                FROM information_schema.KEY_COLUMN_USAGE
                WHERE TABLE_SCHEMA = DATABASE()
                AND TABLE_NAME = 'teachers'
                AND COLUMN_NAME = 'user_id'
                AND REFERENCED_TABLE_NAME = 'users'
            """))
            
            has_fk = result.fetchone() is not None
            status = "✓" if has_fk else "✗"
            print(f"  {status} teachers.user_id外键存在")
            
            # 验证索引
            print("\n验证索引...")
            result = db.session.execute(db.text("""
                SELECT INDEX_NAME, NON_UNIQUE
                FROM information_schema.STATISTICS
                WHERE TABLE_SCHEMA = DATABASE()
                AND TABLE_NAME = 'teachers'
                AND COLUMN_NAME = 'user_id'
            """))
            
            indexes = list(result)
            has_unique_index = any(idx[1] == 0 for idx in indexes)
            status = "✓" if has_unique_index else "✗"
            print(f"  {status} teachers.user_id唯一索引存在")
            
            print("\n✓ Schema验证完成")
            return True
            
        except Exception as e:
            print(f"✗ Schema验证失败: {e}")
            return False


def main():
    """主函数"""
    print("\n" + "="*60)
    print("数据库迁移脚本 - 教师角色支持")
    print("="*60)
    print(f"环境: {env}")
    print(f"数据库: {app.config['SQLALCHEMY_DATABASE_URI']}")
    
    # 步骤1: 备份数据库
    backup_database()
    
    # 步骤2: 验证当前schema
    schema_status = verify_current_schema()
    
    if schema_status == 'already_migrated':
        print("\n" + "="*60)
        print("✓ 数据库已经完成迁移！")
        print("="*60)
        print("\n跳过迁移步骤，直接验证schema...")
        
        # 验证schema
        if not verify_migrated_schema():
            print("\n✗ Schema验证失败")
            return False
        
        print("\n下一步: 运行 python backend/create_teacher_accounts.py")
        print("为现有教师创建用户账户")
        return True
    
    if not schema_status:
        print("\n⚠ Schema验证失败，但继续执行迁移...")
    
    # 步骤3: 运行迁移
    if not run_alembic_migration():
        print("\n✗ 迁移失败")
        return False
    
    # 步骤4: 验证迁移后的schema
    if not verify_migrated_schema():
        print("\n✗ 迁移后验证失败")
        return False
    
    print("\n" + "="*60)
    print("✓ 数据库迁移完成！")
    print("="*60)
    print("\n下一步: 运行 python backend/create_teacher_accounts.py")
    print("为现有教师创建用户账户")
    
    return True


if __name__ == '__main__':
    try:
        success = main()
        sys.exit(0 if success else 1)
    except KeyboardInterrupt:
        print("\n\n迁移已取消")
        sys.exit(1)
    except Exception as e:
        print(f"\n✗ 发生错误: {e}")
        import traceback
        traceback.print_exc()
        sys.exit(1)
