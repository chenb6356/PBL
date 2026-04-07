"""快速运行单个属性测试"""
import sys
import pytest

if __name__ == '__main__':
    # 运行权限边界隔离的属性测试
    exit_code = pytest.main([
        'tests/test_property_permission_boundary.py',
        '-v',
        '--tb=short',
        '-x',  # 遇到第一个失败就停止
        '--maxfail=1'
    ])
    sys.exit(exit_code)
