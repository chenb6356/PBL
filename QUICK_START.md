# 快速启动指南

本指南将帮助你快速设置并运行在线选课系统。

## 🚀 方法一：自动化设置（推荐）

### 1. 运行自动化设置脚本

```bash
python setup_system.py
```

此脚本会自动完成：
- ✓ 检查环境（Python、Node.js、MySQL）
- ✓ 创建虚拟环境
- ✓ 安装所有依赖
- ✓ 创建数据库
- ✓ 运行数据库迁移
- ✓ 创建管理员账户
- ✓ 可选：创建示例数据

### 2. 启动系统

**Windows 用户：**
```bash
# 双击运行
start_system.bat
```

**或手动启动：**

终端 1 - 启动后端：
```bash
cd backend
venv\Scripts\activate
python run.py
```

终端 2 - 启动前端：
```bash
cd frontend
npm run dev
```

### 3. 访问系统

- 前端：http://localhost:5173
- 后端：http://localhost:5000

### 4. 登录

- 用户名：`admin`
- 密码：`admin123`

⚠️ **首次登录后请立即修改密码！**

---

## 📋 方法二：手动设置

### 前置要求

确保已安装：
- Python 3.8+
- Node.js 16+
- MySQL 8.0+

### 步骤 1: 设置后端

```bash
# 1. 进入后端目录
cd backend

# 2. 创建虚拟环境
python -m venv venv

# 3. 激活虚拟环境
# Windows:
venv\Scripts\activate
# Linux/Mac:
source venv/bin/activate

# 4. 安装依赖
pip install -r requirements.txt

# 5. 配置环境变量
# 编辑 .env 文件，确保数据库配置正确

# 6. 创建数据库
python setup_test_db.py

# 7. 初始化迁移
python migrations_setup.py init

# 8. 创建迁移
python migrations_setup.py migrate "Initial migration"

# 9. 应用迁移
python migrations_setup.py upgrade

# 10. 创建管理员账户
python create_admin.py

# 11. （可选）创建示例数据
python init_sample_data.py

# 12. 启动后端服务
python run.py
```

后端服务将在 http://localhost:5000 启动

### 步骤 2: 设置前端

打开新终端：

```bash
# 1. 进入前端目录
cd frontend

# 2. 创建环境配置
# 复制 .env.example 为 .env
copy .env.example .env  # Windows
# 或
cp .env.example .env    # Linux/Mac

# 3. 安装依赖
npm install

# 4. 启动前端服务
npm run dev
```

前端应用将在 http://localhost:5173 启动

---

## 🔧 常见问题

### 1. 数据库连接失败

**错误：** `Can't connect to MySQL server`

**解决方法：**
1. 确保 MySQL 服务正在运行
2. 检查 `backend/.env` 中的数据库配置：
   ```
   DATABASE_URL=mysql+pymysql://root:你的密码@localhost:3306/course_selection
   ```
3. 确认用户名和密码正确

### 2. 端口被占用

**错误：** `Address already in use`

**解决方法：**
- 后端端口 5000 被占用：修改 `backend/run.py` 中的端口号
- 前端端口 5173 被占用：修改 `frontend/vite.config.js` 中的端口号

### 3. 虚拟环境激活失败

**Windows PowerShell 错误：** `无法加载文件，因为在此系统上禁止运行脚本`

**解决方法：**
```powershell
# 以管理员身份运行 PowerShell
Set-ExecutionPolicy RemoteSigned -Scope CurrentUser
```

### 4. npm install 失败

**解决方法：**
```bash
# 清除缓存
npm cache clean --force

# 使用国内镜像
npm install --registry=https://registry.npmmirror.com

# 或使用 cnpm
npm install -g cnpm --registry=https://registry.npmmirror.com
cnpm install
```

### 5. 迁移失败

**错误：** `Table already exists`

**解决方法：**
```bash
# 删除 migrations 目录
rm -rf backend/migrations  # Linux/Mac
rmdir /s backend\migrations  # Windows

# 重新初始化
cd backend
python migrations_setup.py init
python migrations_setup.py migrate "Initial migration"
python migrations_setup.py upgrade
```

---

## 📊 验证系统运行

### 1. 检查后端

访问：http://localhost:5000/api/categories

应该返回 JSON 响应（可能是空数组）

### 2. 检查前端

访问：http://localhost:5173

应该看到登录页面

### 3. 测试登录

1. 使用管理员账户登录：
   - 用户名：`admin`
   - 密码：`admin123`

2. 登录成功后应该看到管理后台

---

## 🎯 下一步

### 管理员功能

登录后，你可以：
- 管理用户（创建、编辑、删除）
- 管理课程（创建、编辑、删除）
- 管理教师（创建、编辑、删除）
- 管理课程类别（创建、编辑、删除）

### 学生功能

创建学生账户后，学生可以：
- 浏览课程列表
- 按类别筛选课程
- 选课和退课
- 查看个人选课记录
- 管理个人信息

---

## 📚 更多文档

- [完整文档](README.md)
- [API 文档](API_DOCUMENTATION.md)
- [数据库设置](backend/DATABASE_SETUP.md)
- [测试指南](backend/TESTING_GUIDE.md)
- [文档总览](DOCUMENTATION_SUMMARY.md)

---

## 🆘 获取帮助

如果遇到问题：

1. 查看本文档的"常见问题"部分
2. 查看详细文档
3. 检查终端错误信息
4. 查看日志文件

---

## ⚠️ 重要提示

1. **修改默认密码**：首次登录后立即修改管理员密码
2. **数据库备份**：定期备份数据库
3. **环境变量**：不要将 `.env` 文件提交到版本控制
4. **生产环境**：生产环境请使用强密钥和安全配置

---

**祝你使用愉快！** 🎉
