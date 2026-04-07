# 在线选课系统设计文档

## 概述

在线选课系统是一个三层架构的 Web 应用程序，采用前后端分离设计。前端使用 Vue3 构建单页应用（SPA），后端使用 Flask 提供 RESTful API 服务，数据持久化使用 MySQL 数据库。系统实现基于 JWT 的身份认证和基于角色的访问控制（RBAC）。

### 技术栈

- **前端**: Vue3, Vue Router, Axios, Element Plus
- **后端**: Flask, Flask-SQLAlchemy, Flask-JWT-Extended, Flask-CORS
- **数据库**: MySQL 8.0+
- **认证**: JWT (JSON Web Tokens)

## 架构

### 系统架构图

```
┌─────────────────────────────────────────────────────────┐
│                     前端层 (Vue3)                        │
│  ┌──────────┐  ┌──────────┐  ┌──────────┐              │
│  │ 登录注册  │  │ 课程管理  │  │ 用户管理  │              │
│  └──────────┘  └──────────┘  └──────────┘              │
│  ┌──────────┐  ┌──────────┐  ┌──────────┐              │
│  │ 选课管理  │  │ 教师管理  │  │ 个人中心  │              │
│  └──────────┘  └──────────┘  └──────────┘              │
└─────────────────────────────────────────────────────────┘
                         │ HTTP/JSON
                         ▼
┌─────────────────────────────────────────────────────────┐
│                  API 层 (Flask RESTful)                  │
│  ┌──────────┐  ┌──────────┐  ┌──────────┐              │
│  │ Auth API │  │Course API│  │ User API │              │
│  └──────────┘  └──────────┘  └──────────┘              │
│  ┌──────────┐  ┌──────────┐  ┌──────────┐              │
│  │Enroll API│  │Teacher API│ │Category API│            │
│  └──────────┘  └──────────┘  └──────────┘              │
└─────────────────────────────────────────────────────────┘
                         │
                         ▼
┌─────────────────────────────────────────────────────────┐
│                  业务逻辑层 (Services)                    │
│  ┌──────────┐  ┌──────────┐  ┌──────────┐              │
│  │AuthService│ │CourseServ│  │UserService│             │
│  └──────────┘  └──────────┘  └──────────┘              │
└─────────────────────────────────────────────────────────┘
                         │
                         ▼
┌─────────────────────────────────────────────────────────┐
│                  数据访问层 (Models/ORM)                  │
│  ┌──────────┐  ┌──────────┐  ┌──────────┐              │
│  │User Model│  │Course Model│ │Enrollment│             │
│  └──────────┘  └──────────┘  └──────────┘              │
│  ┌──────────┐  ┌──────────┐                            │
│  │Teacher   │  │Category  │                            │
│  └──────────┘  └──────────┘                            │
└─────────────────────────────────────────────────────────┘
                         │
                         ▼
┌─────────────────────────────────────────────────────────┐
│                    MySQL 数据库                          │
└─────────────────────────────────────────────────────────┘
```

### 架构层次说明

1. **前端层**: 负责用户界面展示和交互，通过 HTTP 请求与后端 API 通信
2. **API 层**: 提供 RESTful 接口，处理 HTTP 请求和响应
3. **业务逻辑层**: 实现核心业务逻辑和数据验证
4. **数据访问层**: 使用 ORM 进行数据库操作
5. **数据库层**: 持久化存储所有业务数据

## 组件和接口

### 后端组件

#### 1. 认证模块 (auth)

**职责**: 处理用户注册、登录和令牌管理

**接口**:
- `POST /api/auth/register` - 用户注册
- `POST /api/auth/login` - 用户登录
- `POST /api/auth/refresh` - 刷新令牌
- `GET /api/auth/profile` - 获取当前用户信息

#### 2. 用户管理模块 (users)

**职责**: 管理用户账户信息

**接口**:
- `GET /api/users` - 获取用户列表（管理员）
- `GET /api/users/<id>` - 获取用户详情
- `POST /api/users` - 创建用户（管理员）
- `PUT /api/users/<id>` - 更新用户信息
- `DELETE /api/users/<id>` - 删除用户（管理员）

#### 3. 课程管理模块 (courses)

**职责**: 管理课程信息

**接口**:
- `GET /api/courses` - 获取课程列表
- `GET /api/courses/<id>` - 获取课程详情
- `POST /api/courses` - 创建课程（管理员）
- `PUT /api/courses/<id>` - 更新课程（管理员）
- `DELETE /api/courses/<id>` - 删除课程（管理员）

