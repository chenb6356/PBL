# 设计文档 - 教师角色功能

## 概述

本设计文档描述了为在线选课系统添加教师角色功能的技术设计。教师角色功能允许教师用户登录系统，管理自己的课程，查看选课学生信息，并更新课程相关数据。

### 设计目标

1. 扩展现有用户系统以支持教师角色
2. 实现教师与用户账户的关联机制
3. 提供教师专用的API端点和权限控制
4. 创建教师管理界面组件
5. 确保数据安全和权限隔离

## 架构

### 系统架构

```
┌─────────────────────────────────────────────────────────────┐
│                        前端层 (Vue 3)                        │
├─────────────────────────────────────────────────────────────┤
│  教师登录  │  我的课程  │  学生管理  │  课程编辑  │  统计  │
└─────────────────────────────────────────────────────────────┘
                              │
                              ▼
┌─────────────────────────────────────────────────────────────┐
│                      API层 (Flask REST)                      │
├─────────────────────────────────────────────────────────────┤
│  认证中间件  │  教师权限装饰器  │  课程所有权验证         │
└─────────────────────────────────────────────────────────────┘
                              │
                              ▼
┌─────────────────────────────────────────────────────────────┐
│                      业务逻辑层                              │
├─────────────────────────────────────────────────────────────┤
│  教师服务  │  课程服务  │  学生服务  │  统计服务           │
└─────────────────────────────────────────────────────────────┘
                              │
                              ▼
┌─────────────────────────────────────────────────────────────┐
│                      数据访问层 (SQLAlchemy)                 │
├─────────────────────────────────────────────────────────────┤
│  User Model  │  Teacher Model  │  Course Model  │  Enrollment│
└─────────────────────────────────────────────────────────────┘
                              │
                              ▼
┌─────────────────────────────────────────────────────────────┐
│                      数据库层 (MySQL)                        │
└─────────────────────────────────────────────────────────────┘
```

### 数据流

1. **教师登录流程**
   - 教师输入用户名和密码
   - 系统验证凭据并检查教师角色
   - 返回JWT token和教师信息
   - 前端存储token并跳转到教师界面

2. **课程管理流程**
   - 教师请求课程列表
   - 系统验证教师身份
   - 查询该教师的所有课程
   - 返回课程列表和统计信息

3. **学生查看流程**
   - 教师请求某门课程的学生列表
   - 系统验证课程所有权
   - 查询选课记录和学生信息
   - 返回学生列表

## 组件和接口

### 后端组件

#### 1. 数据模型扩展

**User Model 扩展**
```python
class User(db.Model):
    # 现有字段...
    role = db.Column(db.Enum('student', 'admin', 'teacher'))  # 添加teacher角色
    teacher_id = db.Column(db.Integer, db.ForeignKey('teachers.id'))  # 关联教师
    
    # 关系
    teacher_profile = db.relationship('Teacher', back_populates='user', uselist=False)
```

**Teacher Model 扩展**
```python
class Teacher(db.Model):
    # 现有字段...
    user_id = db.Column(db.Integer, db.ForeignKey('users.id'), unique=True)  # 反向关联
    
    # 关系
    user = db.relationship('User', back_populates='teacher_profile', uselist=False)
```

#### 2. API端点

**教师认证端点**
- `POST /api/auth/login` - 教师登录（扩展现有端点）
- `GET /api/auth/teacher-profile` - 获取教师完整信息

**教师课程管理端点**
- `GET /api/teacher/courses` - 获取我的课程列表
- `GET /api/teacher/courses/<course_id>` - 获取课程详情
- `PUT /api/teacher/courses/<course_id>` - 更新课程信息
- `GET /api/teacher/courses/<course_id>/students` - 获取课程学生列表
- `GET /api/teacher/courses/<course_id>/statistics` - 获取课程统计

**教师个人信息端点**
- `GET /api/teacher/profile` - 获取教师个人信息
- `PUT /api/teacher/profile` - 更新教师个人信息

**管理员教师管理端点**
- `POST /api/admin/teachers/<teacher_id>/link-user` - 关联用户账户
- `DELETE /api/admin/teachers/<teacher_id>/unlink-user` - 解除用户关联

#### 3. 权限装饰器

