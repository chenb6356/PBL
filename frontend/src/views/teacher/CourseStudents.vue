<template>
  <div class="course-students-container">
    <!-- Loading State -->
    <el-card v-if="loading" v-loading="loading" style="min-height: 400px">
      <div style="height: 300px"></div>
    </el-card>

    <!-- Error State -->
    <el-card v-else-if="error">
      <el-result
        icon="error"
        title="加载失败"
        :sub-title="error"
      >
        <template #extra>
          <el-button type="primary" @click="fetchStudents">重试</el-button>
          <el-button @click="goBack">返回</el-button>
        </template>
      </el-result>
    </el-card>

    <!-- Students List Content -->
    <div v-else>
      <!-- Header Card -->
      <el-card class="header-card">
        <div class="header-content">
          <div class="title-section">
            <h2>{{ courseInfo.name }}</h2>
            <p class="course-code">{{ courseInfo.code }}</p>
          </div>
          <div class="header-actions">
            <el-button @click="goBack">
              <el-icon><ArrowLeft /></el-icon>
              返回课程
            </el-button>
            <el-button type="primary" @click="handleExport">
              <el-icon><Download /></el-icon>
              导出学生名单
            </el-button>
          </div>
        </div>
        
        <!-- Statistics -->
        <div class="statistics-section">
          <el-statistic title="选课学生" :value="students.length" />
          <el-statistic title="课程容量" :value="courseInfo.capacity" />
          <el-statistic 
            title="容量利用率" 
            :value="getUtilizationRate()" 
            suffix="%" 
          />
          <el-statistic 
            title="剩余名额" 
            :value="courseInfo.capacity - students.length" 
          />
        </div>
      </el-card>

      <!-- Search and Filter Card -->
      <el-card class="filter-card">
        <el-form :inline="true" :model="filterForm" class="filter-form">
          <el-form-item label="搜索">
            <el-input
              v-model="filterForm.search"
              placeholder="搜索学生姓名、用户名或邮箱"
              clearable
              style="width: 300px"
              @input="handleSearch"
            >
              <template #prefix>
                <el-icon><Search /></el-icon>
              </template>
            </el-input>
          </el-form-item>
          
          <el-form-item label="成绩筛选">
            <el-select
              v-model="filterForm.gradeFilter"
              placeholder="全部"
              clearable
              style="width: 150px"
              @change="handleFilter"
            >
              <el-option label="全部" value="" />
              <el-option label="已评分" value="graded" />
              <el-option label="未评分" value="ungraded" />
            </el-select>
          </el-form-item>
          
          <el-form-item>
            <el-button @click="handleReset">
              <el-icon><RefreshLeft /></el-icon>
              重置
            </el-button>
          </el-form-item>
        </el-form>
      </el-card>

      <!-- Students Table Card -->
      <el-card class="table-card">
        <!-- Empty State -->
        <div v-if="filteredStudents.length === 0 && !filterForm.search" class="empty-state">
          <el-empty description="暂无学生选修此课程">
            <el-text type="info">当课程开放选课后，学生可以选修此课程</el-text>
          </el-empty>
        </div>

        <!-- No Results State -->
        <div v-else-if="filteredStudents.length === 0 && filterForm.search" class="empty-state">
          <el-empty description="未找到匹配的学生">
            <el-text type="info">请尝试其他搜索条件</el-text>
          </el-empty>
        </div>

        <!-- Students Table -->
        <div v-else>
          <el-table
            :data="paginatedStudents"
            stripe
            border
            style="width: 100%"
            :default-sort="{ prop: 'enrollment.enrolled_at', order: 'descending' }"
          >
            <el-table-column
              type="index"
              label="序号"
              width="60"
              :index="getTableIndex"
            />
            
            <el-table-column
              prop="username"
              label="用户名"
              min-width="120"
              sortable
            >
              <template #default="{ row }">
                <el-text>{{ row.username }}</el-text>
              </template>
            </el-table-column>
            
            <el-table-column
              prop="full_name"
              label="姓名"
              min-width="120"
              sortable
            >
              <template #default="{ row }">
                <el-text>{{ row.full_name || '-' }}</el-text>
              </template>
            </el-table-column>
            
            <el-table-column
              prop="email"
              label="邮箱"
              min-width="200"
              sortable
            >
              <template #default="{ row }">
                <el-text>{{ row.email }}</el-text>
              </template>
            </el-table-column>
            
            <el-table-column
              prop="enrollment.enrolled_at"
              label="选课时间"
              min-width="180"
              sortable
            >
              <template #default="{ row }">
                <el-text>{{ formatDate(row.enrollment.enrolled_at) }}</el-text>
              </template>
            </el-table-column>
            
            <el-table-column
              prop="enrollment.grade"
              label="成绩"
              width="100"
              sortable
            >
              <template #default="{ row }">
                <el-tag v-if="row.enrollment.grade !== null" type="success">
                  {{ row.enrollment.grade }}
                </el-tag>
                <el-text v-else type="info">未评分</el-text>
              </template>
            </el-table-column>
            
            <el-table-column
              prop="enrollment.status"
              label="状态"
              width="100"
            >
              <template #default="{ row }">
                <el-tag :type="getStatusTagType(row.enrollment.status)">
                  {{ getStatusText(row.enrollment.status) }}
                </el-tag>
              </template>
            </el-table-column>
          </el-table>

          <!-- Pagination -->
          <div class="pagination-container">
            <el-pagination
              v-model:current-page="pagination.currentPage"
              v-model:page-size="pagination.pageSize"
              :page-sizes="[10, 20, 50, 100]"
              :total="filteredStudents.length"
              layout="total, sizes, prev, pager, next, jumper"
              @size-change="handleSizeChange"
              @current-change="handleCurrentChange"
            />
          </div>
        </div>
      </el-card>
    </div>
  </div>
