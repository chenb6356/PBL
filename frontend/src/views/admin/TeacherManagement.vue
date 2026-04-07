<template>
  <div class="teacher-management">
    <el-card>
      <template #header>
        <div class="card-header">
          <h2>教师管理</h2>
          <el-button type="primary" @click="handleCreate">
            <el-icon><Plus /></el-icon>
            新增教师
          </el-button>
        </div>
      </template>

      <!-- Search Bar -->
      <div class="search-bar">
        <el-input
          v-model="searchQuery"
          placeholder="搜索教师姓名或邮箱"
          clearable
          style="width: 300px"
          @input="handleSearch"
        >
          <template #prefix>
            <el-icon><Search /></el-icon>
          </template>
        </el-input>
        <el-input
          v-model="departmentFilter"
          placeholder="筛选院系"
          clearable
          style="width: 200px; margin-left: 10px"
          @input="handleSearch"
        >
        </el-input>
      </div>

      <!-- Teacher Table -->
      <el-table
        v-loading="loading"
        :data="filteredTeachers"
        stripe
        style="width: 100%; margin-top: 20px"
      >
        <el-table-column prop="id" label="ID" width="60" />
        <el-table-column prop="name" label="姓名" width="120" />
        <el-table-column prop="email" label="邮箱" width="200" />
        <el-table-column prop="phone" label="电话" width="150" />
        <el-table-column prop="department" label="院系" width="150" />
        <el-table-column prop="title" label="职称" width="120" />
        <el-table-column prop="bio" label="简介" min-width="200" show-overflow-tooltip />
        <el-table-column label="关联状态" width="150">
          <template #default="{ row }">
            <el-tag v-if="row.user" type="success" size="small">
              已关联用户
            </el-tag>
            <el-tag v-else type="info" size="small">
              未关联
            </el-tag>
          </template>
        </el-table-column>
        <el-table-column prop="created_at" label="创建时间" width="180">
          <template #default="{ row }">
            {{ formatDate(row.created_at) }}
          </template>
        </el-table-column>
        <el-table-column label="操作" width="280" fixed="right">
          <template #default="{ row }">
            <el-button
              type="primary"
              size="small"
              @click="handleEdit(row)"
              link
            >
              编辑
            </el-button>
            <el-button
              v-if="!row.user"
              type="success"
              size="small"
              @click="handleLinkUser(row)"
              link
            >
              关联用户
            </el-button>
            <el-button
              v-else
              type="warning"
              size="small"
              @click="handleUnlinkUser(row)"
              link
            >
              解除关联
            </el-button>
            <el-button
              type="danger"
              size="small"
              @click="handleDelete(row)"
              link
            >
              删除
            </el-button>
          </template>
        </el-table-column>
      </el-table>
    </el-card>

    <!-- Create/Edit Dialog -->
    <el-dialog
      v-model="dialogVisible"
      :title="dialogMode === 'create' ? '新增教师' : '编辑教师'"
      width="600px"
      @close="resetForm"
    >
      <el-form
        ref="formRef"
        :model="formData"
        :rules="formRules"
        label-width="100px"
      >
        <el-form-item label="姓名" prop="name">
          <el-input
            v-model="formData.name"
            placeholder="请输入教师姓名"
          />
        </el-form-item>
        <el-form-item label="邮箱" prop="email">
          <el-input
            v-model="formData.email"
            placeholder="请输入邮箱"
          />
        </el-form-item>
        <el-form-item label="电话" prop="phone">
          <el-input
            v-model="formData.phone"
            placeholder="请输入电话号码"
          />
        </el-form-item>
        <el-form-item label="院系" prop="department">
          <el-input
            v-model="formData.department"
            placeholder="请输入院系"
          />
        </el-form-item>
        <el-form-item label="职称" prop="title">
          <el-input
            v-model="formData.title"
            placeholder="例如：教授、副教授、讲师"
          />
        </el-form-item>
        <el-form-item label="简介" prop="bio">
          <el-input
            v-model="formData.bio"
            type="textarea"
            :rows="4"
            placeholder="请输入教师简介"
          />
        </el-form-item>
      </el-form>
      <template #footer>
        <el-button @click="dialogVisible = false">取消</el-button>
        <el-button type="primary" @click="handleSubmit" :loading="submitting">
          确定
        </el-button>
      </template>
    </el-dialog>

    <!-- User Selection Dialog -->
    <el-dialog
      v-model="linkDialogVisible"
      title="关联用户账户"
      width="600px"
      @close="resetLinkDialog"
    >
      <div class="link-dialog-content">
        <el-alert
          title="提示"
          type="info"
          :closable="false"
          style="margin-bottom: 20px"
        >
          选择一个用户账户关联到教师 "{{ selectedTeacher?.name }}"。关联后，该用户将获得教师角色权限。
        </el-alert>

        <!-- Search Bar -->
        <el-input
          v-model="userSearchQuery"
          placeholder="搜索用户名或邮箱"
          clearable
          style="margin-bottom: 20px"
          @input="handleUserSearch"
        >
          <template #prefix>
            <el-icon><Search /></el-icon>
          </template>
        </el-input>

        <!-- User Table -->
        <el-table
          v-loading="usersLoading"
          :data="filteredUsers"
          stripe
          highlight-current-row
          @current-change="handleUserSelect"
          max-height="400"
        >
          <el-table-column prop="id" label="ID" width="60" />
          <el-table-column prop="username" label="用户名" width="150" />
          <el-table-column prop="email" label="邮箱" min-width="200" />
          <el-table-column prop="role" label="角色" width="100">
            <template #default="{ row }">
              <el-tag v-if="row.role === 'admin'" type="danger" size="small">
                管理员
              </el-tag>
              <el-tag v-else-if="row.role === 'teacher'" type="success" size="small">
                教师
              </el-tag>
              <el-tag v-else type="info" size="small">
                学生
              </el-tag>
            </template>
          </el-table-column>
          <el-table-column label="状态" width="120">
            <template #default="{ row }">
              <el-tag v-if="row.teacher_profile" type="warning" size="small">
                已关联教师
              </el-tag>
              <el-tag v-else type="success" size="small">
                可关联
              </el-tag>
            </template>
          </el-table-column>
        </el-table>
      </div>
      <template #footer>
        <el-button @click="linkDialogVisible = false">取消</el-button>
        <el-button
          type="primary"
          @click="handleConfirmLink"
          :loading="linking"
          :disabled="!selectedUser || selectedUser.teacher_profile"
        >
          确定关联
        </el-button>
      </template>
    </el-dialog>
  </div>
