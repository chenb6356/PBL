<template>
  <div class="teacher-profile-container">
    <el-card class="header-card">
      <h2>教师个人信息</h2>
    </el-card>

    <el-row :gutter="20">
      <!-- Teacher Profile Information Card -->
      <el-col :span="16">
        <el-card class="info-card" v-loading="loading">
          <template #header>
            <div class="card-header">
              <span>教师信息</span>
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
            label-width="120px"
            :disabled="!editMode"
          >
            <el-divider content-position="left">基本信息</el-divider>
            
            <el-form-item label="教师姓名" prop="name">
              <el-input v-model="profileForm.name" placeholder="请输入教师姓名" />
            </el-form-item>
            
            <el-form-item label="邮箱" prop="email">
              <el-input v-model="profileForm.email" type="email" placeholder="请输入邮箱地址" />
            </el-form-item>
            
            <el-form-item label="电话" prop="phone">
              <el-input v-model="profileForm.phone" placeholder="请输入联系电话" />
            </el-form-item>
            
            <el-divider content-position="left">职位信息</el-divider>
            
            <el-form-item label="部门" prop="department">
              <el-input v-model="profileForm.department" placeholder="请输入所属部门" />
            </el-form-item>
            
            <el-form-item label="职称" prop="title">
              <el-input v-model="profileForm.title" placeholder="请输入职称" />
            </el-form-item>
            
            <el-divider content-position="left">个人简介</el-divider>
            
            <el-form-item label="简介" prop="bio">
              <el-input
                v-model="profileForm.bio"
                type="textarea"
                :rows="4"
                placeholder="请输入个人简介"
                maxlength="500"
                show-word-limit
              />
            </el-form-item>
          </el-form>
        </el-card>
      </el-col>

      <!-- User Account Information Card -->
      <el-col :span="8">
        <el-card class="account-card" v-loading="loading">
          <template #header>
            <div class="card-header">
              <span>账户信息</span>
            </div>
          </template>

          <div class="account-info" v-if="profile.user">
            <el-descriptions :column="1" border>
              <el-descriptions-item label="用户名">
                {{ profile.user.username }}
              </el-descriptions-item>
              
              <el-descriptions-item label="账户邮箱">
                {{ profile.user.email }}
              </el-descriptions-item>
              
              <el-descriptions-item label="角色">
                <el-tag type="warning" size="small">教师</el-tag>
              </el-descriptions-item>
              
              <el-descriptions-item label="注册时间">
                {{ formatDate(profile.user.created_at) }}
              </el-descriptions-item>
              
              <el-descriptions-item label="最后登录" v-if="profile.user.last_login">
                {{ formatDate(profile.user.last_login) }}
              </el-descriptions-item>
            </el-descriptions>

            <el-alert
              class="account-notice"
              title="账户信息说明"
              type="info"
              :closable="false"
              show-icon
            >
              <template #default>
                <p>账户信息由系统管理员管理。</p>
                <p>如需修改用户名或账户邮箱，请联系管理员。</p>
              </template>
            </el-alert>
          </div>
          
          <el-empty v-else description="未关联用户账户" />
        </el-card>

        <!-- Statistics Card -->
        <el-card class="stats-card" v-loading="loading" style="margin-top: 20px;">
          <template #header>
            <div class="card-header">
              <span>教学统计</span>
            </div>
          </template>

          <div class="stats-content">
            <el-statistic title="负责课程数" :value="profile.courses_count || 0" />
            <el-divider />
            <el-statistic title="学生总数" :value="profile.students_count || 0" />
          </div>
        </el-card>
      </el-col>
    </el-row>
  </div>
</template>

<script setup>
import { ref, reactive, onMounted } from 'vue'
import { ElMessage } from 'element-plus'
import { teacherAPI } from '@/api/teacher'
import { useAuthStore } from '@/stores/auth'

/**
 * TeacherProfile Component
 * Validates: Requirements 6.1, 6.2, 6.3, 6.5
 * 
 * Features:
 * - Display teacher complete profile information (Requirement 6.1, 6.5)
 * - Display associated user account information (Requirement 6.1)
 * - Edit teacher profile information (Requirement 6.2)
 * - Validate email format and uniqueness (Requirement 6.3)
 * - Synchronize updates with user account (Requirement 6.4)
 */

