<template>
  <div class="teacher-courses-container">
    <el-card class="header-card">
      <div class="header-content">
        <h2>我的课程</h2>
        <div class="header-stats" v-if="!loading && courses.length > 0">
          <el-statistic title="课程总数" :value="courses.length" />
          <el-statistic title="学生总数" :value="totalStudents" />
          <el-statistic title="平均容量利用率" :value="averageUtilization" suffix="%" />
        </div>
      </div>
    </el-card>

    <el-card class="courses-card" v-loading="loading">
      <div v-if="courses.length === 0" class="empty-state">
        <el-empty description="您还没有负责的课程">
          <el-text type="info">请联系管理员为您分配课程</el-text>
        </el-empty>
      </div>
      
      <div v-else class="courses-grid">
        <el-card
          v-for="course in courses"
          :key="course.id"
          class="course-card"
          shadow="hover"
        >
          <div class="course-header">
            <div class="course-title-section">
              <h3>{{ course.name }}</h3>
              <p class="course-code">{{ course.code }}</p>
            </div>
            <el-tag :type="course.status === 'active' ? 'success' : 'info'" size="large">
              {{ course.status === 'active' ? '开放' : '关闭' }}
            </el-tag>
          </div>
          
          <div class="course-info">
            <p class="course-description">{{ course.description || '暂无描述' }}</p>
            
            <div class="course-stats">
              <div class="stat-item">
                <span class="stat-label">学分</span>
                <span class="stat-value">{{ course.credits }}</span>
              </div>
              <div class="stat-item">
                <span class="stat-label">选课人数</span>
                <span class="stat-value">{{ course.enrolled_count || 0 }} / {{ course.capacity }}</span>
              </div>
              <div class="stat-item">
                <span class="stat-label">容量利用率</span>
                <span class="stat-value">{{ getUtilizationRate(course) }}%</span>
              </div>
            </div>

            <el-progress
              :percentage="getUtilizationRate(course)"
              :color="getProgressColor(course)"
              :stroke-width="8"
              class="capacity-progress"
            />
            
            <div class="course-details">
              <el-descriptions :column="1" size="small" border>
                <el-descriptions-item label="类别">
                  {{ course.category?.name || '未分类' }}
                </el-descriptions-item>
                <el-descriptions-item label="时间" v-if="course.schedule">
                  {{ course.schedule }}
                </el-descriptions-item>
                <el-descriptions-item label="地点" v-if="course.location">
                  {{ course.location }}
                </el-descriptions-item>
              </el-descriptions>
            </div>
          </div>
          
          <div class="course-actions">
            <el-button
              type="primary"
              size="small"
              @click="handleViewDetails(course)"
            >
              查看详情
            </el-button>
            <el-button
              type="success"
              size="small"
              @click="handleEditCourse(course)"
            >
              编辑课程
            </el-button>
            <el-button
              type="info"
              size="small"
              @click="handleViewStudents(course)"
            >
              查看学生
            </el-button>
          </div>
        </el-card>
      </div>
    </el-card>

    <!-- Course Details Dialog -->
    <el-dialog
      v-model="detailsDialogVisible"
      :title="selectedCourse?.name"
      width="700px"
    >
      <div v-if="selectedCourse" class="course-details-dialog">
        <el-descriptions :column="2" border>
          <el-descriptions-item label="课程代码" :span="1">
            {{ selectedCourse.code }}
          </el-descriptions-item>
          <el-descriptions-item label="课程名称" :span="1">
            {{ selectedCourse.name }}
          </el-descriptions-item>
          <el-descriptions-item label="学分" :span="1">
            {{ selectedCourse.credits }}
          </el-descriptions-item>
          <el-descriptions-item label="状态" :span="1">
            <el-tag :type="selectedCourse.status === 'active' ? 'success' : 'info'">
              {{ selectedCourse.status === 'active' ? '开放' : '关闭' }}
            </el-tag>
          </el-descriptions-item>
          <el-descriptions-item label="容量" :span="1">
            {{ selectedCourse.enrolled_count || 0 }} / {{ selectedCourse.capacity }}
          </el-descriptions-item>
          <el-descriptions-item label="容量利用率" :span="1">
            {{ getUtilizationRate(selectedCourse) }}%
          </el-descriptions-item>
          <el-descriptions-item label="类别" :span="2">
            {{ selectedCourse.category?.name || '未分类' }}
          </el-descriptions-item>
          <el-descriptions-item label="时间" :span="2" v-if="selectedCourse.schedule">
            {{ selectedCourse.schedule }}
          </el-descriptions-item>
          <el-descriptions-item label="地点" :span="2" v-if="selectedCourse.location">
            {{ selectedCourse.location }}
          </el-descriptions-item>
          <el-descriptions-item label="课程描述" :span="2">
            {{ selectedCourse.description || '暂无描述' }}
          </el-descriptions-item>
        </el-descriptions>
      </div>
      
      <template #footer>
        <el-button @click="detailsDialogVisible = false">关闭</el-button>
        <el-button type="success" @click="handleEditFromDialog">
          编辑课程
        </el-button>
        <el-button type="info" @click="handleViewStudentsFromDialog">
          查看学生
        </el-button>
      </template>
    </el-dialog>
  </div>
</template>

<script setup>
import { ref, onMounted, computed } from 'vue'
import { useRouter } from 'vue-router'
import { ElMessage } from 'element-plus'
import { teacherAPI } from '@/api/teacher'

