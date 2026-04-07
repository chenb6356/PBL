<template>
  <div class="course-list-container">
    <el-card class="header-card">
      <div class="header-content">
        <h2>课程浏览</h2>
        <div class="filter-section">
          <el-select
            v-model="selectedCategory"
            placeholder="选择课程类别"
            clearable
            @change="handleCategoryChange"
            style="width: 200px"
          >
            <el-option label="全部类别" :value="null" />
            <el-option
              v-for="category in categories"
              :key="category.id"
              :label="category.name"
              :value="category.id"
            />
          </el-select>
        </div>
      </div>
    </el-card>

    <el-card class="courses-card" v-loading="loading">
      <div v-if="courses.length === 0" class="empty-state">
        <el-empty description="暂无课程" />
      </div>
      
      <div v-else class="courses-grid">
        <el-card
          v-for="course in courses"
          :key="course.id"
          class="course-card"
          shadow="hover"
        >
          <div class="course-header">
            <h3>{{ course.name }}</h3>
            <el-tag :type="course.status === 'active' ? 'success' : 'info'">
              {{ course.status === 'active' ? '开放' : '关闭' }}
            </el-tag>
          </div>
          
          <div class="course-info">
            <p class="course-code">课程代码: {{ course.code }}</p>
            <p class="course-description">{{ course.description || '暂无描述' }}</p>
            
            <div class="course-details">
              <el-descriptions :column="1" size="small">
                <el-descriptions-item label="学分">
                  {{ course.credits }}
                </el-descriptions-item>
                <el-descriptions-item label="容量">
                  {{ course.enrolled_count || 0 }} / {{ course.capacity }}
                </el-descriptions-item>
                <el-descriptions-item label="教师">
                  {{ course.teacher?.name || '未分配' }}
                </el-descriptions-item>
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
              v-if="authStore.isStudent"
              type="success"
              size="small"
              :disabled="course.status !== 'active' || isEnrolled(course.id) || isFull(course)"
              @click="handleEnroll(course)"
            >
              {{ isEnrolled(course.id) ? '已选课' : isFull(course) ? '已满' : '选课' }}
            </el-button>
          </div>
        </el-card>
      </div>
    </el-card>

    <!-- Course Details Dialog -->
    <el-dialog
      v-model="detailsDialogVisible"
      :title="selectedCourse?.name"
      width="600px"
    >
      <div v-if="selectedCourse" class="course-details-dialog">
        <el-descriptions :column="1" border>
          <el-descriptions-item label="课程代码">
            {{ selectedCourse.code }}
          </el-descriptions-item>
          <el-descriptions-item label="学分">
            {{ selectedCourse.credits }}
          </el-descriptions-item>
          <el-descriptions-item label="容量">
            {{ selectedCourse.enrolled_count || 0 }} / {{ selectedCourse.capacity }}
          </el-descriptions-item>
          <el-descriptions-item label="教师">
            {{ selectedCourse.teacher?.name || '未分配' }}
          </el-descriptions-item>
          <el-descriptions-item label="教师邮箱" v-if="selectedCourse.teacher?.email">
            {{ selectedCourse.teacher.email }}
          </el-descriptions-item>
          <el-descriptions-item label="类别">
            {{ selectedCourse.category?.name || '未分类' }}
          </el-descriptions-item>
          <el-descriptions-item label="时间" v-if="selectedCourse.schedule">
            {{ selectedCourse.schedule }}
          </el-descriptions-item>
          <el-descriptions-item label="地点" v-if="selectedCourse.location">
            {{ selectedCourse.location }}
          </el-descriptions-item>
          <el-descriptions-item label="状态">
            <el-tag :type="selectedCourse.status === 'active' ? 'success' : 'info'">
              {{ selectedCourse.status === 'active' ? '开放' : '关闭' }}
            </el-tag>
          </el-descriptions-item>
          <el-descriptions-item label="描述">
            {{ selectedCourse.description || '暂无描述' }}
          </el-descriptions-item>
        </el-descriptions>
      </div>
      
      <template #footer>
        <el-button @click="detailsDialogVisible = false">关闭</el-button>
        <el-button
          v-if="authStore.isStudent"
          type="success"
          :disabled="selectedCourse?.status !== 'active' || isEnrolled(selectedCourse?.id) || isFull(selectedCourse)"
          @click="handleEnrollFromDialog"
        >
          {{ isEnrolled(selectedCourse?.id) ? '已选课' : isFull(selectedCourse) ? '已满' : '选课' }}
        </el-button>
      </template>
    </el-dialog>
  </div>
</template>

<script setup>
import { ref, onMounted, computed } from 'vue'
import { ElMessage, ElMessageBox } from 'element-plus'
import { coursesAPI } from '@/api/courses'
import { categoriesAPI } from '@/api/categories'
import { enrollmentsAPI } from '@/api/enrollments'
import { useAuthStore } from '@/stores/auth'