```python
def teacher_required(fn):
    """要求教师角色的装饰器"""
    @wraps(fn)
    def wrapper(*args, **kwargs):
        verify_jwt_in_request()
        current_user_id = int(get_jwt_identity())
        user = User.query.get(current_user_id)
        
        if not user or user.role != 'teacher':
            return jsonify({'error': 'Teacher role required'}), 403
        
        return fn(*args, **kwargs)
    return wrapper

def course_owner_required(fn):
    """要求课程所有权的装饰器"""
    @wraps(fn)
    def wrapper(course_id, *args, **kwargs):
        verify_jwt_in_request()
        current_user_id = int(get_jwt_identity())
        user = User.query.get(current_user_id)
        
        if not user or user.role != 'teacher':
            return jsonify({'error': 'Teacher role required'}), 403
        
        course = Course.query.get(course_id)
        if not course or course.teacher_id != user.teacher_id:
            return jsonify({'error': 'Course ownership required'}), 403
        
        return fn(course_id, *args, **kwargs)
    return wrapper
```

### 前端组件

#### 1. 路由配置

```javascript
{
  path: '/teacher',
  component: TeacherLayout,
  meta: { requiresAuth: true, role: 'teacher' },
  children: [
    { path: 'courses', component: TeacherCourses },
    { path: 'courses/:id', component: CourseDetail },
    { path: 'courses/:id/students', component: CourseStudents },
    { path: 'profile', component: TeacherProfile },
    { path: 'statistics', component: TeacherStatistics }
  ]
}
```

#### 2. Vue组件

**TeacherCourses.vue** - 教师课程列表
- 显示教师的所有课程
- 显示课程状态、选课人数、容量
- 提供编辑和查看学生功能

**CourseDetail.vue** - 课程详情
- 显示课程完整信息
- 允许编辑课程信息
- 显示课程统计

**CourseStudents.vue** - 课程学生列表
- 显示选课学生信息
- 提供搜索和筛选功能
- 支持导出学生名单

**TeacherProfile.vue** - 教师个人信息
- 显示教师详细信息
- 允许编辑个人信息
- 显示关联的用户账户信息

**TeacherStatistics.vue** - 统计信息
- 显示课程统计图表
- 显示学生分布
- 显示容量利用率

#### 3. API服务

```javascript
// teacher.js
export const teacherAPI = {
  // 获取我的课程
  getMyCourses() {
    return apiClient.get('/teacher/courses')
  },
  
  // 获取课程详情
  getCourseDetail(courseId) {
    return apiClient.get(`/teacher/courses/${courseId}`)
  },
  
  // 更新课程
  updateCourse(courseId, data) {
    return apiClient.put(`/teacher/courses/${courseId}`, data)
  },
  
  // 获取课程学生
  getCourseStudents(courseId) {
    return apiClient.get(`/teacher/courses/${courseId}/students`)
  },
  
  // 获取教师信息
  getProfile() {
    return apiClient.get('/teacher/profile')
  },
  
  // 更新教师信息
  updateProfile(data) {
    return apiClient.put('/teacher/profile', data)
  }
}
```

## 数据模型

### 数据库Schema变更

#### 1. users表变更

```sql
-- 添加teacher角色到枚举
ALTER TABLE users MODIFY COLUMN role ENUM('student', 'admin', 'teacher') DEFAULT 'student';

-- 添加teacher_id外键
ALTER TABLE users ADD COLUMN teacher_id INT NULL;
ALTER TABLE users ADD CONSTRAINT fk_user_teacher 
  FOREIGN KEY (teacher_id) REFERENCES teachers(id) ON DELETE SET NULL;
ALTER TABLE users ADD INDEX idx_teacher_id (teacher_id);
```

#### 2. teachers表变更

```sql
-- 添加user_id外键（可选，用于反向关联）
ALTER TABLE teachers ADD COLUMN user_id INT NULL UNIQUE;
ALTER TABLE teachers ADD CONSTRAINT fk_teacher_user 
  FOREIGN KEY (user_id) REFERENCES users(id) ON DELETE SET NULL;
```

### 实体关系图

```
┌─────────────────┐         ┌─────────────────┐
│     User        │         │    Teacher      │
├─────────────────┤         ├─────────────────┤
│ id (PK)         │◄───────┤│ id (PK)         │
│ username        │         │ user_id (FK)    │
│ email           │         │ name            │
│ password_hash   │         │ email           │
│ role            │         │ phone           │
│ teacher_id (FK) ├────────►│ department      │
│ ...             │         │ title           │
└─────────────────┘         │ bio             │
                            │ ...             │
                            └─────────────────┘
                                    │
                                    │ 1:N
                                    ▼
                            ┌─────────────────┐
                            │    Course       │
                            ├─────────────────┤
                            │ id (PK)         │
                            │ teacher_id (FK) │
                            │ code            │
                            │ name            │
                            │ ...             │
                            └─────────────────┘
                                    │
                                    │ 1:N
                                    ▼
                            ┌─────────────────┐
                            │  Enrollment     │
                            ├─────────────────┤
                            │ id (PK)         │
                            │ user_id (FK)    │
                            │ course_id (FK)  │
                            │ status          │
                            │ ...             │
                            └─────────────────┘
```

