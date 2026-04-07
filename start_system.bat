@echo off
chcp 65001 >nul
echo ============================================================
echo 在线选课系统 - 快速启动脚本
echo ============================================================
echo.

echo 正在启动后端服务...
start "后端服务 - Flask" cmd /k "cd backend && venv\Scripts\activate && python run.py"

timeout /t 3 /nobreak >nul

echo 正在启动前端服务...
start "前端服务 - Vite" cmd /k "cd frontend && npm run dev"

echo.
echo ============================================================
echo ✓ 服务启动完成！
echo ============================================================
echo.
echo 前端地址: http://localhost:5173
echo 后端地址: http://localhost:5000
echo.
echo 默认管理员账户:
echo   用户名: admin
echo   密码: admin123
echo.
echo 按任意键关闭此窗口...
pause >nul