#### 4. 选课管理模块 (enrollments)

**职责**: 管理学生选课记录

**接口**:
- `GET /api/enrollments` - 获取选课记录列表
- `GET /api/enrollments/my` - 获取当前用户选课记录
- `POST /api/enrollments` - 创建选课记录
- `DELETE /api/enrollments/<id>` - 删除选课记录

#### 5. 教师管理模块 (teachers)

**职责**: 管理教师信息

**接口**:
- `GET /api/teachers` - 获取教师列表
- `GET /api/teachers/<id>` - 获取教师详情
- `POST /api/teachers` - 创建教师（管理员）
- `PUT /api/teachers/<id>` - 更新教师（管理员）
- `DELETE /api/teachers/<id>` - 删除教师（管理员）

#### 6. 课程类别模块 (categories)

**职责**: 管理课程分类

**接口**:
- `GET /api/categories` - 获取类别列表
- `GET /api/categories/<id>` - 获取类别详情
- `POST /api/categories` - 创建类别（管理员）
- `PUT /api/categories/<id>` - 更新类别（管理员）
- `DELETE /api/categories/<id>` - 删除类别（管理员）

### 前端组件

#### 1. 认证组件
- `LoginView.vue` - 登录页面
- `RegisterView.vue` - 注册页面

#### 2. 管理员组件
- `UserManagement.vue` - 用户管理
- `CourseManagement.vue` - 课程管理
- `TeacherManagement.vue` - 教师管理
- `CategoryManagement.vue` - 类别管理

#### 3. 学生组件
- `CourseList.vue` - 课程浏览
- `MyCourses.vue` - 我的选课
- `Profile.vue` - 个人信息

#### 4. 公共组件
- `Navigation.vue` - 导航栏
- `DataTable.vue` - 数据表格
- `FormDialog.vue` - 表单对话框

## 数据模型

### 数据库表结构

#### 1. users 表

```sql
CREATE TABLE users (
    id INT PRIMARY KEY AUTO_INCREMENT,
    username VARCHAR(50) UNIQUE NOT NULL,
    email VARCHAR(100) UNIQUE NOT NULL,
    password_hash VARCHAR(255) NOT NULL,
    role ENUM('student', 'admin') DEFAULT 'student',
    full_name VARCHAR(100),
    created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
    updated_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP ON UPDATE CURRENT_TIMESTAMP,
    last_login TIMESTAMP NULL,
    INDEX idx_username (username),
    INDEX idx_email (email)
);
```

#### 2. course_categories 表

```sql
CREATE TABLE course_categories (
    id INT PRIMARY KEY AUTO_INCREMENT,
    name VARCHAR(100) NOT NULL,
    description TEXT,
    created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
    updated_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP ON UPDATE CURRENT_TIMESTAMP,
    INDEX idx_name (name)
);
```

#### 3. teachers 表

```sql
CREATE TABLE teachers (
    id INT PRIMARY KEY AUTO_INCREMENT,
    name VARCHAR(100) NOT NULL,
    email VARCHAR(100) UNIQUE NOT NULL,
    phone VARCHAR(20),
    department VARCHAR(100),
    title VARCHAR(50),
    bio TEXT,
    created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
    updated_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP ON UPDATE CURRENT_TIMESTAMP,
    INDEX idx_name (name),
    INDEX idx_email (email)
);
```

#### 4. courses 表

```sql
CREATE TABLE courses (
    id INT PRIMARY KEY AUTO_INCREMENT,
    code VARCHAR(20) UNIQUE NOT NULL,
    name VARCHAR(200) NOT NULL,
    description TEXT,
    credits INT NOT NULL,
    capacity INT NOT NULL,
    category_id INT,
    teacher_id INT,
    schedule VARCHAR(100),
    location VARCHAR(100),
    status ENUM('active', 'inactive') DEFAULT 'active',
    created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
    updated_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP ON UPDATE CURRENT_TIMESTAMP,
    FOREIGN KEY (category_id) REFERENCES course_categories(id) ON DELETE SET NULL,
    FOREIGN KEY (teacher_id) REFERENCES teachers(id) ON DELETE SET NULL,
    INDEX idx_code (code),
    INDEX idx_name (name),
    INDEX idx_category (category_id),
    INDEX idx_teacher (teacher_id)
);
```