</template>

<script setup>
import { ref, reactive, computed, onMounted } from 'vue'
import { ElMessage, ElMessageBox } from 'element-plus'
import { Plus, Search } from '@element-plus/icons-vue'
import { teachersAPI } from '@/api/teachers'
import { usersAPI } from '@/api/users'

// State
const loading = ref(false)
const submitting = ref(false)
const teachers = ref([])
const searchQuery = ref('')
const departmentFilter = ref('')
const dialogVisible = ref(false)
const dialogMode = ref('create') // 'create' or 'edit'
const formRef = ref(null)

// User linking state
const linkDialogVisible = ref(false)
const usersLoading = ref(false)
const linking = ref(false)
const users = ref([])
const userSearchQuery = ref('')
const selectedTeacher = ref(null)
const selectedUser = ref(null)

// Form data
const formData = reactive({
  id: null,
  name: '',
  email: '',
  phone: '',
  department: '',
  title: '',
  bio: ''
})

// Form validation rules
// Validates: Requirements 6.1, 6.2
const formRules = {
  name: [
    { required: true, message: '请输入教师姓名', trigger: 'blur' },
    { min: 2, max: 100, message: '姓名长度在 2 到 100 个字符', trigger: 'blur' }
  ],
  email: [
    { required: true, message: '请输入邮箱', trigger: 'blur' },
    { type: 'email', message: '请输入有效的邮箱地址', trigger: 'blur' }
  ],
  phone: [
    { pattern: /^1[3-9]\d{9}$/, message: '请输入有效的手机号码', trigger: 'blur' }
  ]
}