/**
 * CourseList Component
 * Validates: Requirements 4.4, 5.1, 5.2, 7.5
 * 
 * Features:
 * - Display all available courses (Requirement 4.4, 5.1)
 * - Filter courses by category (Requirement 7.5)
 * - View course details (Requirement 5.1)
 * - Enroll in courses (Requirement 5.2)
 */

const authStore = useAuthStore()

// State
const loading = ref(false)
const courses = ref([])
const categories = ref([])
const selectedCategory = ref(null)
const myEnrollments = ref([])
const detailsDialogVisible = ref(false)
const selectedCourse = ref(null)

// Computed
const enrolledCourseIds = computed(() => {
  return new Set(myEnrollments.value.map(e => e.course_id))
})

// Methods
const isEnrolled = (courseId) => {
  return enrolledCourseIds.value.has(courseId)
}

const isFull = (course) => {
  if (!course) return false
  const enrolled = course.enrolled_count || 0
  return enrolled >= course.capacity
}

const fetchCategories = async () => {
  try {
    const response = await categoriesAPI.getCategories()
    categories.value = response.data.categories || []
  } catch (error) {
    console.error('Failed to fetch categories:', error)
    ElMessage.error('获取课程类别失败')
  }
}

const fetchCourses = async () => {
  loading.value = true
  try {
    const params = {}
    if (selectedCategory.value) {
      params.category_id = selectedCategory.value
    }
    
    const response = await coursesAPI.getCourses(params)
    courses.value = response.data.courses || []
  } catch (error) {
    console.error('Failed to fetch courses:', error)
    ElMessage.error('获取课程列表失败')
  } finally {
    loading.value = false
  }
}

const fetchMyEnrollments = async () => {
  if (!authStore.isStudent) return
  
  try {
    const response = await enrollmentsAPI.getMyEnrollments()
    myEnrollments.value = response.data.enrollments || []
  } catch (error) {
    console.error('Failed to fetch enrollments:', error)
  }
}

const handleCategoryChange = () => {
  fetchCourses()
}

const handleViewDetails = (course) => {
  selectedCourse.value = course
  detailsDialogVisible.value = true
}

const handleEnroll = async (course) => {
  try {
    await ElMessageBox.confirm(
      `确定要选择课程 "${course.name}" 吗？`,
      '确认选课',
      {
        confirmButtonText: '确定',
        cancelButtonText: '取消',
        type: 'info'
      }
    )
    
    loading.value = true
    await enrollmentsAPI.createEnrollment({
      course_id: course.id
    })
    
    ElMessage.success('选课成功')
    
    // Refresh data
    await Promise.all([
      fetchCourses(),
      fetchMyEnrollments()
    ])
  } catch (error) {
    if (error === 'cancel') {
      return
    }
    console.error('Failed to enroll:', error)
    ElMessage.error(error.message || '选课失败')
  } finally {
    loading.value = false
  }
}

const handleEnrollFromDialog = async () => {
  if (selectedCourse.value) {
    await handleEnroll(selectedCourse.value)
    detailsDialogVisible.value = false
  }
}

// Lifecycle
onMounted(async () => {
  await Promise.all([
    fetchCategories(),
    fetchCourses(),
    fetchMyEnrollments()
  ])
})
</script>

<style scoped>
.course-list-container {
  padding: 20px;
}

.header-card {
  margin-bottom: 20px;
}

.header-content {
  display: flex;
  justify-content: space-between;
  align-items: center;
}

.header-content h2 {
  margin: 0;
  font-size: 24px;
  color: #303133;
}

.filter-section {
  display: flex;
  gap: 10px;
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
  grid-template-columns: repeat(auto-fill, minmax(350px, 1fr));
  gap: 20px;
}

.course-card {
  display: flex;
  flex-direction: column;
  height: 100%;
}

.course-header {
  display: flex;
  justify-content: space-between;
  align-items: flex-start;
  margin-bottom: 15px;
  padding-bottom: 10px;
  border-bottom: 1px solid #ebeef5;
}

.course-header h3 {
  margin: 0;
  font-size: 18px;
  color: #303133;
  flex: 1;
  margin-right: 10px;
}

.course-info {
  flex: 1;
  margin-bottom: 15px;
}

.course-code {
  color: #909399;
  font-size: 13px;
  margin: 0 0 10px 0;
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
}

.course-details {
  margin-top: 10px;
}

.course-actions {
  display: flex;
  gap: 10px;
  justify-content: flex-end;
  padding-top: 10px;
  border-top: 1px solid #ebeef5;
}

.course-details-dialog {
  padding: 10px 0;
}
</style>