## 正确性属性

*属性是一个特征或行为，应该在系统的所有有效执行中保持为真——本质上是关于系统应该做什么的正式陈述。属性作为人类可读规范和机器可验证正确性保证之间的桥梁。*

### 属性1：用户-教师关联唯一性
*对于任何*用户账户，当关联到教师信息时，该用户只能关联到一个教师记录，且该教师记录也只能关联到一个用户账户
**验证需求: 1.5, 9.3**

### 属性2：教师角色自动设置
*对于任何*用户账户，当关联到教师信息时，用户的角色应自动设置为'teacher'
**验证需求: 1.2**

### 属性3：教师登录返回完整信息
*对于任何*教师用户，成功登录后返回的数据应包含用户信息和教师详细信息
**验证需求: 2.2**

### 属性4：课程所有权验证
*对于任何*教师和课程，教师只能访问和修改自己负责的课程，访问其他教师的课程应被拒绝
**验证需求: 4.1, 4.3, 5.1, 5.3, 8.1, 8.2**

### 属性5：学生列表数据隔离
*对于任何*教师，查询课程学生列表时，只能获取选修该教师课程的学生信息
**验证需求: 4.2, 8.4**

### 属性6：课程容量约束
*对于任何*课程，更新容量时，新容量必须大于或等于当前选课人数
**验证需求: 5.4**

### 属性7：教师信息同步更新
*对于任何*教师，更新教师信息时，如果更新了邮箱等共享字段，关联的用户账户信息也应同步更新
**验证需求: 6.4**

### 属性8：邮箱唯一性验证
*对于任何*教师，更新邮箱时，新邮箱必须符合格式要求且在系统中唯一
**验证需求: 6.3**

### 属性9：课程统计准确性
*对于任何*课程，统计信息中的选课人数应等于该课程的实际选课记录数
**验证需求: 7.1, 7.3**

### 属性10：权限边界隔离
*对于任何*教师用户，不能访问管理员专用功能，尝试访问应返回权限错误
**验证需求: 8.3**

### 属性11：级联删除处理
*对于任何*教师记录，删除时应保留关联的用户账户，但将用户角色从'teacher'改为'student'
**验证需求: 1.3, 9.4**

### 属性12：Token角色验证
*对于任何*教师用户，生成的JWT token应包含教师角色信息，且访问教师端点时应验证此角色
**验证需求: 2.3, 2.4, 2.5**

## 错误处理

### 错误类型

1. **认证错误**
   - `TEACHER_NOT_FOUND` - 教师信息不存在
   - `INVALID_TEACHER_CREDENTIALS` - 教师凭据无效
   - `TEACHER_ROLE_REQUIRED` - 需要教师角色

2. **授权错误**
   - `COURSE_OWNERSHIP_REQUIRED` - 需要课程所有权
   - `TEACHER_PERMISSION_DENIED` - 教师权限被拒绝
   - `ADMIN_FUNCTION_ACCESS_DENIED` - 不能访问管理员功能

3. **业务逻辑错误**
   - `USER_ALREADY_LINKED` - 用户已关联教师
   - `TEACHER_ALREADY_LINKED` - 教师已关联用户
   - `CAPACITY_BELOW_ENROLLMENT` - 容量小于选课人数
   - `EMAIL_ALREADY_EXISTS` - 邮箱已存在

4. **数据验证错误**
   - `INVALID_EMAIL_FORMAT` - 邮箱格式无效
   - `INVALID_PHONE_FORMAT` - 电话格式无效
   - `REQUIRED_FIELD_MISSING` - 必填字段缺失

### 错误响应格式

```json
{
  "error": {
    "code": "COURSE_OWNERSHIP_REQUIRED",
    "message": "You can only access your own courses",
    "details": {
      "course_id": 123,
      "teacher_id": 456
    }
  }
}
```

## 测试策略

### 单元测试

1. **模型测试**
   - 测试User-Teacher关联创建
   - 测试角色自动设置
   - 测试级联删除行为
   - 测试数据验证方法

2. **API端点测试**
   - 测试教师登录流程
   - 测试课程列表获取
   - 测试课程更新
   - 测试学生列表获取
   - 测试权限验证

3. **权限装饰器测试**
   - 测试teacher_required装饰器
   - 测试course_owner_required装饰器
   - 测试不同角色的访问控制

### 属性测试

使用Hypothesis进行属性测试，每个测试运行至少100次迭代：

1. **属性1测试** - 测试用户-教师关联唯一性
   - 生成随机用户和教师
   - 尝试创建关联
   - 验证唯一性约束