</template>

<script setup>
import { ref, reactive, computed, onMounted } from 'vue'
import { useRoute, useRouter } from 'vue-router'
import { ElMessage } from 'element-plus'
import { ArrowLeft, Download, Search, RefreshLeft } from '@element-plus/icons-vue'
import { teacherAPI } from '@/api/teacher'

/**
 * CourseStudents Component
 * Validates: Requirements 4.2, 4.4, 10.3
 * 
 * Features:
 * - Display list of students enrolled in the course (Requirement 4.2)
 * - Show student basic information and enrollment status (Requirement 4.4)
 * - Provide search and filter functionality (Requirement 10.3)
 * - Implement pagination for large student lists (Requirement 10.3)
 */

const route = useRoute()
const router = useRouter()

// State
const loading = ref(false)
const error = ref(null)
const students = ref([])
const courseInfo = ref({
  id: null,
  code: '',
  name: '',
  capacity: 0
})

// Filter form
const filterForm = reactive({
  search: '',
  gradeFilter: ''
})

// Pagination
const pagination = reactive({
  currentPage: 1,
  pageSize: 20
})

// Computed
/**
 * Filter students based on search and filter criteria
 */
const filteredStudents = computed(() => {
  let result = students.value

  // Apply search filter
  if (filterForm.search) {
    const searchLower = filterForm.search.toLowerCase()
    result = result.filter(student => {
      return (
        student.username.toLowerCase().includes(searchLower) ||
        (student.full_name && student.full_name.toLowerCase().includes(searchLower)) ||
        student.email.toLowerCase().includes(searchLower)
      )
    })
  }

  // Apply grade filter
  if (filterForm.gradeFilter) {
    if (filterForm.gradeFilter === 'graded') {
      result = result.filter(student => student.enrollment.grade !== null)
    } else if (filterForm.gradeFilter === 'ungraded') {
      result = result.filter(student => student.enrollment.grade === null)
    }
  }

  return result
})

/**
 * Get paginated students for current page
 */
const paginatedStudents = computed(() => {
  const start = (pagination.currentPage - 1) * pagination.pageSize
  const end = start + pagination.pageSize
  return filteredStudents.value.slice(start, end)
})

// Methods
/**
 * Fetch students list from API
 * Validates: Requirements 4.1, 4.2
 */
const fetchStudents = async () => {
  loading.value = true
  error.value = null

  try {
    const courseId = route.params.id
    const response = await teacherAPI.getCourseStudents(courseId)
    
    students.value = response.data.students || []
    courseInfo.value = response.data.course || {
      id: courseId,
      code: '',
      name: '',
      capacity: 0
    }
  } catch (err) {
    console.error('Failed to fetch students:', err)
    error.value = err.response?.data?.error?.message || '加载学生列表失败'
    ElMessage.error(error.value)
  } finally {
    loading.value = false
  }
}

/**
 * Calculate capacity utilization rate
 */
const getUtilizationRate = () => {
  if (!courseInfo.value.capacity || courseInfo.value.capacity === 0) {
    return 0
  }
  return Math.round((students.value.length / courseInfo.value.capacity) * 100)
}

/**
 * Format date string to readable format
 */
const formatDate = (dateString) => {
  if (!dateString) return '-'
  
  try {
    const date = new Date(dateString)
    return date.toLocaleString('zh-CN', {
      year: 'numeric',
      month: '2-digit',
      day: '2-digit',
      hour: '2-digit',
      minute: '2-digit'
    })
  } catch (e) {
    return dateString
  }
}

/**
 * Get status tag type based on enrollment status
 */
const getStatusTagType = (status) => {
  const statusMap = {
    'enrolled': 'success',
    'dropped': 'info',
    'completed': 'primary'
  }
  return statusMap[status] || 'info'
}