#### 5. enrollments 表

```sql
CREATE TABLE enrollments (
    id INT PRIMARY KEY AUTO_INCREMENT,
    user_id INT NOT NULL,
    course_id INT NOT NULL,
    enrolled_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
    status ENUM('enrolled', 'dropped', 'completed') DEFAULT 'enrolled',
    grade VARCHAR(5),
    FOREIGN KEY (user_id) REFERENCES users(id) ON DELETE CASCADE,
    FOREIGN KEY (course_id) REFERENCES courses(id) ON DELETE CASCADE,
    UNIQUE KEY unique_enrollment (user_id, course_id),
    INDEX idx_user (user_id),
    INDEX idx_course (course_id),
    INDEX idx_status (status)
);
```

### ORM 模型关系

```python
# User 1:N Enrollment
User.enrollments = relationship('Enrollment', back_populates='user')

# Course 1:N Enrollment
Course.enrollments = relationship('Enrollment', back_populates='course')

# Teacher 1:N Course
Teacher.courses = relationship('Course', back_populates='teacher')

# CourseCategory 1:N Course
CourseCategory.courses = relationship('Course', back_populates='category')
```



## 正确性属性

*属性是指在系统所有有效执行过程中都应该保持为真的特征或行为——本质上是关于系统应该做什么的形式化陈述。属性作为人类可读规范和机器可验证正确性保证之间的桥梁。*

### 属性反思

在分析所有可测试属性后，我们识别出以下冗余和合并机会：

1. **CRUD 操作模式**: 对于每个实体（用户、课程、教师、类别），创建、读取、更新、删除操作遵循相似的模式，可以合并为通用属性
2. **权限验证**: 管理员权限验证在多个操作中重复，可以合并为统一的权限属性
3. **列表查询**: 多个"获取列表"的属性可以合并为通用的列表查询属性
4. **重复属性**: 5.1 与 4.4 重复（课程列表查询），8.5 与 5.5 重复（选课记录查询）

经过反思，我们将保留最具代表性和独特验证价值的属性。

### 核心属性

**属性 1: 注册信息验证**
*对于任何* 注册请求，如果所有必填字段（用户名、邮箱、密码）都有效且唯一，则系统应该创建新用户记录
**验证需求: 1.1, 1.3**

**属性 2: 唯一性约束**
*对于任何* 已存在的用户名或邮箱，尝试使用相同用户名或邮箱注册应该被拒绝
**验证需求: 1.2**

**属性 3: 密码加密存储**
*对于任何* 成功创建的用户，数据库中存储的密码应该是加密的，而不是明文
**验证需求: 1.3, 9.4**

**属性 4: 登录凭据验证**
*对于任何* 已注册用户，使用正确的用户名和密码应该成功登录并返回有效令牌，使用错误凭据应该被拒绝
**验证需求: 2.1, 2.2, 2.3**

**属性 5: 登录时间记录**
*对于任何* 成功的登录操作，用户的 last_login 字段应该被更新为当前时间
**验证需求: 2.4**

**属性 6: 管理员权限验证**
*对于任何* 需要管理员权限的操作（创建/更新/删除用户、课程、教师、类别），只有角色为 admin 的用户应该能够执行，普通用户应该被拒绝
**验证需求: 3.2, 3.3, 3.4, 3.5, 4.1, 4.2, 4.3, 6.1, 6.2, 6.3, 7.1, 7.2, 7.3**

**属性 7: CRUD 操作完整性**
*对于任何* 实体（用户、课程、教师、类别、选课记录），创建操作应该增加记录数，读取操作应该返回正确数据，更新操作应该修改指定字段，删除操作应该移除记录
**验证需求: 3.1, 3.2, 3.3, 3.4, 4.1, 4.2, 4.3, 4.4, 6.1, 6.2, 6.3, 6.4, 7.1, 7.2, 7.3, 7.4**

**属性 8: 级联删除**
*对于任何* 课程，当课程被删除时，所有相关的选课记录也应该被删除
**验证需求: 4.3**

**属性 9: 选课唯一性**
*对于任何* 学生和课程组合，学生只能选择该课程一次，重复选课应该被拒绝
**验证需求: 5.3**

**属性 10: 选课和退课操作**
*对于任何* 学生和课程，选课操作应该创建选课记录，退课操作应该删除对应的选课记录
**验证需求: 5.2, 5.4**

