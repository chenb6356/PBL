# 在线选课系统 - 前端

基于 Vue3 的单页应用

## 技术栈

- Vue 3.4.0
- Vue Router 4.2.5
- Pinia 2.1.7 (状态管理)
- Axios 1.6.2 (HTTP 客户端)
- Element Plus 2.4.4 (UI 组件库)
- Vite 5.0.0 (构建工具)

## 项目结构

```
frontend/
├── src/
│   ├── api/                 # API 接口
│   │   ├── axios.js         # Axios 配置
│   │   ├── auth.js
│   │   ├── users.js
│   │   ├── courses.js
│   │   ├── enrollments.js
│   │   ├── teachers.js
│   │   └── categories.js
│   ├── components/          # 公共组件
│   │   ├── Navigation.vue
│   │   ├── DataTable.vue
│   │   └── FormDialog.vue
│   ├── views/              # 页面视图
│   │   ├── LoginView.vue
│   │   ├── RegisterView.vue
│   │   ├── CourseList.vue
│   │   ├── MyCourses.vue
│   │   ├── Profile.vue
│   │   └── admin/
│   │       ├── UserManagement.vue
│   │       ├── CourseManagement.vue
│   │       ├── TeacherManagement.vue
│   │       └── CategoryManagement.vue
│   ├── stores/             # Pinia 状态管理
│   │   └── auth.js
│   ├── router/             # 路由配置
│   │   └── index.js
│   ├── App.vue             # 根组件
│   └── main.js             # 应用入口
├── index.html              # HTML 模板
├── vite.config.js          # Vite 配置
├── package.json            # 依赖配置
└── .env.example           # 环境变量示例
```

## 安装和运行

### 1. 安装依赖

```bash
npm install
```

### 2. 配置环境变量

复制 `.env.example` 为 `.env` 并修改配置：

```bash
cp .env.example .env
```

### 3. 运行开发服务器

```bash
npm run dev
```

应用将在 http://localhost:5173 启动

### 4. 构建生产版本

```bash
npm run build
```

## 功能模块

### 认证模块
- 用户登录
- 用户注册
- 令牌管理
- 路由守卫

### 学生功能
- 浏览课程列表
- 查看课程详情
- 选课/退课
- 查看我的选课
- 个人信息管理

### 管理员功能
- 用户管理（CRUD）
- 课程管理（CRUD）
- 教师管理（CRUD）
- 类别管理（CRUD）

## 路由

- `/login` - 登录页面
- `/register` - 注册页面
- `/courses` - 课程列表
- `/my-courses` - 我的选课
- `/profile` - 个人中心
- `/admin/users` - 用户管理（管理员）
- `/admin/courses` - 课程管理（管理员）
- `/admin/teachers` - 教师管理（管理员）
- `/admin/categories` - 类别管理（管理员）

## 开发规范

- 使用 Composition API
- 使用 `<script setup>` 语法
- 组件命名使用 PascalCase
- 文件命名使用 PascalCase
