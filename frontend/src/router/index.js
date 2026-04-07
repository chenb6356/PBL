/**
 * 路由配置模块
 * 
 * 定义应用的所有路由和导航守卫，实现：
 * - 路由定义和懒加载
 * - 身份认证检查
 * - 基于角色的访问控制（RBAC）
 * - 页面标题设置
 * - 自动重定向
 * 
 * 角色说明：
 * - student: 学生，可访问课程列表、我的选课、个人中心
 * - teacher: 教师，可访问教师课程管理、学生管理、统计信息
 * - admin: 管理员，可访问用户管理、课程管理、教师管理、类别管理
 */

import { createRouter, createWebHistory } from 'vue-router'
import { useAuthStore } from '@/stores/auth'
import { ElMessage } from 'element-plus'

// ========== 路由定义 ==========

const routes = [
  // 公共路由（无需认证）
  {
    path: '/login',
    name: 'Login',
    component: () => import('@/views/LoginView.vue'),
    meta: { requiresAuth: false, title: '登录' }
  },
  {
    path: '/register',
    name: 'Register',
    component: () => import('@/views/RegisterView.vue'),
    meta: { requiresAuth: false, title: '注册' }
  },
  
  // 根路径重定向
  {
    path: '/',
    redirect: '/courses'
  },
  
  // 通用路由（所有认证用户可访问）
  {
    path: '/courses',
    name: 'Courses',
    component: () => import('@/views/CourseList.vue'),
    meta: { requiresAuth: true, title: '课程列表' }
  },
  {
    path: '/profile',
    name: 'Profile',
    component: () => import('@/views/Profile.vue'),
    meta: { requiresAuth: true, title: '个人中心' }
  },
  
  // 学生路由（仅学生可访问）
  {
    path: '/my-courses',
    name: 'MyCourses',
    component: () => import('@/views/MyCourses.vue'),
    meta: { requiresAuth: true, roles: ['student'], title: '我的选课' }
  },
  
  // 管理员路由（仅管理员可访问）
  {
    path: '/admin/users',
    name: 'UserManagement',
    component: () => import('@/views/admin/UserManagement.vue'),
    meta: { requiresAuth: true, roles: ['admin'], title: '用户管理' }
  },
  {
    path: '/admin/courses',
    name: 'CourseManagement',
    component: () => import('@/views/admin/CourseManagement.vue'),
    meta: { requiresAuth: true, roles: ['admin'], title: '课程管理' }
  },
  {
    path: '/admin/teachers',
    name: 'TeacherManagement',
    component: () => import('@/views/admin/TeacherManagement.vue'),
    meta: { requiresAuth: true, roles: ['admin'], title: '教师管理' }
  },
  {
    path: '/admin/categories',
    name: 'CategoryManagement',
    component: () => import('@/views/admin/CategoryManagement.vue'),
    meta: { requiresAuth: true, roles: ['admin'], title: '类别管理' }
  },
  
  // 教师路由（仅教师可访问）
  {
    path: '/teacher/courses',
    name: 'TeacherCourses',
    component: () => import('@/views/teacher/TeacherCourses.vue'),
    meta: { requiresAuth: true, roles: ['teacher'], title: '我的课程' }
  },
  {
    path: '/teacher/courses/:id',
    name: 'TeacherCourseDetail',
    component: () => import('@/views/teacher/CourseDetail.vue'),
    meta: { requiresAuth: true, roles: ['teacher'], title: '课程详情' }
  },
  {
    path: '/teacher/courses/:id/students',
    name: 'TeacherCourseStudents',
    component: () => import('@/views/teacher/CourseStudents.vue'),
    meta: { requiresAuth: true, roles: ['teacher'], title: '课程学生' }
  },
  {
    path: '/teacher/profile',
    name: 'TeacherProfile',
    component: () => import('@/views/teacher/TeacherProfile.vue'),
    meta: { requiresAuth: true, roles: ['teacher'], title: '教师信息' }
  },
  {
    path: '/teacher/statistics',
    name: 'TeacherStatistics',
    component: () => import('@/views/teacher/TeacherStatistics.vue'),
    meta: { requiresAuth: true, roles: ['teacher'], title: '统计信息' }
  },
  
  // 404路由（捕获所有未匹配的路径）
  {
    path: '/:pathMatch(.*)*',
    name: 'NotFound',
    redirect: '/'
  }
]

// ========== 创建路由实例 ==========

const router = createRouter({
  history: createWebHistory(),
  routes
})

// ========== 导航守卫 ==========

/**
 * 全局前置守卫 - 身份认证和权限控制
 * 
 * 验证需求: Requirements 3.5, 10.4, 10.1, 2.5, 8.3
 * 
 * 功能：
 * 1. 检查路由是否需要认证
 * 2. 未认证用户只能访问公共路由（登录/注册）
 * 3. 已认证用户访问登录/注册页面时自动重定向
 * 4. 基于角色的访问控制（RBAC）
 * 5. 无权限时重定向到对应角色的默认页面
 * 6. 设置页面标题
 * 
 * @param {Object} to - 目标路由对象
 * @param {Object} from - 当前路由对象
 * @param {Function} next - 导航确认函数
 */
router.beforeEach((to, from, next) => {
  const authStore = useAuthStore()
  
  // 获取路由元信息
  const requiresAuth = to.matched.some(record => record.meta.requiresAuth)
  const requiredRoles = to.meta.roles
  
  // 获取用户认证状态
  const isAuthenticated = authStore.isAuthenticated
  const userRole = authStore.user?.role

  // 设置页面标题
  if (to.meta.title) {
    document.title = `${to.meta.title} - 在线选课系统`
  }

  // 检查路由是否需要认证
  if (requiresAuth) {
    // 用户未认证，重定向到登录页
    if (!isAuthenticated) {
      ElMessage.warning('请先登录')
      next({
        path: '/login',
        query: { redirect: to.fullPath } // 保存目标路径，登录后可跳转回来
      })
      return
    }

    // 检查基于角色的访问控制
    if (requiredRoles && requiredRoles.length > 0) {
      // 用户角色不在允许的角色列表中
      if (!userRole || !requiredRoles.includes(userRole)) {
        ElMessage.error('您没有权限访问此页面')
        
        // 根据用户角色重定向到对应的默认页面
        if (userRole === 'admin') {
          next('/admin/users')
        } else if (userRole === 'teacher') {
          next('/teacher/courses')
        } else {
          next('/courses')
        }
        return
      }
    }
  } else {
    // 路由不需要认证（登录/注册页面）
    // 如果用户已认证，重定向到对应的默认页面
    if (isAuthenticated && (to.path === '/login' || to.path === '/register')) {
      if (userRole === 'admin') {
        next('/admin/users')
      } else if (userRole === 'teacher') {
        next('/teacher/courses')
      } else {
        next('/courses')
      }
      return
    }
  }

  // 所有检查通过，允许导航
  next()
})

/**
 * 全局后置钩子 - 错误处理
 * 
 * 在导航完成后执行，用于处理导航失败的情况。
 * 
 * @param {Object} to - 目标路由对象
 * @param {Object} from - 当前路由对象
 * @param {Error} failure - 导航失败错误对象（如果有）
 */
router.afterEach((to, from, failure) => {
  if (failure) {
    console.error('Navigation failed:', failure)
  }
})

export default router