**属性 11: 数据隔离**
*对于任何* 学生，查询个人选课记录应该只返回该学生自己的选课，不应该包含其他学生的选课
**验证需求: 5.5, 8.5**

**属性 12: 个人信息访问控制**
*对于任何* 用户，用户只能查询和更新自己的个人信息，尝试修改其他用户信息应该被拒绝
**验证需求: 8.1, 8.2, 8.3**

**属性 13: 密码更新验证**
*对于任何* 密码更新请求，系统应该验证旧密码正确后才允许更新，且新密码应该被加密存储
**验证需求: 8.4**

**属性 14: 类别筛选准确性**
*对于任何* 课程类别，按该类别筛选课程应该只返回属于该类别的课程
**验证需求: 7.5**

**属性 15: 事务一致性**
*对于任何* 数据库操作，如果操作失败，所有相关更改应该被回滚，数据库应该保持一致状态
**验证需求: 9.2, 9.3**

**属性 16: API 响应格式**
*对于任何* API 请求，成功响应应该返回 2xx 状态码和有效 JSON 数据，失败响应应该返回适当的 4xx 或 5xx 状态码和错误信息
**验证需求: 10.1, 10.2, 10.3**

**属性 17: 认证令牌验证**
*对于任何* 需要认证的端点，请求必须包含有效的认证令牌，无效或过期的令牌应该被拒绝
**验证需求: 10.4**

## 错误处理

### 错误类型

1. **验证错误 (400 Bad Request)**
   - 缺少必填字段
   - 字段格式不正确
   - 数据验证失败

2. **认证错误 (401 Unauthorized)**
   - 缺少认证令牌
   - 令牌无效或过期
   - 凭据错误

3. **授权错误 (403 Forbidden)**
   - 权限不足
   - 尝试访问其他用户数据

4. **资源错误 (404 Not Found)**
   - 请求的资源不存在

5. **冲突错误 (409 Conflict)**
   - 唯一性约束冲突
   - 重复选课

6. **服务器错误 (500 Internal Server Error)**
   - 数据库连接失败
   - 未预期的异常

### 错误响应格式

```json
{
  "error": {
    "code": "ERROR_CODE",
    "message": "人类可读的错误消息",
    "details": {
      "field": "具体错误详情"
    }
  }
}
```

### 错误处理策略

1. **输入验证**: 在业务逻辑层验证所有输入数据
2. **异常捕获**: 使用 try-catch 捕获所有异常
3. **事务回滚**: 数据库操作失败时自动回滚
4. **日志记录**: 记录所有错误信息用于调试
5. **用户友好**: 返回清晰的错误消息给前端

## 测试策略

### 单元测试

单元测试用于验证特定示例、边界情况和错误条件：

**测试框架**: pytest (Python), Jest (JavaScript)

**测试覆盖**:
- 数据模型验证逻辑
- 业务逻辑服务方法
- API 端点基本功能
- 边界情况（空输入、最大长度等）
- 错误处理路径

**示例单元测试**:
```python
def test_user_registration_with_valid_data():
    """测试使用有效数据注册用户"""
    user_data = {
        'username': 'testuser',
        'email': 'test@example.com',
        'password': 'password123'
    }
    response = client.post('/api/auth/register', json=user_data)
    assert response.status_code == 201
    assert 'id' in response.json

def test_duplicate_username_rejected():
    """测试重复用户名被拒绝"""
    # 边界情况测试
    pass
```

### 基于属性的测试

基于属性的测试用于验证应该在所有输入上保持的通用属性：

**测试框架**: Hypothesis (Python)

**配置要求**:
- 每个属性测试至少运行 100 次迭代
- 每个测试必须使用注释标记对应的设计文档属性
- 标记格式: `# Feature: online-course-selection, Property X: [属性描述]`

**属性测试实现**:

```python
from hypothesis import given, strategies as st

@given(
    username=st.text(min_size=3, max_size=50),
    email=st.emails(),
    password=st.text(min_size=6, max_size=100)
)
def test_property_registration_validation(username, email, password):
    """
    Feature: online-course-selection, Property 1: 注册信息验证
    对于任何有效的注册信息，系统应该创建新用户记录
    """
    # 测试实现
    pass

@given(user=st.builds(User))
def test_property_password_encryption(user):
    """
    Feature: online-course-selection, Property 3: 密码加密存储
    对于任何用户，存储的密码应该是加密的
    """
    # 验证密码不是明文
    assert user.password_hash != user.original_password
    pass
```

