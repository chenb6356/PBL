@echo off
chcp 65001 >nul
echo ============================================================
echo 数据库设置
echo ============================================================
echo.

cd backend

echo [1/5] 创建数据库...
venv\Scripts\python.exe setup_test_db.py
if errorlevel 1 (
    echo ✗ 数据库创建失败
    echo 请检查 MySQL 是否运行，以及 .env 配置是否正确
    pause
    exit /b 1
)
echo.

echo [2/5] 初始化迁移...
if not exist migrations (
    venv\Scripts\python.exe migrations_setup.py init
    if errorlevel 1 (
        echo ✗ 迁移初始化失败
        pause
        exit /b 1
    )
    echo ✓ 迁移初始化成功
) else (
    echo ✓ 迁移目录已存在
)
echo.

echo [3/5] 创建迁移...
venv\Scripts\python.exe migrations_setup.py migrate "Initial migration"
echo.

echo [4/5] 应用迁移...
venv\Scripts\python.exe migrations_setup.py upgrade
if errorlevel 1 (
    echo ✗ 迁移应用失败
    pause
    exit /b 1
)
echo ✓ 数据库表已创建
echo.

echo [5/5] 创建管理员账户...
venv\Scripts\python.exe create_admin.py
echo.

cd ..

echo ============================================================
echo ✓ 数据库设置完成！
echo ============================================================
echo.
echo 管理员账户:
echo   用户名: admin
echo   密码: admin123
echo.
echo 可选: 创建示例数据
echo   cd backend
echo   venv\Scripts\activate
echo   python init_sample_data.py
echo.
echo 启动后端:
echo   cd backend
echo   venv\Scripts\activate
echo   python run.py
echo ============================================================
echo.
pause
