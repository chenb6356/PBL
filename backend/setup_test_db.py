"""创建测试数据库的脚本"""
import pymysql
import sys

def create_test_database():
    """创建测试数据库"""
    try:
        # 连接到 MySQL（不指定数据库）
        connection = pymysql.connect(
            host='localhost',
            user='root',
            password='123456',
            charset='utf8mb4'
        )
        
        cursor = connection.cursor()
        
        # 创建测试数据库
        cursor.execute("CREATE DATABASE IF NOT EXISTS course_selection_test")
        print("✓ 测试数据库 'course_selection_test' 创建成功")
        
        # 创建开发数据库
        cursor.execute("CREATE DATABASE IF NOT EXISTS course_selection")
        print("✓ 开发数据库 'course_selection' 创建成功")
        
        cursor.close()
        connection.close()
        
        return True
        
    except pymysql.err.OperationalError as e:
        print(f"✗ 无法连接到 MySQL: {e}")
        print("\n请确保：")
        print("1. MySQL 服务器正在运行")
        print("2. 用户名和密码正确（当前使用 root/123456）")
        return False
    except Exception as e:
        print(f"✗ 发生错误: {e}")
        return False

if __name__ == "__main__":
    success = create_test_database()
    sys.exit(0 if success else 1)
