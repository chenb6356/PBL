<template>
  <div class="course-management">
    <el-card>
      <template #header>
        <div class="card-header">
          <h2>课程管理</h2>
          <el-button type="primary" @click="handleCreate">
            <el-icon><Plus /></el-icon>
            新增课程
          </el-button>
        </div>
      </template>

      <!-- Search and Filter -->
      <div class="search-bar">
        <el-input
          v-model="searchQuery"
          placeholder="搜索课程名称或代码"
          clearable
          style="width: 300px"
          @input="handleSearch"
        >
          <template #prefix>
            <el-icon><Search /></el-icon>
          </template>
        </el-input>
        <el-select
          v-model="categoryFilter"
          placeholder="筛选类别"
          clearable
          style="width: 200px; margin-left: 10px"
          @change="handleSearch"
        >
          <el-option label="全部类别" value="" />
          <el-option
            v-for="category in categories"
            :key="category.id"
            :label="category.name"
            :value="category.id"
          />
        </el-select>
        <el-select
          v-model="statusFilter"
          placeholder="筛选状态"
          clearable
          style="width: 150px; margin-left: 10px"
          @change="handleSearch"
        >
          <el-option label="全部状态" value="" />
          <el-option label="启用" value="active" />
          <el-option label="禁用" value="inactive" />
        </el-select>
      </div>

      <!-- Course Table -->
      <el-table
        v-loading="loading"
        :data="filteredCourses"
        stripe
        style="width: 100%; margin-top: 20px"
      >
        <el-table-column prop="id" label="ID" width="60" />
        <el-table-column prop="code" label="课程代码" width="120" />
        <el-table-column prop="name" label="课程名称" width="200" />
        <el-table-column prop="category_name" label="类别" width="120" />
        <el-table-column prop="teacher_name" label="教师" width="120" />
        <el-table-column prop="credits" label="学分" width="80" />
        <el-table-column prop="capacity" label="容量" width="80" />
        <el-table-column prop="schedule" label="时间" width="150" />
        <el-table-column prop="location" label="地点" width="120" />
        <el-table-column prop="status" label="状态" width="80">
          <template #default="{ row }">
            <el-tag :type="row.status === 'active' ? 'success' : 'info'">
              {{ row.status === 'active' ? '启用' : '禁用' }}
            </el-tag>
          </template>
        </el-table-column>
        <el-table-column label="操作" width="180" fixed="right">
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
      :title="dialogMode === 'create' ? '新增课程' : '编辑课程'"
      width="600px"
      @close="resetForm"
    >
      <el-form
        ref="formRef"
        :model="formData"
        :rules="formRules"
        label-width="100px"
      >
        <el-form-item label="课程代码" prop="code">
          <el-input
            v-model="formData.code"
            :disabled="dialogMode === 'edit'"
            placeholder="请输入课程代码"
          />
        </el-form-item>
        <el-form-item label="课程名称" prop="name">
          <el-input
            v-model="formData.name"
            placeholder="请输入课程名称"
          />
        </el-form-item>
        <el-form-item label="课程描述" prop="description">
          <el-input
            v-model="formData.description"
            type="textarea"
            :rows="3"
            placeholder="请输入课程描述"
          />
        </el-form-item>
        <el-form-item label="学分" prop="credits">
          <el-input-number
            v-model="formData.credits"
            :min="1"
            :max="10"
            placeholder="请输入学分"
          />
        </el-form-item>
        <el-form-item label="容量" prop="capacity">
          <el-input-number
            v-model="formData.capacity"
            :min="1"
            :max="500"
            placeholder="请输入容量"
          />
        </el-form-item>
        <el-form-item label="课程类别" prop="category_id">
          <el-select v-model="formData.category_id" placeholder="请选择类别">
            <el-option
              v-for="category in categories"
              :key="category.id"
              :label="category.name"
              :value="category.id"
            />
          </el-select>
        </el-form-item>
        <el-form-item label="授课教师" prop="teacher_id">
          <el-select v-model="formData.teacher_id" placeholder="请选择教师">
            <el-option
              v-for="teacher in teachers"
              :key="teacher.id"
              :label="teacher.name"
              :value="teacher.id"
            />
          </el-select>
        </el-form-item>
        <el-form-item label="上课时间" prop="schedule">
          <el-input
            v-model="formData.schedule"
            placeholder="例如：周一 9:00-11:00"
          />
        </el-form-item>
        <el-form-item label="上课地点" prop="location">
          <el-input
            v-model="formData.location"
            placeholder="请输入上课地点"
          />
        </el-form-item>
        <el-form-item label="状态" prop="status">
          <el-radio-group v-model="formData.status">
            <el-radio label="active">启用</el-radio>
            <el-radio label="inactive">禁用</el-radio>
          </el-radio-group>
        </el-form-item>
      </el-form>
      <template #footer>
        <el-button @click="dialogVisible = false">取消</el-button>
        <el-button type="primary" @click="handleSubmit" :loading="submitting">
          确定
        </el-button>
      </template>
    </el-dialog>
  </div>
</template>

<script setup>
import { ref, reactive, computed, onMounted } from 'vue'
import { ElMessage, ElMessageBox } from 'element-plus'
import { Plus, Search } from '@element-plus/icons-vue'
import { coursesAPI } from '@/api/courses'
import { categoriesAPI } from '@/api/categories'
import { teachersAPI } from '@/api/teachers'