// Computed
const filteredTeachers = computed(() => {
  let result = teachers.value

  // Filter by search query
  if (searchQuery.value) {
    const query = searchQuery.value.toLowerCase()
    result = result.filter(teacher =>
      teacher.name.toLowerCase().includes(query) ||
      teacher.email.toLowerCase().includes(query)
    )
  }

  // Filter by department
  if (departmentFilter.value) {
    const dept = departmentFilter.value.toLowerCase()
    result = result.filter(teacher =>
      teacher.department && teacher.department.toLowerCase().includes(dept)
    )
  }

  return result
})

// Computed for filtered users
const filteredUsers = computed(() => {
  let result = users.value

  // Filter by search query
  if (userSearchQuery.value) {
    const query = userSearchQuery.value.toLowerCase()
    result = result.filter(user =>
      user.username.toLowerCase().includes(query) ||
      user.email.toLowerCase().includes(query)
    )
  }

  return result
})

// Methods
/**
 * Fetch all teachers
 * Validates: Requirements 6.4
 */
async function fetchTeachers() {
  loading.value = true
  try {
    const response = await teachersAPI.getTeachers()
    teachers.value = response.data.teachers || []
  } catch (error) {
    ElMessage.error(error.message || '获取教师列表失败')
  } finally {
    loading.value = false
  }
}

/**
 * Handle search
 */
function handleSearch() {
  // Filtering is handled by computed property
}

/**
 * Handle create teacher
 */
function handleCreate() {
  dialogMode.value = 'create'
  dialogVisible.value = true
}

/**
 * Handle edit teacher
 * @param {Object} teacher - Teacher to edit
 */
function handleEdit(teacher) {
  dialogMode.value = 'edit'
  formData.id = teacher.id
  formData.name = teacher.name
  formData.email = teacher.email
  formData.phone = teacher.phone || ''
  formData.department = teacher.department || ''
  formData.title = teacher.title || ''
  formData.bio = teacher.bio || ''
  dialogVisible.value = true
}

/**
 * Handle delete teacher
 * Validates: Requirements 6.3
 * @param {Object} teacher - Teacher to delete
 */
async function handleDelete(teacher) {
  try {
    await ElMessageBox.confirm(
      `确定要删除教师 "${teacher.name}" 吗？此操作不可恢复。`,
      '确认删除',
      {
        confirmButtonText: '确定',
        cancelButtonText: '取消',
        type: 'warning'
      }
    )

    loading.value = true
    await teachersAPI.deleteTeacher(teacher.id)
    ElMessage.success('删除成功')
    await fetchTeachers()
  } catch (error) {
    if (error !== 'cancel') {
      ElMessage.error(error.message || '删除失败')
    }
  } finally {
    loading.value = false
  }
}

/**
 * Handle form submit
 * Validates: Requirements 6.1, 6.2
 */
async function handleSubmit() {
  if (!formRef.value) return

  try {
    await formRef.value.validate()
    submitting.value = true

    const teacherData = {
      name: formData.name,
      email: formData.email,
      phone: formData.phone,
      department: formData.department,
      title: formData.title,
      bio: formData.bio
    }

    if (dialogMode.value === 'create') {
      await teachersAPI.createTeacher(teacherData)
      ElMessage.success('创建成功')
    } else {
      await teachersAPI.updateTeacher(formData.id, teacherData)
      ElMessage.success('更新成功')
    }

    dialogVisible.value = false
    await fetchTeachers()
  } catch (error) {
    if (error.message) {
      ElMessage.error(error.message || '操作失败')
    }
  } finally {
    submitting.value = false
  }
}

