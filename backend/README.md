# 在线选课系统 - 后端

基于 Flask 的 RESTful API 服务

## 技术栈

- Flask 3.0.0
- Flask-SQLAlchemy (ORM)
- Flask-JWT-Extended (认证)
- Flask-CORS (跨域)
- Flask-Migrate (数据库迁移)
- MySQL 8.0+
- PyMySQL (数据库驱动)
- bcrypt (密码加密)

## 项目结构

```
backend/
├── app/
│   ├── __init__.py          # 应用工厂
│   ├── config.py            # 配置文件
│   ├── models/              # 数据模型
│   │   ├── user.py
│   │   ├── course.py
│   │   ├── enrollment.py
│   │   ├── teacher.py
│   │   └── category.py
│   ├── routes/              # API 路由
│   │   ├── auth.py
│   │   ├── users.py
│   │   ├── courses.py
│   │   ├── enrollments.py
│   │   ├── teachers.py
│   │   ├── categories.py
│   │   └── error_handlers.py
│   └── services/            # 业务逻辑
├── migrations/              # 数据库迁移文件
├── tests/                   # 测试文件
├── run.py                   # 应用入口
├── requirements.txt         # 依赖列表
└── .env.example            # 环境变量示例
```

## 安装和运行

### 1. 创建虚拟环境

```bash
python -m venv venv
source venv/bin/activate  # Windows: venv\Scripts\activate
```

### 2. 安装依赖

```bash
pip install -r requirements.txt
```

### 3. 配置环境变量

复制 `.env.example` 为 `.env` 并修改配置：

```bash
cp .env.example .env
```

### 4. 初始化数据库

```bash
flask db init
flask db migrate -m "Initial migration"
flask db upgrade
```

### 5. 运行开发服务器

```bash
python run.py
```

服务器将在 http://localhost:5000 启动

## API 端点

### 认证
- POST /api/auth/register - 用户注册
- POST /api/auth/login - 用户登录
- POST /api/auth/refresh - 刷新令牌
- GET /api/auth/profile - 获取当前用户信息

### 用户管理
- GET /api/users - 获取用户列表（管理员）
- GET /api/users/<id> - 获取用户详情
- POST /api/users - 创建用户（管理员）
- PUT /api/users/<id> - 更新用户
- DELETE /api/users/<id> - 删除用户（管理员）

### 课程管理
- GET /api/courses - 获取课程列表
- GET /api/courses/<id> - 获取课程详情
- POST /api/courses - 创建课程（管理员）
- PUT /api/courses/<id> - 更新课程（管理员）
- DELETE /api/courses/<id> - 删除课程（管理员）

### 选课管理
- GET /api/enrollments - 获取选课记录
- GET /api/enrollments/my - 获取我的选课
- POST /api/enrollments - 创建选课记录
- DELETE /api/enrollments/<id> - 删除选课记录

### 教师管理
- GET /api/teachers - 获取教师列表
- GET /api/teachers/<id> - 获取教师详情
- POST /api/teachers - 创建教师（管理员）
- PUT /api/teachers/<id> - 更新教师（管理员）
- DELETE /api/teachers/<id> - 删除教师（管理员）

### 类别管理
- GET /api/categories - 获取类别列表
- GET /api/categories/<id> - 获取类别详情
- POST /api/categories - 创建类别（管理员）
- PUT /api/categories/<id> - 更新类别（管理员）
- DELETE /api/categories/<id> - 删除类别（管理员）

## 测试

```bash
pytest
```

## 数据库迁移

```bash
# 创建迁移
flask db migrate -m "描述"

# 应用迁移
flask db upgrade

# 回滚迁移
flask db downgrade
```
