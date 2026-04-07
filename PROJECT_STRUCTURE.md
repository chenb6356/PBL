# 项目结构

## 目录结构

```
online-course-selection/
├── backend/                    # 后端 Flask 应用
│   ├── app/                   # 应用代码
│   │   ├── models/           # 数据模型
│   │   ├── routes/           # API 路由
│   │   ├── utils/            # 工具函数
│   │   ├── __init__.py       # 应用工厂
│   │   └── config.py         # 配置文件
│   ├── tests/                # 测试文件
│   ├── venv/                 # 虚拟环境
│   ├── .env                  # 环境变量
│   ├── requirements.txt      # Python 依赖
│   ├── run.py               # 应用入口
│   ├── migrations_setup.py  # 迁移管理
│   ├── create_admin.py      # 创建管理员
│   ├── init_sample_data.py  # 示例数据
│   └── setup_test_db.py     # 数据库创建
│
├── frontend/                  # 前端 Vue 应用
│   ├── src/                  # 源代码
│   │   ├── api/             # API 接口
│   │   ├── components/      # 公共组件
│   │   ├── views/           # 页面视图
│   │   ├── router/          # 路由配置
│   │   ├── stores/          # 状态管理
│   │   ├── App.vue          # 根组件
│   │   └── main.js          # 应用入口
│   ├── index.html           # HTML 模板
│   ├── package.json         # Node 依赖
│   └── vite.config.js       # Vite 配置
│
├── .kiro/                    # Kiro 规范文档
│   └── specs/
│       └── online-course-selection/
│           ├── requirements.md  # 需求文档
│           ├── design.md        # 设计文档
│           └── tasks.md         # 任务列表
│
├── README.md                 # 项目说明
├── API_DOCUMENTATION.md      # API 文档
├── QUICK_START.md           # 快速启动指南
├── configure_database.py    # 数据库配置脚本
├── setup_database.py        # 数据库初始化脚本
└── start_system.bat         # Windows 启动脚本
```

## 核心文件说明

### 后端核心文件

#### 应用代码
- `app/__init__.py` - Flask 应用工厂，初始化扩展和蓝图
- `app/config.py` - 应用配置（数据库、JWT、CORS 等）
- `app/models/` - SQLAlchemy 数据模型
  - `user.py` - 用户模型
  - `course.py` - 课程模型
  - `enrollment.py` - 选课记录模型
  - `teacher.py` - 教师模型
  - `category.py` - 课程类别模型
- `app/routes/` - API 路由蓝图
  - `auth.py` - 认证相关 API
  - `users.py` - 用户管理 API
  - `courses.py` - 课程管理 API
  - `enrollments.py` - 选课管理 API
  - `teachers.py` - 教师管理 API
  - `categories.py` - 类别管理 API
  - `error_handlers.py` - 错误处理
- `app/utils/` - 工具函数
  - `decorators.py` - 装饰器（认证、权限）
  - `exceptions.py` - 自定义异常
  - `transactions.py` - 事务管理

#### 脚本文件
- `run.py` - 启动应用
- `migrations_setup.py` - 数据库迁移管理
- `create_admin.py` - 创建管理员账户
- `init_sample_data.py` - 创建示例数据
- `setup_test_db.py` - 创建数据库
- `test_db_connection.py` - 测试数据库连接
- `run_tests.py` - 运行测试

#### 配置文件
- `.env` - 环境变量（数据库密码等）
- `.env.example` - 环境变量示例
- `requirements.txt` - Python 依赖列表
- `pytest.ini` - pytest 配置

### 前端核心文件

#### 源代码
- `src/main.js` - 应用入口
- `src/App.vue` - 根组件
- `src/api/` - API 接口封装
  - `axios.js` - Axios 配置和拦截器
  - `auth.js` - 认证 API
  - `users.js` - 用户 API
  - `courses.js` - 课程 API
  - `enrollments.js` - 选课 API
  - `teachers.js` - 教师 API
  - `categories.js` - 类别 API
- `src/components/` - 公共组件
  - `Navigation.vue` - 导航栏
  - `DataTable.vue` - 数据表格
  - `FormDialog.vue` - 表单对话框
- `src/views/` - 页面视图
  - `LoginView.vue` - 登录页
  - `RegisterView.vue` - 注册页
  - `CourseList.vue` - 课程列表
  - `MyCourses.vue` - 我的选课
  - `Profile.vue` - 个人中心
  - `admin/` - 管理员页面
- `src/router/index.js` - 路由配置
- `src/stores/auth.js` - 认证状态管理

#### 配置文件
- `package.json` - Node 依赖和脚本
- `vite.config.js` - Vite 构建配置
- `.env` - 环境变量（API 地址）
- `.env.example` - 环境变量示例

### 根目录文件

#### 文档
- `README.md` - 项目总览和快速开始
- `API_DOCUMENTATION.md` - 完整 API 文档
- `QUICK_START.md` - 快速启动指南
- `PROJECT_STRUCTURE.md` - 本文件

#### 脚本
- `configure_database.py` - 配置数据库连接
- `setup_database.py` - 初始化数据库
- `start_system.bat` - Windows 快速启动脚本

## 数据流

```
用户请求
    ↓
前端 (Vue3)
    ↓ HTTP/JSON
后端 API (Flask)
    ↓ SQLAlchemy
数据库 (MySQL)
```

## 开发工作流

### 添加新功能

1. **后端**:
   - 在 `app/models/` 添加/修改数据模型
   - 在 `app/routes/` 添加 API 端点
   - 在 `tests/` 添加测试
   - 运行测试: `pytest`

2. **前端**:
   - 在 `src/api/` 添加 API 调用
   - 在 `src/views/` 或 `src/components/` 添加组件
   - 在 `src/router/` 配置路由
   - 测试功能

### 数据库变更

1. 修改 `app/models/` 中的模型
2. 创建迁移: `python migrations_setup.py migrate "描述"`
3. 应用迁移: `python migrations_setup.py upgrade`

## 测试

### 后端测试结构

```
tests/
├── conftest.py                          # pytest 配置和 fixtures
├── test_*.py                           # 单元测试
└── test_property_*.py                  # 属性测试
```

### 运行测试

```bash
# 所有测试
pytest

# 特定文件
pytest tests/test_auth.py

# 属性测试
pytest tests/test_property_*.py
```

## 部署

### 开发环境
- 后端: http://localhost:5000
- 前端: http://localhost:5173

### 生产环境建议
- 使用 Gunicorn + Nginx (后端)
- 构建静态文件 + Nginx (前端)
- 独立 MySQL 服务器
- HTTPS 配置
- 环境变量管理

## 相关文档

- [README.md](README.md) - 项目总览
- [API_DOCUMENTATION.md](API_DOCUMENTATION.md) - API 文档
- [QUICK_START.md](QUICK_START.md) - 快速启动
- [backend/README.md](backend/README.md) - 后端文档
- [frontend/README.md](frontend/README.md) - 前端文档
