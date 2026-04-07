<template>
  <div class="profile-container">
    <el-card class="header-card">
      <h2>个人中心</h2>
    </el-card>

    <el-row :gutter="20">
      <!-- Profile Information Card -->
      <el-col :span="12">
        <el-card class="info-card" v-loading="loading">
          <template #header>
            <div class="card-header">
              <span>个人信息</span>
              <el-button
                v-if="!editMode"
                type="primary"
                size="small"
                @click="enableEditMode"
              >
                编辑
              </el-button>
              <div v-else>
                <el-button size="small" @click="cancelEdit">取消</el-button>
                <el-button type="primary" size="small" @click="handleUpdateProfile">
                  保存
                </el-button>
              </div>
            </div>
          </template>

          <el-form
            ref="profileFormRef"
            :model="profileForm"
            :rules="profileRules"
            label-width="100px"
            :disabled="!editMode"
          >
            <el-form-item label="用户名" prop="username">
              <el-input v-model="profileForm.username" />
            </el-form-item>
            
            <el-form-item label="邮箱" prop="email">
              <el-input v-model="profileForm.email" type="email" />
            </el-form-item>
            
            <el-form-item label="姓名" prop="full_name">
              <el-input v-model="profileForm.full_name" />
            </el-form-item>
            
            <el-form-item label="角色">
              <el-tag :type="profile.role === 'admin' ? 'danger' : 'success'">
                {{ profile.role === 'admin' ? '管理员' : '学生' }}
              </el-tag>
            </el-form-item>
            
            <el-form-item label="注册时间">
              <span>{{ formatDate(profile.created_at) }}</span>
            </el-form-item>
            
            <el-form-item label="最后登录" v-if="profile.last_login">
              <span>{{ formatDate(profile.last_login) }}</span>
            </el-form-item>
          </el-form>
        </el-card>
      </el-col>

      <!-- Password Change Card -->
      <el-col :span="12">
        <el-card class="password-card">
          <template #header>
            <div class="card-header">
              <span>修改密码</span>
            </div>
          </template>

          <el-form
            ref="passwordFormRef"
            :model="passwordForm"
            :rules="passwordRules"
            label-width="100px"
          >
            <el-form-item label="旧密码" prop="old_password">
              <el-input
                v-model="passwordForm.old_password"
                type="password"
                show-password
                placeholder="请输入旧密码"
              />
            </el-form-item>
            
            <el-form-item label="新密码" prop="new_password">
              <el-input
                v-model="passwordForm.new_password"
                type="password"
                show-password
                placeholder="请输入新密码（至少6个字符）"
              />
            </el-form-item>
            
            <el-form-item label="确认密码" prop="confirm_password">
              <el-input
                v-model="passwordForm.confirm_password"
                type="password"
                show-password
                placeholder="请再次输入新密码"
              />
            </el-form-item>
            
            <el-form-item>
              <el-button
                type="primary"
                @click="handleUpdatePassword"
                :loading="passwordLoading"
              >
                修改密码
              </el-button>
              <el-button @click="resetPasswordForm">重置</el-button>
            </el-form-item>
          </el-form>
        </el-card>
      </el-col>
    </el-row>
  </div>
</template>

<script setup>
import { ref, reactive, onMounted } from 'vue'
import { ElMessage } from 'element-plus'
import { usersAPI } from '@/api/users'
import { useAuthStore } from '@/stores/auth'

/**
 * Profile Component
 * Validates: Requirements 8.1, 8.2, 8.4
 * 
 * Features:
 * - Display personal information (Requirement 8.1)
 * - Edit personal information (Requirement 8.2)
 * - Change password (Requirement 8.4)
 */

const authStore = useAuthStore()

// State
const loading = ref(false)
const passwordLoading = ref(false)
const editMode = ref(false)
const profile = ref({})
const profileFormRef = ref(null)
const passwordFormRef = ref(null)

// Profile form
const profileForm = reactive({
  username: '',
  email: '',
  full_name: ''
})

// Password form
const passwordForm = reactive({
  old_password: '',
  new_password: '',
  confirm_password: ''
})

// Validation rules
const profileRules = {
  username: [
    { required: true, message: '请输入用户名', trigger: 'blur' },
    { min: 3, max: 50, message: '用户名长度应为3-50个字符', trigger: 'blur' },
    { pattern: /^[a-zA-Z0-9_]+$/, message: '用户名只能包含字母、数字和下划线', trigger: 'blur' }
  ],
  email: [
    { required: true, message: '请输入邮箱', trigger: 'blur' },
    { type: 'email', message: '请输入有效的邮箱地址', trigger: 'blur' }
  ]
}

