<template>
  <div class="course-detail-container">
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
          <el-button type="primary" @click="fetchCourseDetail">重试</el-button>
          <el-button @click="goBack">返回</el-button>
        </template>
      </el-result>
    </el-card>

    <!-- Course Detail Content -->
    <div v-else-if="course">
      <!-- Header Card -->
      <el-card class="header-card">
        <div class="header-content">
          <div class="title-section">
            <h2>{{ course.name }}</h2>
            <p class="course-code">{{ course.code }}</p>
          </div>
          <div class="header-actions">
            <el-button @click="goBack">
              <el-icon><ArrowLeft /></el-icon>
              返回
            </el-button>
            <el-button
              v-if="!isEditing"
              type="primary"
              @click="handleEdit"
            >
              <el-icon><Edit /></el-icon>
              编辑课程
            </el-button>
            <el-button
              v-if="isEditing"
              @click="handleCancelEdit"
            >
              取消
            </el-button>
            <el-button
              v-if="isEditing"
              type="primary"
              @click="handleSave"
              :loading="saving"
            >
              <el-icon><Check /></el-icon>
              保存
            </el-button>
          </div>
        </div>
      </el-card>

      <!-- View Mode -->
      <el-card v-if="!isEditing" class="content-card">
        <el-descriptions
          :column="2"
          border
          size="large"
        >
          <el-descriptions-item label="课程代码" :span="1">
            {{ course.code }}
          </el-descriptions-item>
          <el-descriptions-item label="课程名称" :span="1">
            {{ course.name }}
          </el-descriptions-item>
          <el-descriptions-item label="学分" :span="1">
            {{ course.credits }}
          </el-descriptions-item>
          <el-descriptions-item label="状态" :span="1">
            <el-tag :type="course.status === 'active' ? 'success' : 'info'" size="large">
              {{ course.status === 'active' ? '开放选课' : '关闭选课' }}
            </el-tag>
          </el-descriptions-item>
          <el-descriptions-item label="课程类别" :span="1">
            {{ course.category?.name || '未分类' }}
          </el-descriptions-item>
          <el-descriptions-item label="容量" :span="1">
            <el-space>
              <span>{{ course.enrolled_count || 0 }} / {{ course.capacity }}</span>
              <el-tag :type="getCapacityTagType()" size="small">
                {{ getUtilizationRate() }}% 利用率
              </el-tag>
            </el-space>
          </el-descriptions-item>
          <el-descriptions-item label="上课时间" :span="2">
            {{ course.schedule || '未设置' }}
          </el-descriptions-item>
          <el-descriptions-item label="上课地点" :span="2">
            {{ course.location || '未设置' }}
          </el-descriptions-item>
          <el-descriptions-item label="课程描述" :span="2">
            <div class="description-content">
              {{ course.description || '暂无描述' }}
            </div>
          </el-descriptions-item>
        </el-descriptions>

        <!-- Capacity Progress -->
        <div class="capacity-section">
          <h3>容量使用情况</h3>
          <el-progress
            :percentage="getUtilizationRate()"
            :color="getProgressColor()"
            :stroke-width="20"
            :text-inside="true"
          />
          <div class="capacity-info">
            <span>已选课: {{ course.enrolled_count || 0 }} 人</span>
            <span>剩余名额: {{ course.capacity - (course.enrolled_count || 0) }} 人</span>
            <span>总容量: {{ course.capacity }} 人</span>
          </div>
        </div>

        <!-- Quick Actions -->
        <div class="quick-actions">
          <el-button
            type="success"
            size="large"
            @click="handleViewStudents"
          >
            <el-icon><User /></el-icon>
            查看选课学生 ({{ course.enrolled_count || 0 }})
          </el-button>
          <el-button
            type="primary"
            size="large"
            @click="handleEdit"
          >
            <el-icon><Edit /></el-icon>
            编辑课程信息
          </el-button>
        </div>
      </el-card>

      <!-- Edit Mode -->
      <el-card v-else class="content-card">
        <el-form
          ref="formRef"
          :model="formData"
          :rules="formRules"
          label-width="120px"
          size="large"
        >
          <el-form-item label="课程代码">
            <el-input
              v-model="course.code"
              disabled
              placeholder="课程代码不可修改"
            />
          </el-form-item>
          
          <el-form-item label="课程名称">
            <el-input
              v-model="course.name"
              disabled
              placeholder="课程名称不可修改"
            />
          </el-form-item>

          <el-form-item label="课程描述" prop="description">
            <el-input
              v-model="formData.description"
              type="textarea"
              :rows="4"
              placeholder="请输入课程描述"
              maxlength="1000"
              show-word-limit
            />
          </el-form-item>

          <el-form-item label="上课时间" prop="schedule">
            <el-input
              v-model="formData.schedule"
              placeholder="例如：周一 9:00-11:00，周三 14:00-16:00"
            />
          </el-form-item>

          <el-form-item label="上课地点" prop="location">
            <el-input
              v-model="formData.location"
              placeholder="请输入上课地点"
            />
          </el-form-item>

          <el-form-item label="课程容量" prop="capacity">
            <el-input-number
              v-model="formData.capacity"
              :min="course.enrolled_count || 0"
              :max="500"
              :step="1"
              placeholder="请输入课程容量"
            />
            <el-text type="info" size="small" style="margin-left: 10px">
              当前选课人数: {{ course.enrolled_count || 0 }}，容量不能小于已选课人数
            </el-text>
          </el-form-item>

          <el-form-item label="课程状态" prop="status">
            <el-radio-group v-model="formData.status">
              <el-radio label="active">开放选课</el-radio>
              <el-radio label="inactive">关闭选课</el-radio>
            </el-radio-group>
            <el-text type="info" size="small" style="display: block; margin-top: 5px">
              关闭选课后，学生将无法选修此课程
            </el-text>
          </el-form-item>
        </el-form>
      </el-card>
    </div>
  </div>