**属性测试覆盖**:
- 属性 1-17 每个都应该有对应的属性测试
- 使用智能生成器约束输入空间
- 测试应该尽可能避免使用 mock，以保持简单性

### 集成测试

**测试范围**:
- API 端点与数据库的集成
- 认证流程的端到端测试
- 多个组件协作的场景

**测试环境**:
- 使用测试数据库
- 每个测试前清理数据
- 使用 fixtures 准备测试数据

### 前端测试

**测试框架**: Vitest, Vue Test Utils

**测试类型**:
- 组件单元测试
- 用户交互测试
- 路由导航测试

## 安全考虑

### 认证和授权

1. **JWT 令牌**:
   - 使用 HS256 算法签名
   - 设置合理的过期时间（如 1 小时）
   - 提供刷新令牌机制

2. **密码安全**:
   - 使用 bcrypt 加密密码
   - 设置最小密码长度（6 字符）
   - 密码复杂度要求

3. **权限控制**:
   - 基于角色的访问控制（RBAC）
   - 每个端点验证用户权限
   - 数据隔离（用户只能访问自己的数据）

### 输入验证

1. **前端验证**: 提供即时反馈
2. **后端验证**: 作为安全边界，验证所有输入
3. **SQL 注入防护**: 使用 ORM 参数化查询
4. **XSS 防护**: 前端转义用户输入

### CORS 配置

```python
CORS(app, resources={
    r"/api/*": {
        "origins": ["http://localhost:5173"],
        "methods": ["GET", "POST", "PUT", "DELETE"],
        "allow_headers": ["Content-Type", "Authorization"]
    }
})
```

## 性能考虑

### 数据库优化

1. **索引策略**:
   - 在常用查询字段上创建索引
   - 外键自动创建索引
   - 避免过度索引

2. **查询优化**:
   - 使用 eager loading 避免 N+1 查询
   - 分页大数据集
   - 缓存频繁访问的数据

3. **连接池**:
   - 配置合理的连接池大小
   - 设置连接超时

### API 性能

1. **响应压缩**: 启用 gzip 压缩
2. **分页**: 列表接口支持分页
3. **字段选择**: 允许客户端指定需要的字段

## 部署架构

### 开发环境

```
Frontend: http://localhost:5173 (Vite dev server)
Backend: http://localhost:5000 (Flask dev server)
Database: localhost:3306 (MySQL)
```

### 生产环境建议

```
Frontend: Nginx 静态文件服务
Backend: Gunicorn + Flask
Database: MySQL (独立服务器)
反向代理: Nginx
```

### 环境配置

使用环境变量管理配置：

```python
# config.py
class Config:
    SECRET_KEY = os.getenv('SECRET_KEY', 'dev-secret-key')
    SQLALCHEMY_DATABASE_URI = os.getenv('DATABASE_URL')
    JWT_SECRET_KEY = os.getenv('JWT_SECRET_KEY')
    JWT_ACCESS_TOKEN_EXPIRES = timedelta(hours=1)
```

## 开发工作流

### 后端开发

1. 创建虚拟环境
2. 安装依赖: `pip install -r requirements.txt`
3. 配置数据库连接
4. 运行迁移: `flask db upgrade`
5. 启动开发服务器: `flask run`

### 前端开发

1. 安装依赖: `npm install`
2. 配置 API 基础 URL
3. 启动开发服务器: `npm run dev`
4. 构建生产版本: `npm run build`

### 数据库迁移

使用 Flask-Migrate 管理数据库版本：

```bash
# 初始化迁移
flask db init

# 创建迁移
flask db migrate -m "描述"

# 应用迁移
flask db upgrade

# 回滚迁移
flask db downgrade
```

## 技术依赖

### 后端依赖

```
Flask==3.0.0
Flask-SQLAlchemy==3.1.1
Flask-JWT-Extended==4.6.0
Flask-CORS==4.0.0
Flask-Migrate==4.0.5
PyMySQL==1.1.0
bcrypt==4.1.2
python-dotenv==1.0.0
```

### 前端依赖

```
vue@3.4.0
vue-router@4.2.5
axios@1.6.2
element-plus@2.4.4
pinia@2.1.7
```

### 开发依赖

```
pytest==7.4.3
hypothesis==6.92.0
pytest-flask==1.3.0
```