/**
 * TeacherCourses Component
 * Validates: Requirements 3.1, 3.4, 3.5, 10.2
 * 
 * Features:
 * - Display teacher's courses list (Requirement 3.1)
 * - Show course status information (Requirement 3.4)
 * - Display capacity and enrollment count (Requirement 3.5)
 * - Provide edit and view students functionality (Requirement 10.2)
 */

const router = useRouter()

// State
const loading = ref(false)
const courses = ref([])
const detailsDialogVisible = ref(false)
const selectedCourse = ref(null)

// Computed
const totalStudents = computed(() => {
  return courses.value.reduce((sum, course) => sum + (course.enrolled_count || 0), 0)
})

const averageUtilization = computed(() => {
  if (courses.value.length === 0) return 0
  const totalUtilization = courses.value.reduce((sum, course) => {
    return sum + getUtilizationRate(course)
  }, 0)
  return Math.round(totalUtilization / courses.value.length)
})

// Methods
const getUtilizationRate = (course) => {
  if (!course || !course.capacity || course.capacity === 0) return 0
  const enrolled = course.enrolled_count || 0
  return Math.round((enrolled / course.capacity) * 100)
}

const getProgressColor = (course) => {
  const rate = getUtilizationRate(course)
  if (rate >= 90) return '#f56c6c' // Red for nearly full
  if (rate >= 70) return '#e6a23c' // Orange for moderately full
  if (rate >= 50) return '#409eff' // Blue for half full
  return '#67c23a' // Green for low utilization
}

const fetchCourses = async () => {
  loading.value = true
  try {
    const response = await teacherAPI.getMyCourses()
    courses.value = response.data.courses || []
  } catch (error) {
    console.error('Failed to fetch courses:', error)
    ElMessage.error(error.response?.data?.error || '获取课程列表失败')
  } finally {
    loading.value = false
  }
}

const handleViewDetails = (course) => {
  selectedCourse.value = course
  detailsDialogVisible.value = true
}

const handleEditCourse = (course) => {
  router.push(`/teacher/courses/${course.id}`)
}

const handleViewStudents = (course) => {
  router.push(`/teacher/courses/${course.id}/students`)
}

const handleEditFromDialog = () => {
  if (selectedCourse.value) {
    detailsDialogVisible.value = false
    handleEditCourse(selectedCourse.value)
  }
}

const handleViewStudentsFromDialog = () => {
  if (selectedCourse.value) {
    detailsDialogVisible.value = false
    handleViewStudents(selectedCourse.value)
  }
}

// Lifecycle
onMounted(() => {
  fetchCourses()
})
</script>

<style scoped>
.teacher-courses-container {
  padding: 20px;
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
}

.header-content h2 {
  margin: 0;
  font-size: 24px;
  color: #303133;
}

.header-stats {
  display: flex;
  gap: 40px;
  align-items: center;
}

.courses-card {
  min-height: 400px;
}

.empty-state {
  display: flex;
  justify-content: center;
  align-items: center;
  min-height: 300px;
}

.courses-grid {
  display: grid;
  grid-template-columns: repeat(auto-fill, minmax(400px, 1fr));
  gap: 20px;
}

.course-card {
  display: flex;
  flex-direction: column;
  height: 100%;
  transition: transform 0.2s;
}

.course-card:hover {
  transform: translateY(-2px);
}

.course-header {
  display: flex;
  justify-content: space-between;
  align-items: flex-start;
  margin-bottom: 15px;
  padding-bottom: 15px;
  border-bottom: 2px solid #ebeef5;
}

.course-title-section {
  flex: 1;
  margin-right: 10px;
}

.course-title-section h3 {
  margin: 0 0 5px 0;
  font-size: 18px;
  color: #303133;
  font-weight: 600;
}

.course-code {
  color: #909399;
  font-size: 13px;
  margin: 0;
}

.course-info {
  flex: 1;
  margin-bottom: 15px;
}

.course-description {
  color: #606266;
  font-size: 14px;
  margin: 0 0 15px 0;
  line-height: 1.5;
  display: -webkit-box;
  -webkit-line-clamp: 2;
  -webkit-box-orient: vertical;
  overflow: hidden;
  min-height: 42px;
}

.course-stats {
  display: flex;
  justify-content: space-between;
  margin-bottom: 15px;
  padding: 12px;
  background-color: #f5f7fa;
  border-radius: 4px;
}

.stat-item {
  display: flex;
  flex-direction: column;
  align-items: center;
  gap: 4px;
}

.stat-label {
  font-size: 12px;
  color: #909399;
}

.stat-value {
  font-size: 16px;
  font-weight: 600;
  color: #303133;
}

.capacity-progress {
  margin-bottom: 15px;
}

.course-details {
  margin-top: 15px;
}

.course-actions {
  display: flex;
  gap: 8px;
  justify-content: flex-end;
  padding-top: 15px;
  border-top: 1px solid #ebeef5;
  flex-wrap: wrap;
}

.course-details-dialog {
  padding: 10px 0;
}

/* Responsive design */
@media (max-width: 768px) {
  .header-content {
    flex-direction: column;
    align-items: flex-start;
  }
  
  .header-stats {
    width: 100%;
    justify-content: space-between;
    gap: 20px;
  }
  
  .courses-grid {
    grid-template-columns: 1fr;
  }
  
  .course-actions {
    flex-direction: column;
  }
  
  .course-actions .el-button {
    width: 100%;
  }
}
</style>