</template>

<script setup>
import { ref, reactive, onMounted, computed } from 'vue'
import { useRoute, useRouter } from 'vue-router'
import { ElMessage, ElMessageBox } from 'element-plus'
import { ArrowLeft, Edit, Check, User } from '@element-plus/icons-vue'
import { teacherAPI } from '@/api/teacher'

/**
 * CourseDetail Component
 * Validates: Requirements 3.2, 5.2, 5.4, 10.4
 * 
 * Features:
 * - Display complete course information (Requirement 3.2)
 * - Allow editing course information (Requirement 5.2)
 * - Validate capacity constraints (Requirement 5.4)
 * - Provide course editing form (Requirement 10.4)
 */

const route = useRoute()
const router = useRouter()

// State
const loading = ref(false)
const saving = ref(false)
const error = ref(null)
const course = ref(null)
const isEditing = ref(false)
const formRef = ref(null)

// Form data
const formData = reactive({
  description: '',
  schedule: '',
  location: '',
  capacity: 0,
  status: 'active'
})

// Form validation rules
// Validates: Requirements 5.2, 5.4
const formRules = computed(() => ({
  description: [
    { max: 1000, message: '课程描述不能超过1000个字符', trigger: 'blur' }
  ],
  schedule: [
    { max: 200, message: '上课时间不能超过200个字符', trigger: 'blur' }
  ],
  location: [
    { max: 200, message: '上课地点不能超过200个字符', trigger: 'blur' }
  ],
  capacity: [
    { required: true, message: '请输入课程容量', trigger: 'blur' },
    { 
      type: 'number', 
      min: course.value?.enrolled_count || 0, 
      message: `容量不能小于当前选课人数 (${course.value?.enrolled_count || 0})`, 
      trigger: 'blur' 
    },
    { 
      type: 'number', 
      max: 500, 
      message: '容量不能超过500', 
      trigger: 'blur' 
    }
  ],
  status: [
    { required: true, message: '请选择课程状态', trigger: 'change' }
  ]
}))

// Methods
/**
 * Fetch course detail
 * Validates: Requirement 3.2
 */
const fetchCourseDetail = async () => {
  loading.value = true
  error.value = null
  
  try {
    const courseId = route.params.id
    const response = await teacherAPI.getCourseDetail(courseId)
    course.value = response.data.course
    
    // Initialize form data
    formData.description = course.value.description || ''
    formData.schedule = course.value.schedule || ''
    formData.location = course.value.location || ''
    formData.capacity = course.value.capacity
    formData.status = course.value.status
  } catch (err) {
    console.error('Failed to fetch course detail:', err)
    error.value = err.response?.data?.error || '加载课程详情失败'
    ElMessage.error(error.value)
  } finally {
    loading.value = false
  }
}

/**
 * Calculate utilization rate
 */
const getUtilizationRate = () => {
  if (!course.value || !course.value.capacity || course.value.capacity === 0) {
    return 0
  }
  const enrolled = course.value.enrolled_count || 0
  return Math.round((enrolled / course.value.capacity) * 100)
}

/**
 * Get capacity tag type based on utilization
 */