// State
const loading = ref(false)
const submitting = ref(false)
const courses = ref([])
const categories = ref([])
const teachers = ref([])
const searchQuery = ref('')
const categoryFilter = ref('')
const statusFilter = ref('')
const dialogVisible = ref(false)
const dialogMode = ref('create') // 'create' or 'edit'
const formRef = ref(null)

// Form data
const formData = reactive({
  id: null,
  code: '',
  name: '',
  description: '',
  credits: 1,
  capacity: 30,
  category_id: null,
  teacher_id: null,
  schedule: '',
  location: '',
  status: 'active'
})

// Form validation rules
// Validates: Requirements 4.1, 4.2
const formRules = {
  code: [
    { required: true, message: '请输入课程代码', trigger: 'blur' },
    { min: 2, max: 20, message: '课程代码长度在 2 到 20 个字符', trigger: 'blur' }
  ],
  name: [
    { required: true, message: '请输入课程名称', trigger: 'blur' },
    { min: 2, max: 200, message: '课程名称长度在 2 到 200 个字符', trigger: 'blur' }
  ],
  credits: [
    { required: true, message: '请输入学分', trigger: 'blur' }
  ],
  capacity: [
    { required: true, message: '请输入容量', trigger: 'blur' }
  ]
}

// Computed
const filteredCourses = computed(() => {
  let result = courses.value

  // Filter by search query
  if (searchQuery.value) {
    const query = searchQuery.value.toLowerCase()
    result = result.filter(course =>
      course.name.toLowerCase().includes(query) ||
      course.code.toLowerCase().includes(query)
    )
  }

  // Filter by category
  if (categoryFilter.value) {
    result = result.filter(course => course.category_id === categoryFilter.value)
  }

  // Filter by status
  if (statusFilter.value) {
    result = result.filter(course => course.status === statusFilter.value)
  }

  return result
})

// Methods
/**
 * Fetch all courses
 * Validates: Requirements 4.4
 */
async function fetchCourses() {
  loading.value = true
  try {
    const response = await coursesAPI.getCourses()
    courses.value = response.data.courses || []
  } catch (error) {
    ElMessage.error(error.message || '获取课程列表失败')
  } finally {
    loading.value = false
  }
}

/**
 * Fetch all categories
 */
async function fetchCategories() {
  try {
    const response = await categoriesAPI.getCategories()
    categories.value = response.data.categories || []
  } catch (error) {
    ElMessage.error(error.message || '获取类别列表失败')
  }
}

/**
 * Fetch all teachers
 */
async function fetchTeachers() {
  try {
    const response = await teachersAPI.getTeachers()
    teachers.value = response.data.teachers || []
  } catch (error) {
    ElMessage.error(error.message || '获取教师列表失败')
  }
}

/**
 * Handle search
 */
function handleSearch() {
  // Filtering is handled by computed property
}

/**
 * Handle create course
 */
function handleCreate() {
  dialogMode.value = 'create'
  dialogVisible.value = true
}

/**
 * Handle edit course
 * @param {Object} course - Course to edit
 */
function handleEdit(course) {
  dialogMode.value = 'edit'
  formData.id = course.id
  formData.code = course.code
  formData.name = course.name
  formData.description = course.description || ''
  formData.credits = course.credits
  formData.capacity = course.capacity
  formData.category_id = course.category_id
  formData.teacher_id = course.teacher_id
  formData.schedule = course.schedule || ''
  formData.location = course.location || ''
  formData.status = course.status
  dialogVisible.value = true
}

/**
 * Handle delete course
 * Validates: Requirements 4.3
 * @param {Object} course - Course to delete
 */
async function handleDelete(course) {
  try {
    await ElMessageBox.confirm(
      `确定要删除课程 "${course.name}" 吗？此操作将同时删除所有相关的选课记录，不可恢复。`,
      '确认删除',
      {
        confirmButtonText: '确定',
        cancelButtonText: '取消',
        type: 'warning'
      }
    )

    loading.value = true
    await coursesAPI.deleteCourse(course.id)
    ElMessage.success('删除成功')
    await fetchCourses()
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
 * Validates: Requirements 4.1, 4.2
 */
async function handleSubmit() {
  if (!formRef.value) return

  try {
    await formRef.value.validate()
    submitting.value = true

    const courseData = {
      code: formData.code,
      name: formData.name,
      description: formData.description,
      credits: formData.credits,
      capacity: formData.capacity,
      category_id: formData.category_id,
      teacher_id: formData.teacher_id,
      schedule: formData.schedule,
      location: formData.location,
      status: formData.status
    }

    if (dialogMode.value === 'create') {
      await coursesAPI.createCourse(courseData)
      ElMessage.success('创建成功')
    } else {
      await coursesAPI.updateCourse(formData.id, courseData)
      ElMessage.success('更新成功')
    }

    dialogVisible.value = false
    await fetchCourses()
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
  formData.code = ''
  formData.name = ''
  formData.description = ''
  formData.credits = 1
  formData.capacity = 30
  formData.category_id = null
  formData.teacher_id = null
  formData.schedule = ''
  formData.location = ''
  formData.status = 'active'
  if (formRef.value) {
    formRef.value.clearValidate()
  }
}

// Lifecycle
onMounted(async () => {
  await Promise.all([
    fetchCourses(),
    fetchCategories(),
    fetchTeachers()
  ])
})
</script>

<style scoped>
.course-management {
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
</style>