const validateConfirmPassword = (rule, value, callback) => {
  if (value === '') {
    callback(new Error('请再次输入新密码'))
  } else if (value !== passwordForm.new_password) {
    callback(new Error('两次输入的密码不一致'))
  } else {
    callback()
  }
}

const passwordRules = {
  old_password: [
    { required: true, message: '请输入旧密码', trigger: 'blur' }
  ],
  new_password: [
    { required: true, message: '请输入新密码', trigger: 'blur' },
    { min: 6, message: '密码长度至少为6个字符', trigger: 'blur' }
  ],
  confirm_password: [
    { required: true, message: '请再次输入新密码', trigger: 'blur' },
    { validator: validateConfirmPassword, trigger: 'blur' }
  ]
}

// Methods
const formatDate = (dateString) => {
  if (!dateString) return '-'
  const date = new Date(dateString)
  return date.toLocaleString('zh-CN', {
    year: 'numeric',
    month: '2-digit',
    day: '2-digit',
    hour: '2-digit',
    minute: '2-digit'
  })
}

const fetchProfile = async () => {
  loading.value = true
  try {
    const response = await usersAPI.getMyProfile()
    profile.value = response.data.user || {}
    
    // Initialize form with profile data
    profileForm.username = profile.value.username || ''
    profileForm.email = profile.value.email || ''
    profileForm.full_name = profile.value.full_name || ''
  } catch (error) {
    console.error('Failed to fetch profile:', error)
    ElMessage.error('获取个人信息失败')
  } finally {
    loading.value = false
  }
}

const enableEditMode = () => {
  editMode.value = true
}

const cancelEdit = () => {
  editMode.value = false
  // Reset form to original values
  profileForm.username = profile.value.username || ''
  profileForm.email = profile.value.email || ''
  profileForm.full_name = profile.value.full_name || ''
  
  // Clear validation
  if (profileFormRef.value) {
    profileFormRef.value.clearValidate()
  }
}

const handleUpdateProfile = async () => {
  if (!profileFormRef.value) return
  
  try {
    // Validate form
    await profileFormRef.value.validate()
    
    loading.value = true
    
    // Prepare update data
    const updateData = {
      username: profileForm.username,
      email: profileForm.email,
      full_name: profileForm.full_name || null
    }
    
    // Update profile
    const response = await usersAPI.updateMyProfile(updateData)
    
    // Update local profile data
    profile.value = response.data.user || {}
    
    // Update auth store
    authStore.user = profile.value
    localStorage.setItem('user', JSON.stringify(profile.value))
    
    ElMessage.success('个人信息更新成功')
    editMode.value = false
  } catch (error) {
    if (error.errors) {
      // Validation error
      return
    }
    console.error('Failed to update profile:', error)
    ElMessage.error(error.message || '更新个人信息失败')
  } finally {
    loading.value = false
  }
}

const handleUpdatePassword = async () => {
  if (!passwordFormRef.value) return
  
  try {
    // Validate form
    await passwordFormRef.value.validate()
    
    passwordLoading.value = true
    
    // Prepare password data
    const passwordData = {
      old_password: passwordForm.old_password,
      new_password: passwordForm.new_password
    }
    
    // Update password
    await usersAPI.updateMyPassword(passwordData)
    
    ElMessage.success('密码修改成功')
    
    // Reset form
    resetPasswordForm()
  } catch (error) {
    if (error.errors) {
      // Validation error
      return
    }
    console.error('Failed to update password:', error)
    ElMessage.error(error.message || '修改密码失败')
  } finally {
    passwordLoading.value = false
  }
}

const resetPasswordForm = () => {
  passwordForm.old_password = ''
  passwordForm.new_password = ''
  passwordForm.confirm_password = ''
  
  if (passwordFormRef.value) {
    passwordFormRef.value.clearValidate()
  }
}

// Lifecycle
onMounted(() => {
  fetchProfile()
})
</script>

<style scoped>
.profile-container {
  padding: 20px;
}

.header-card {
  margin-bottom: 20px;
}

.header-card h2 {
  margin: 0;
  font-size: 24px;
  color: #303133;
}

.card-header {
  display: flex;
  justify-content: space-between;
  align-items: center;
}

.info-card,
.password-card {
  min-height: 400px;
}
</style>