const getCapacityTagType = () => {
  const rate = getUtilizationRate()
  if (rate >= 90) return 'danger'
  if (rate >= 70) return 'warning'
  if (rate >= 50) return 'primary'
  return 'success'
}

/**
 * Get progress bar color based on utilization
 */
const getProgressColor = () => {
  const rate = getUtilizationRate()
  if (rate >= 90) return '#f56c6c' // Red for nearly full
  if (rate >= 70) return '#e6a23c' // Orange for moderately full
  if (rate >= 50) return '#409eff' // Blue for half full
  return '#67c23a' // Green for low utilization
}

/**
 * Handle edit button click
 */
const handleEdit = () => {
  isEditing.value = true
  // Reset form data to current course values
  formData.description = course.value.description || ''
  formData.schedule = course.value.schedule || ''
  formData.location = course.value.location || ''
  formData.capacity = course.value.capacity
  formData.status = course.value.status
}

/**
 * Handle cancel edit
 */
const handleCancelEdit = async () => {
  try {
    await ElMessageBox.confirm(
      '确定要取消编辑吗？未保存的更改将丢失。',
      '确认取消',
      {
        confirmButtonText: '确定',
        cancelButtonText: '继续编辑',
        type: 'warning'
      }
    )
    isEditing.value = false
    // Reset form data
    formData.description = course.value.description || ''
    formData.schedule = course.value.schedule || ''
    formData.location = course.value.location || ''
    formData.capacity = course.value.capacity
    formData.status = course.value.status
  } catch {
    // User cancelled, continue editing
  }
}

/**
 * Handle save course updates
 * Validates: Requirements 5.1, 5.2, 5.4, 5.5
 */
const handleSave = async () => {
  if (!formRef.value) return

  try {
    // Validate form
    await formRef.value.validate()
    
    // Confirm if capacity is being reduced
    const currentCapacity = course.value.capacity
    const newCapacity = formData.capacity
    if (newCapacity < currentCapacity) {
      await ElMessageBox.confirm(
        `您正在将课程容量从 ${currentCapacity} 减少到 ${newCapacity}。确定要继续吗？`,
        '确认容量变更',
        {
          confirmButtonText: '确定',
          cancelButtonText: '取消',
          type: 'warning'
        }
      )
    }

    saving.value = true

    // Prepare update data
    const updateData = {
      description: formData.description,
      schedule: formData.schedule,
      location: formData.location,
      capacity: formData.capacity,
      status: formData.status
    }

    // Call API to update course
    const response = await teacherAPI.updateCourse(course.value.id, updateData)
    
    // Update local course data
    course.value = response.data.course
    
    // Exit edit mode
    isEditing.value = false
    
    ElMessage.success('课程信息更新成功')
  } catch (err) {
    if (err !== 'cancel') {
      console.error('Failed to update course:', err)
      const errorMsg = err.response?.data?.error || '更新课程信息失败'
      ElMessage.error(errorMsg)
    }
  } finally {
    saving.value = false
  }
}

/**
 * Navigate to students list
 */
const handleViewStudents = () => {
  router.push(`/teacher/courses/${course.value.id}/students`)
}

/**
 * Go back to courses list
 */
const goBack = () => {
  router.push('/teacher/courses')
}

// Lifecycle
onMounted(() => {
  fetchCourseDetail()
})
</script>

<style scoped>
.course-detail-container {
  padding: 20px;
  max-width: 1200px;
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
}

.title-section h2 {
  margin: 0 0 5px 0;
  font-size: 28px;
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

.content-card {
  margin-bottom: 20px;
}

.description-content {
  line-height: 1.8;
  color: #606266;
  white-space: pre-wrap;
  word-break: break-word;
}

.capacity-section {
  margin-top: 30px;
  padding: 20px;
  background-color: #f5f7fa;
  border-radius: 4px;
}

.capacity-section h3 {
  margin: 0 0 15px 0;
  font-size: 16px;
  color: #303133;
}

.capacity-info {
  display: flex;
  justify-content: space-between;
  margin-top: 15px;
  font-size: 14px;
  color: #606266;
}

.quick-actions {
  display: flex;
  gap: 15px;
  margin-top: 30px;
  padding-top: 20px;
  border-top: 1px solid #ebeef5;
  flex-wrap: wrap;
}

.quick-actions .el-button {
  flex: 1;
  min-width: 200px;
}

/* Responsive design */
@media (max-width: 768px) {
  .course-detail-container {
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

  .capacity-info {
    flex-direction: column;
    gap: 8px;
  }

  .quick-actions {
    flex-direction: column;
  }

  .quick-actions .el-button {
    width: 100%;
  }
}
</style>
