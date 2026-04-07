# 在线选课系统

一个基于 Vue3 + Flask + MySQL 的在线选课系统

## 项目简介

在线选课系统是一个基于 Web 的应用程序，允许学生浏览和选择课程，同时为管理员提供管理用户和课程数据的功能。系统实现了基于角色的访问控制，区分普通用户（学生）和管理员权限。

## 技术栈

### 前端
- Vue 3.4.0
- Vue Router 4.2.5
- Pinia 2.1.7
- Axios 1.6.2
- Element Plus 2.4.4
- Vite 5.0.0

### 后端
- Flask 3.0.0
- Flask-SQLAlchemy 3.1.1
- Flask-JWT-Extended 4.6.0
- Flask-CORS 4.0.0
- Flask-Migrate 4.0.5
- MySQL 8.0+
- PyMySQL 1.1.0
- bcrypt 4.1.2

## 项目结构

```
online-course-selection/
├── backend/                 # 后端 Flask 应用
│   ├── app/                # 应用代码
│   ├── migrations/         # 数据库迁移
│   ├── tests/              # 测试文件
│   ├── run.py              # 应用入口
│   └── requirements.txt    # Python 依赖
├── frontend/               # 前端 Vue 应用
│   ├── src/                # 源代码
│   ├── public/             # 静态资源
│   ├── index.html          # HTML 模板
│   └── package.json        # Node 依赖
└── README.md               # 项目说明
```

## 快速开始

### 前置要求

- Python 3.8+
- Node.js 16+
- MySQL 8.0+

### 后端设置

1. 进入后端目录：
```bash
cd backend
```

2. 创建虚拟环境并激活：
```bash
python -m venv venv
source venv/bin/activate  # Windows: venv\Scripts\activate
```

3. 安装依赖：
```bash
pip install -r requirements.txt
```

4. 配置环境变量：
```bash
cp .env.example .env
# 编辑 .env 文件，配置数据库连接等信息
```

5. 初始化数据库：
```bash
flask db init
flask db migrate -m "Initial migration"
flask db upgrade
```

6. 运行后端服务：
```bash
python run.py
```

后端服务将在 http://localhost:5000 启动

### 前端设置

1. 进入前端目录：
```bash
cd frontend
```

2. 安装依赖：
```bash
npm install
```

3. 配置环境变量：
```bash
cp .env.example .env
# 编辑 .env 文件，配置 API 地址
```

4. 运行前端服务：
```bash
npm run dev
```

前端应用将在 http://localhost:5173 启动

## 功能特性

### 学生功能
- 用户注册和登录
- 浏览课程列表
- 按类别筛选课程
- 查看课程详情
- 选课和退课
- 查看个人选课记录
- 管理个人信息

### 教师功能
- 教师登录
- 查看我的课程列表
- 查看课程详情和统计
- 更新课程信息
- 查看选课学生列表
- 管理个人信息
- 查看课程统计数据

### 管理员功能
- 用户管理（创建、查看、更新、删除）
- 课程管理（创建、查看、更新、删除）
- 教师管理（创建、查看、更新、删除）
- 课程类别管理（创建、查看、更新、删除）
- 教师账户关联管理

## 数据库初始化

### 1. 配置数据库连接

编辑 `backend/.env` 文件，设置正确的数据库密码：

```env
DATABASE_URL=mysql+pymysql://root:你的密码@localhost:3306/course_selection
```

或运行配置脚本：

```bash
python configure_database.py
```

### 2. 初始化数据库

```bash
python setup_database.py
```

此脚本会自动完成：
- 创建数据库
- 运行数据库迁移
- 创建管理员账户 (admin/admin123)

### 3. （可选）创建示例数据

```bash
cd backend
venv\Scripts\activate  # Windows
python init_sample_data.py
```

## 默认账户

### 管理员账户
- 用户名：`admin`
- 密码：`admin123`

### 教师账户
所有教师账户的默认密码都是：`Teacher123!`

可用的教师账号：
- `liming` - 李明教授
- `wangfang` - 王芳副教授
- `zhangwei` - 张伟讲师
- `liuyang` - 刘洋教授
- `chenjing` - 陈静副教授

⚠️ **首次登录后请立即修改密码！**

## API 文档

详细的 API 文档请参考 [API_DOCUMENTATION.md](API_DOCUMENTATION.md)

## 测试

### 后端测试
```bash
cd backend
venv\Scripts\activate
pytest
```

### 前端测试
```bash
cd frontend
npm run test
```

## 常见问题

### 数据库连接失败

运行配置脚本设置正确的密码：
```bash
python configure_database.py
```

### 端口被占用

修改 `backend/run.py` 或 `frontend/vite.config.js` 中的端口号。

### npm install 失败

使用国内镜像：
```bash
npm install --registry=https://registry.npmmirror.com
```

## 许可证

MIT License