const authStore = useAuthStore()

// State
const loading = ref(false)
const editMode = ref(false)
const profile = ref({})
const profileFormRef = ref(null)

// Profile form
const profileForm = reactive({
  name: '',
  email: '',
  phone: '',
  department: '',
  title: '',
  bio: ''
})

// Validation rules
const profileRules = {
  name: [
    { required: true, message: '请输入教师姓名', trigger: 'blur' },
    { min: 2, max: 50, message: '姓名长度应为2-50个字符', trigger: 'blur' }
  ],
  email: [
    { required: true, message: '请输入邮箱', trigger: 'blur' },
    { type: 'email', message: '请输入有效的邮箱地址', trigger: 'blur' }
  ],
  phone: [
    { pattern: /^1[3-9]\d{9}$/, message: '请输入有效的手机号码', trigger: 'blur' }
  ],
  department: [
    { max: 100, message: '部门名称不能超过100个字符', trigger: 'blur' }
  ],
  title: [
    { max: 50, message: '职称不能超过50个字符', trigger: 'blur' }
  ],
  bio: [
    { max: 500, message: '简介不能超过500个字符', trigger: 'blur' }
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
    const response = await teacherAPI.getProfile()
    // Backend returns { teacher: {...}, user: {...} }
    profile.value = {
      ...response.data.teacher,
      user: response.data.user,
      courses_count: response.data.teacher?.courses_count || 0,
      students_count: response.data.teacher?.students_count || 0
    }
    
    // Initialize form with profile data
    profileForm.name = profile.value.name || ''
    profileForm.email = profile.value.email || ''
    profileForm.phone = profile.value.phone || ''
    profileForm.department = profile.value.department || ''
    profileForm.title = profile.value.title || ''
    profileForm.bio = profile.value.bio || ''
  } catch (error) {
    console.error('Failed to fetch teacher profile:', error)
    ElMessage.error(error.response?.data?.error || '获取教师信息失败')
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
  profileForm.name = profile.value.name || ''
  profileForm.email = profile.value.email || ''
  profileForm.phone = profile.value.phone || ''
  profileForm.department = profile.value.department || ''
  profileForm.title = profile.value.title || ''
  profileForm.bio = profile.value.bio || ''
  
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
      name: profileForm.name,
      email: profileForm.email,
      phone: profileForm.phone || null,
      department: profileForm.department || null,
      title: profileForm.title || null,
      bio: profileForm.bio || null
    }
    
    // Update profile
    const response = await teacherAPI.updateProfile(updateData)
    
    // Update local profile data - backend returns { profile: { teacher: {...}, user: {...} } }
    const profileData = response.data.profile || response.data
    profile.value = {
      ...profileData.teacher,
      user: profileData.user,
      courses_count: profileData.teacher?.courses_count || 0,
      students_count: profileData.teacher?.students_count || 0
    }
    
    // Update auth store if user data changed
    if (profile.value.user) {
      authStore.user = profile.value.user
      localStorage.setItem('user', JSON.stringify(profile.value.user))
    }
    
    ElMessage.success('教师信息更新成功')
    editMode.value = false
  } catch (error) {
    if (error.errors) {
      // Validation error from form
      return
    }
    console.error('Failed to update teacher profile:', error)
    const errorMessage = error.response?.data?.error || '更新教师信息失败'
    ElMessage.error(errorMessage)
  } finally {
    loading.value = false
  }
}

// Lifecycle
onMounted(() => {
  fetchProfile()
})
</script>

<style scoped>
.teacher-profile-container {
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

.info-card {
  min-height: 600px;
}

.account-card,
.stats-card {
  height: auto;
}

.account-info {
  display: flex;
  flex-direction: column;
  gap: 20px;
}

.account-notice {
  margin-top: 20px;
}

.account-notice p {
  margin: 5px 0;
  font-size: 13px;
  line-height: 1.6;
}

.stats-content {
  display: flex;
  flex-direction: column;
  gap: 10px;
  padding: 10px 0;
}

.el-divider {
  margin: 20px 0;
}

/* Responsive design */
@media (max-width: 992px) {
  .el-col {
    width: 100%;
    margin-bottom: 20px;
  }
}
</style>