/**
 * Get status text in Chinese
 */
const getStatusText = (status) => {
  const statusMap = {
    'enrolled': '已选课',
    'dropped': '已退课',
    'completed': '已完成'
  }
  return statusMap[status] || status
}

/**
 * Get table index for pagination
 */
const getTableIndex = (index) => {
  return (pagination.currentPage - 1) * pagination.pageSize + index + 1
}

/**
 * Handle search input
 */
const handleSearch = () => {
  // Reset to first page when searching
  pagination.currentPage = 1
}

/**
 * Handle filter change
 */
const handleFilter = () => {
  // Reset to first page when filtering
  pagination.currentPage = 1
}

/**
 * Handle reset filters
 */
const handleReset = () => {
  filterForm.search = ''
  filterForm.gradeFilter = ''
  pagination.currentPage = 1
}

/**
 * Handle page size change
 */
const handleSizeChange = (newSize) => {
  pagination.pageSize = newSize
  pagination.currentPage = 1
}

/**
 * Handle current page change
 */
const handleCurrentChange = (newPage) => {
  pagination.currentPage = newPage
}

/**
 * Export students list to CSV
 */
const handleExport = () => {
  try {
    // Prepare CSV content
    const headers = ['序号', '用户名', '姓名', '邮箱', '选课时间', '成绩', '状态']
    const rows = filteredStudents.value.map((student, index) => [
      index + 1,
      student.username,
      student.full_name || '-',
      student.email,
      formatDate(student.enrollment.enrolled_at),
      student.enrollment.grade !== null ? student.enrollment.grade : '未评分',
      getStatusText(student.enrollment.status)
    ])

    // Create CSV string
    const csvContent = [
      headers.join(','),
      ...rows.map(row => row.map(cell => `"${cell}"`).join(','))
    ].join('\n')

    // Add BOM for Excel UTF-8 support
    const BOM = '\uFEFF'
    const blob = new Blob([BOM + csvContent], { type: 'text/csv;charset=utf-8;' })

    // Create download link
    const link = document.createElement('a')
    const url = URL.createObjectURL(blob)
    link.setAttribute('href', url)
    link.setAttribute('download', `${courseInfo.value.code}_学生名单_${new Date().toISOString().split('T')[0]}.csv`)
    link.style.visibility = 'hidden'
    document.body.appendChild(link)
    link.click()
    document.body.removeChild(link)

    ElMessage.success('学生名单导出成功')
  } catch (err) {
    console.error('Failed to export students:', err)
    ElMessage.error('导出学生名单失败')
  }
}

/**
 * Navigate back to course detail
 */
const goBack = () => {
  router.push(`/teacher/courses/${route.params.id}`)
}

// Lifecycle
onMounted(() => {
  fetchStudents()
})
</script>

<style scoped>
.course-students-container {
  padding: 20px;
  max-width: 1400px;
  margin: 0 auto;
}

.header-card {
  margin-bottom: 20px;
}

.header-content {
  display: flex;
  justify-content: space-between;
  align-items: center;
  flex-wrap: wrap;
  gap: 20px;
  margin-bottom: 20px;
  padding-bottom: 20px;
  border-bottom: 2px solid #ebeef5;
}

.title-section h2 {
  margin: 0 0 5px 0;
  font-size: 24px;
  color: #303133;
  font-weight: 600;
}

.course-code {
  margin: 0;
  font-size: 14px;
  color: #909399;
}

.header-actions {
  display: flex;
  gap: 10px;
  flex-wrap: wrap;
}

.statistics-section {
  display: flex;
  gap: 40px;
  align-items: center;
  flex-wrap: wrap;
}

.filter-card {
  margin-bottom: 20px;
}

.filter-form {
  margin: 0;
}

.table-card {
  min-height: 400px;
}

.empty-state {
  display: flex;
  justify-content: center;
  align-items: center;
  min-height: 300px;
}

.pagination-container {
  display: flex;
  justify-content: center;
  margin-top: 20px;
  padding-top: 20px;
  border-top: 1px solid #ebeef5;
}

/* Responsive design */
@media (max-width: 768px) {
  .course-students-container {
    padding: 10px;
  }

  .header-content {
    flex-direction: column;
    align-items: flex-start;
  }

  .header-actions {
    width: 100%;
  }

  .header-actions .el-button {
    flex: 1;
  }

  .statistics-section {
    width: 100%;
    justify-content: space-between;
    gap: 20px;
  }

  .filter-form {
    display: flex;
    flex-direction: column;
  }

  .filter-form .el-form-item {
    margin-right: 0;
    margin-bottom: 10px;
  }

  .filter-form .el-input,
  .filter-form .el-select {
    width: 100% !important;
  }
}
</style>