2. **属性4测试** - 测试课程所有权验证
   - 生成随机教师和课程
   - 尝试访问不同所有权的课程
   - 验证访问控制

3. **属性6测试** - 测试课程容量约束
   - 生成随机课程和选课记录
   - 尝试设置不同的容量值
   - 验证容量约束

4. **属性9测试** - 测试课程统计准确性
   - 生成随机课程和选课记录
   - 计算统计信息
   - 验证统计准确性

### 集成测试

1. **完整流程测试**
   - 创建教师账户
   - 教师登录
   - 查看课程列表
   - 更新课程信息
   - 查看学生列表

2. **权限隔离测试**
   - 教师A尝试访问教师B的课程
   - 教师尝试访问管理员功能
   - 学生尝试访问教师功能

3. **数据一致性测试**
   - 更新教师信息后验证用户账户同步
   - 删除教师后验证用户角色变更
   - 课程更新后验证统计信息更新

## 性能考虑

### 数据库优化

1. **索引策略**
   - users.teacher_id 索引
   - teachers.user_id 唯一索引
   - courses.teacher_id 索引

2. **查询优化**
   - 使用JOIN预加载关联数据
   - 使用SELECT指定需要的字段
   - 使用分页减少数据传输

3. **缓存策略**
   - 缓存教师课程列表
   - 缓存课程统计信息
   - 使用Redis存储会话数据

### API性能

1. **响应时间目标**
   - 课程列表查询: < 200ms
   - 学生列表查询: < 300ms
   - 课程更新: < 150ms

2. **并发处理**
   - 使用数据库事务确保一致性
   - 使用乐观锁处理并发更新
   - 使用连接池管理数据库连接

## 安全考虑

### 认证和授权

1. **JWT Token**
   - Token包含用户ID和角色信息
   - Token有效期设置为24小时
   - 使用refresh token支持token刷新

2. **权限验证**
   - 每个教师端点都需要验证教师角色
   - 课程操作需要验证课程所有权
   - 使用装饰器统一权限验证逻辑

### 数据保护

1. **敏感数据**
   - 学生个人信息仅对其选课教师可见
   - 教师只能查看自己的课程数据
   - 密码使用bcrypt加密存储

2. **SQL注入防护**
   - 使用SQLAlchemy ORM
   - 使用参数化查询
   - 验证所有用户输入

3. **XSS防护**
   - 前端对用户输入进行转义
   - API返回数据使用Content-Type: application/json
   - 使用CSP头部限制脚本执行

## 部署考虑

### 数据库迁移

1. **迁移脚本**
   ```python
   # migrations/versions/xxx_add_teacher_role.py
   def upgrade():
       # 添加teacher角色到枚举
       op.execute("ALTER TABLE users MODIFY COLUMN role ENUM('student', 'admin', 'teacher')")
       
       # 添加teacher_id字段
       op.add_column('users', sa.Column('teacher_id', sa.Integer(), nullable=True))
       op.create_foreign_key('fk_user_teacher', 'users', 'teachers', ['teacher_id'], ['id'])
       
       # 添加user_id字段到teachers
       op.add_column('teachers', sa.Column('user_id', sa.Integer(), nullable=True))
       op.create_foreign_key('fk_teacher_user', 'teachers', 'users', ['user_id'], ['id'])
       op.create_unique_constraint('uq_teacher_user_id', 'teachers', ['user_id'])
   
   def downgrade():
       # 回滚操作
       op.drop_constraint('fk_teacher_user', 'teachers')
       op.drop_column('teachers', 'user_id')
       op.drop_constraint('fk_user_teacher', 'users')
       op.drop_column('users', 'teacher_id')
       op.execute("ALTER TABLE users MODIFY COLUMN role ENUM('student', 'admin')")
   ```

2. **数据迁移**
   - 为现有教师创建用户账户
   - 设置默认密码并要求首次登录修改
   - 建立用户-教师关联关系

### 向后兼容

1. **API版本控制**
   - 保持现有API端点不变
   - 新增教师专用端点
   - 使用API版本号管理变更

2. **前端兼容**
   - 保持学生和管理员界面不变
   - 新增教师界面路由
   - 根据用户角色显示不同菜单

## 监控和日志

### 日志记录

1. **操作日志**
   - 记录教师登录
   - 记录课程更新操作
   - 记录权限验证失败

2. **审计日志**
   - 记录用户-教师关联创建
   - 记录课程所有权变更
   - 记录敏感数据访问

### 监控指标

1. **业务指标**
   - 教师活跃用户数
   - 课程更新频率
   - 学生列表查询频率

2. **性能指标**
   - API响应时间
   - 数据库查询时间
   - 错误率

3. **安全指标**
   - 权限验证失败次数
   - 异常访问尝试
   - Token过期率
