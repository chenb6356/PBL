<template>
  <el-menu
    :default-active="activeRoute"
    mode="horizontal"
    :ellipsis="false"
    class="navigation-menu"
    router
  >
    <!-- Logo/Brand -->
    <div class="brand">
      <h2>在线选课系统</h2>
    </div>

    <!-- Navigation Items -->
    <div class="nav-items">
      <!-- Student Navigation -->
      <template v-if="isStudent">
        <el-menu-item index="/courses">课程列表</el-menu-item>
        <el-menu-item index="/my-courses">我的选课</el-menu-item>
      </template>

      <!-- Teacher Navigation -->
      <template v-if="isTeacher">
        <el-menu-item index="/teacher/courses">我的课程</el-menu-item>
        <el-menu-item index="/teacher/statistics">统计信息</el-menu-item>
        <el-menu-item index="/teacher/profile">教师信息</el-menu-item>
      </template>

      <!-- Admin Navigation -->
      <template v-if="isAdmin">
        <el-sub-menu index="admin">
          <template #title>管理功能</template>
          <el-menu-item index="/admin/users">用户管理</el-menu-item>
          <el-menu-item index="/admin/courses">课程管理</el-menu-item>
          <el-menu-item index="/admin/teachers">教师管理</el-menu-item>
          <el-menu-item index="/admin/categories">类别管理</el-menu-item>
        </el-sub-menu>
      </template>
    </div>

    <!-- User Info and Actions -->
    <div class="user-section">
      <el-dropdown v-if="isAuthenticated" @command="handleCommand">
        <span class="user-info">
          <el-icon><User /></el-icon>
          <span class="username">{{ user?.username }}</span>
          <el-tag :type="roleTagType" size="small" class="role-tag">
            {{ roleText }}
          </el-tag>
        </span>
        <template #dropdown>
          <el-dropdown-menu>
            <el-dropdown-item command="profile">
              <el-icon><User /></el-icon>
              个人中心
            </el-dropdown-item>
            <el-dropdown-item divided command="logout">
              <el-icon><SwitchButton /></el-icon>
              退出登录
            </el-dropdown-item>
          </el-dropdown-menu>
        </template>
      </el-dropdown>
    </div>
  </el-menu>
</template>

<script setup>
import { computed } from 'vue'
import { useRouter, useRoute } from 'vue-router'
import { useAuthStore } from '@/stores/auth'
import { ElMessage, ElMessageBox } from 'element-plus'
import { User, SwitchButton } from '@element-plus/icons-vue'

const router = useRouter()
const route = useRoute()
const authStore = useAuthStore()

// Computed properties
const isAuthenticated = computed(() => authStore.isAuthenticated)
const isAdmin = computed(() => authStore.isAdmin)
const isStudent = computed(() => authStore.isStudent)
const isTeacher = computed(() => authStore.isTeacher)
const user = computed(() => authStore.user)
const activeRoute = computed(() => route.path)

// Role display
const roleText = computed(() => {
  if (isAdmin.value) return '管理员'
  if (isTeacher.value) return '教师'
  return '学生'
})

const roleTagType = computed(() => {
  if (isAdmin.value) return 'danger'
  if (isTeacher.value) return 'success'
  return 'primary'
})

/**
 * Handle dropdown menu commands
 * @param {string} command - Command to execute
 */
const handleCommand = async (command) => {
  if (command === 'profile') {
    router.push('/profile')
  } else if (command === 'logout') {
    await handleLogout()
  }
}

/**
 * Handle user logout
 * Implements logout functionality as per task requirements
 */
const handleLogout = async () => {
  try {
    await ElMessageBox.confirm(
      '确定要退出登录吗？',
      '提示',
      {
        confirmButtonText: '确定',
        cancelButtonText: '取消',
        type: 'warning'
      }
    )

    // Clear authentication data
    authStore.logout()
    
    ElMessage.success('已退出登录')
    
    // Redirect to login page
    router.push('/login')
  } catch (error) {
    // User cancelled logout
    if (error !== 'cancel') {
      console.error('Logout error:', error)
    }
  }
}
</script>

<style scoped>
.navigation-menu {
  display: flex;
  align-items: center;
  padding: 0 20px;
  box-shadow: 0 2px 8px rgba(0, 0, 0, 0.1);
}

.brand {
  margin-right: 40px;
}

.brand h2 {
  font-size: 20px;
  font-weight: 600;
  color: #409eff;
  margin: 0;
  white-space: nowrap;
}

.nav-items {
  flex: 1;
  display: flex;
  align-items: center;
}

.user-section {
  margin-left: auto;
  display: flex;
  align-items: center;
}

.user-info {
  display: flex;
  align-items: center;
  gap: 8px;
  cursor: pointer;
  padding: 8px 12px;
  border-radius: 4px;
  transition: background-color 0.3s;
}

.user-info:hover {
  background-color: #f5f7fa;
}

.username {
  font-size: 14px;
  color: #303133;
  font-weight: 500;
}

.role-tag {
  margin-left: 4px;
}

/* Override Element Plus menu styles */
.navigation-menu.el-menu--horizontal {
  border-bottom: none;
}

.navigation-menu .el-menu-item,
.navigation-menu .el-sub-menu__title {
  font-size: 14px;
  font-weight: 500;
}

.navigation-menu .el-menu-item:hover,
.navigation-menu .el-sub-menu__title:hover {
  background-color: #ecf5ff;
}

.navigation-menu .el-menu-item.is-active {
  color: #409eff;
  border-bottom-color: #409eff;
}
</style>