/**
 * Reset form
 */
function resetForm() {
  formData.id = null
  formData.name = ''
  formData.email = ''
  formData.phone = ''
  formData.department = ''
  formData.title = ''
  formData.bio = ''
  if (formRef.value) {
    formRef.value.clearValidate()
  }
}

/**
 * Format date
 * @param {string} dateString - Date string to format
 * @returns {string} Formatted date
 */
function formatDate(dateString) {
  if (!dateString) return ''
  const date = new Date(dateString)
  return date.toLocaleString('zh-CN', {
    year: 'numeric',
    month: '2-digit',
    day: '2-digit',
    hour: '2-digit',
    minute: '2-digit'
  })
}

/**
 * Fetch all users for linking
 * Validates: Requirements 1.1
 */
async function fetchUsers() {
  usersLoading.value = true
  try {
    const response = await usersAPI.getUsers()
    users.value = response.data.users || []
  } catch (error) {
    ElMessage.error(error.message || '获取用户列表失败')
  } finally {
    usersLoading.value = false
  }
}

/**
 * Handle user search
 */
function handleUserSearch() {
  // Filtering is handled by computed property
}

/**
 * Handle user selection
 * @param {Object} user - Selected user
 */
function handleUserSelect(user) {
  selectedUser.value = user
}

/**
 * Handle link user button click
 * Validates: Requirements 1.1
 * @param {Object} teacher - Teacher to link user to
 */
async function handleLinkUser(teacher) {
  selectedTeacher.value = teacher
  linkDialogVisible.value = true
  await fetchUsers()
}

/**
 * Handle confirm link
 * Validates: Requirements 1.1, 1.2
 */
async function handleConfirmLink() {
  if (!selectedUser.value || !selectedTeacher.value) {
    ElMessage.warning('请选择一个用户')
    return
  }

  if (selectedUser.value.teacher_profile) {
    ElMessage.warning('该用户已关联其他教师')
    return
  }

  try {
    linking.value = true
    await teachersAPI.linkUser(selectedTeacher.value.id, selectedUser.value.id)
    ElMessage.success('关联成功')
    linkDialogVisible.value = false
    await fetchTeachers()
  } catch (error) {
    ElMessage.error(error.message || '关联失败')
  } finally {
    linking.value = false
  }
}

/**
 * Handle unlink user button click
 * Validates: Requirements 1.3
 * @param {Object} teacher - Teacher to unlink user from
 */
async function handleUnlinkUser(teacher) {
  try {
    await ElMessageBox.confirm(
      `确定要解除教师 "${teacher.name}" 与用户账户的关联吗？解除后，该用户将失去教师权限。`,
      '确认解除关联',
      {
        confirmButtonText: '确定',
        cancelButtonText: '取消',
        type: 'warning'
      }
    )

    loading.value = true
    await teachersAPI.unlinkUser(teacher.id)
    ElMessage.success('解除关联成功')
    await fetchTeachers()
  } catch (error) {
    if (error !== 'cancel') {
      ElMessage.error(error.message || '解除关联失败')
    }
  } finally {
    loading.value = false
  }
}

/**
 * Reset link dialog
 */
function resetLinkDialog() {
  selectedTeacher.value = null
  selectedUser.value = null
  userSearchQuery.value = ''
  users.value = []
}

// Lifecycle
onMounted(() => {
  fetchTeachers()
})
</script>

<style scoped>
.teacher-management {
  padding: 20px;
}

.card-header {
  display: flex;
  justify-content: space-between;
  align-items: center;
}

.card-header h2 {
  margin: 0;
  font-size: 20px;
}

.search-bar {
  display: flex;
  align-items: center;
}

.link-dialog-content {
  padding: 0;
}
</style>
