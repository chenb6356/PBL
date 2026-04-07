<template>
  <div class="teacher-statistics-container">
    <el-card class="header-card">
      <h2>统计信息</h2>
      <p class="subtitle">查看您的课程统计数据和学生分布情况</p>
    </el-card>

    <div v-loading="loading" class="statistics-content">
      <!-- Summary Statistics -->
      <el-card class="summary-card" shadow="hover">
        <template #header>
          <div class="card-header">
            <span class="card-title">总体概览</span>
            <el-button
              type="primary"
              size="small"
              :icon="RefreshIcon"
              @click="fetchStatistics"
              :loading="loading"
            >
              刷新
            </el-button>
          </div>
        </template>
        
        <div v-if="statistics" class="summary-stats">
          <div class="stat-card">
            <el-statistic title="课程总数" :value="statistics.summary.total_courses">
              <template #suffix>
                <span class="stat-unit">门</span>
              </template>
            </el-statistic>
          </div>
          
          <div class="stat-card">
            <el-statistic title="总容量" :value="statistics.summary.total_capacity">
              <template #suffix>
                <span class="stat-unit">人</span>
              </template>
            </el-statistic>
          </div>
          
          <div class="stat-card">
            <el-statistic title="已选课学生" :value="statistics.summary.total_enrolled">
              <template #suffix>
                <span class="stat-unit">人</span>
              </template>
            </el-statistic>
          </div>
          
          <div class="stat-card">
            <el-statistic title="剩余容量" :value="statistics.summary.total_available">
              <template #suffix>
                <span class="stat-unit">人</span>
              </template>
            </el-statistic>
          </div>
          
          <div class="stat-card highlight">
            <el-statistic 
              title="总体容量利用率" 
              :value="statistics.summary.overall_capacity_utilization"
              :precision="2"
            >
              <template #suffix>
                <span class="stat-unit">%</span>
              </template>
            </el-statistic>
            <el-progress
              :percentage="statistics.summary.overall_capacity_utilization"
              :color="getUtilizationColor(statistics.summary.overall_capacity_utilization)"
              :stroke-width="10"
              class="overall-progress"
            />
          </div>
        </div>
        
        <el-empty v-else description="暂无统计数据" />
      </el-card>

      <!-- Courses by Status -->
      <el-card class="status-card" shadow="hover" v-if="statistics">
        <template #header>
          <div class="card-header">
            <span class="card-title">课程状态分布</span>
          </div>
        </template>
        
        <div class="status-distribution">
          <div 
            v-for="(count, status) in statistics.courses_by_status" 
            :key="status"
            class="status-item"
          >
            <div class="status-info">
              <el-tag 
                :type="status === 'active' ? 'success' : 'info'" 
                size="large"
                class="status-tag"
              >
                {{ status === 'active' ? '开放' : '关闭' }}
              </el-tag>
              <span class="status-count">{{ count }} 门课程</span>
            </div>
            <div class="status-percentage">
              {{ getStatusPercentage(count) }}%
            </div>
          </div>
          
          <el-empty 
            v-if="Object.keys(statistics.courses_by_status).length === 0" 
            description="暂无课程" 
            :image-size="80"
          />
        </div>
      </el-card>

      <!-- Student Distribution by Course -->
      <el-card class="distribution-card" shadow="hover" v-if="statistics">
        <template #header>
          <div class="card-header">
            <span class="card-title">学生分布</span>
            <el-text type="info" size="small">按课程显示选课人数</el-text>
          </div>
        </template>
        
        <div class="distribution-content">
          <div 
            v-for="course in statistics.student_distribution" 
            :key="course.course_id"
            class="course-distribution-item"
          >
            <div class="course-info-header">
              <div class="course-name-section">
                <h4>{{ course.course_name }}</h4>
                <span class="course-code">{{ course.course_code }}</span>
              </div>
              <div class="course-stats-section">
                <el-tag 
                  :type="course.is_full ? 'danger' : 'success'" 
                  size="small"
                >
                  {{ course.is_full ? '已满' : '可选' }}
                </el-tag>
                <span class="enrollment-count">
                  {{ course.enrolled_count }} / {{ course.capacity }}
                </span>
              </div>
            </div>
            
            <div class="course-progress-section">
              <el-progress
                :percentage="course.capacity_utilization"
                :color="getUtilizationColor(course.capacity_utilization)"
                :stroke-width="12"
                :show-text="true"
              >
                <template #default="{ percentage }">
                  <span class="progress-text">{{ percentage }}%</span>
                </template>
              </el-progress>
            </div>
            
            <div class="course-metrics">
              <div class="metric-item">
                <span class="metric-label">已选课</span>
                <span class="metric-value">{{ course.enrolled_count }} 人</span>
              </div>
              <div class="metric-item">
                <span class="metric-label">剩余容量</span>
                <span class="metric-value">
                  {{ course.capacity - course.enrolled_count }} 人
                </span>
              </div>
              <div class="metric-item">
                <span class="metric-label">利用率</span>
                <span class="metric-value">{{ course.capacity_utilization.toFixed(2) }}%</span>
              </div>
            </div>
          </div>
          
          <el-empty 
            v-if="statistics.student_distribution.length === 0" 
            description="暂无课程数据" 
            :image-size="100"
          />
        </div>
      </el-card>

      <!-- Capacity Utilization Analysis -->
      <el-card class="analysis-card" shadow="hover" v-if="statistics && statistics.student_distribution.length > 0">
        <template #header>
          <div class="card-header">
            <span class="card-title">容量利用率分析</span>
          </div>
        </template>
        
        <div class="analysis-content">
          <div class="analysis-section">
            <h4>高利用率课程 (≥80%)</h4>
            <div class="course-list">
              <div 
                v-for="course in getHighUtilizationCourses()" 
                :key="course.course_id"
                class="course-list-item high"
              >
                <span class="course-name">{{ course.course_name }}</span>
                <el-tag type="danger" size="small">{{ course.capacity_utilization.toFixed(1) }}%</el-tag>
              </div>
              <el-empty 
                v-if="getHighUtilizationCourses().length === 0" 
                description="无高利用率课程" 
                :image-size="60"
              />
            </div>
          </div>
          
          <div class="analysis-section">
            <h4>中等利用率课程 (50%-80%)</h4>
            <div class="course-list">
              <div 
                v-for="course in getMediumUtilizationCourses()" 
                :key="course.course_id"
                class="course-list-item medium"
              >
                <span class="course-name">{{ course.course_name }}</span>
                <el-tag type="warning" size="small">{{ course.capacity_utilization.toFixed(1) }}%</el-tag>
              </div>
              <el-empty 
                v-if="getMediumUtilizationCourses().length === 0" 
                description="无中等利用率课程" 
                :image-size="60"
              />
            </div>
          </div>
          
          <div class="analysis-section">
            <h4>低利用率课程 (<50%)</h4>
            <div class="course-list">
              <div 
                v-for="course in getLowUtilizationCourses()" 
                :key="course.course_id"
                class="course-list-item low"
              >
                <span class="course-name">{{ course.course_name }}</span>
                <el-tag type="info" size="small">{{ course.capacity_utilization.toFixed(1) }}%</el-tag>
              </div>
              <el-empty 
                v-if="getLowUtilizationCourses().length === 0" 
                description="无低利用率课程" 
                :image-size="60"
              />
            </div>
          </div>
        </div>
      </el-card>
    </div>
  </div>
</template>

<script setup>
import { ref, onMounted, computed } from 'vue'
import { ElMessage } from 'element-plus'
import { teacherAPI } from '@/api/teacher'

/**
 * TeacherStatistics Component
 * Validates: Requirements 7.1, 7.2, 7.3, 10.5
 * 
 * Features:
 * - Display course statistics (Requirement 7.1)
 * - Show aggregated statistics for all courses (Requirement 7.2)
 * - Display student distribution (Requirement 7.3)
 * - Show capacity utilization (Requirement 7.1, 7.2)
 * - Provide visual data representation (Requirement 10.5)
 */

// State
const loading = ref(false)
const statistics = ref(null)

// Computed
const RefreshIcon = computed(() => 'Refresh')

// Methods
const getUtilizationColor = (percentage) => {
  if (percentage >= 90) return '#f56c6c' // Red for nearly full
  if (percentage >= 70) return '#e6a23c' // Orange for moderately full
  if (percentage >= 50) return '#409eff' // Blue for half full
  return '#67c23a' // Green for low utilization
}

const getStatusPercentage = (count) => {
  if (!statistics.value || !statistics.value.summary.total_courses) return 0
  return ((count / statistics.value.summary.total_courses) * 100).toFixed(1)
}

const getHighUtilizationCourses = () => {
  if (!statistics.value || !statistics.value.student_distribution) return []
  return statistics.value.student_distribution.filter(
    course => course.capacity_utilization >= 80
  )
}

const getMediumUtilizationCourses = () => {
  if (!statistics.value || !statistics.value.student_distribution) return []
  return statistics.value.student_distribution.filter(
    course => course.capacity_utilization >= 50 && course.capacity_utilization < 80
  )
}

const getLowUtilizationCourses = () => {
  if (!statistics.value || !statistics.value.student_distribution) return []
  return statistics.value.student_distribution.filter(
    course => course.capacity_utilization < 50
  )
}

const fetchStatistics = async () => {
  loading.value = true
  try {
    const response = await teacherAPI.getStatistics()
    statistics.value = response.data.statistics
  } catch (error) {
    console.error('Failed to fetch statistics:', error)
    ElMessage.error(error.response?.data?.error?.message || '获取统计信息失败')
  } finally {
    loading.value = false
  }
}

// Lifecycle
onMounted(() => {
  fetchStatistics()
})
</script>

<style scoped>
.teacher-statistics-container {
  padding: 20px;
}

.header-card {
  margin-bottom: 20px;
}

.header-card h2 {
  margin: 0 0 8px 0;
  font-size: 24px;
  color: #303133;
}

.subtitle {
  margin: 0;
  color: #909399;
  font-size: 14px;
}

.statistics-content {
  display: flex;
  flex-direction: column;
  gap: 20px;
}

.card-header {
  display: flex;
  justify-content: space-between;
  align-items: center;
}

.card-title {
  font-size: 18px;
  font-weight: 600;
  color: #303133;
}

/* Summary Statistics */
.summary-card {
  background: linear-gradient(135deg, #667eea 0%, #764ba2 100%);
  color: white;
}

.summary-card :deep(.el-card__header) {
  border-bottom-color: rgba(255, 255, 255, 0.2);
}

.summary-card .card-title {
  color: white;
}

.summary-stats {
  display: grid;
  grid-template-columns: repeat(auto-fit, minmax(180px, 1fr));
  gap: 20px;
}

.stat-card {
  background: rgba(255, 255, 255, 0.15);
  padding: 20px;
  border-radius: 8px;
  backdrop-filter: blur(10px);
  transition: transform 0.2s, background 0.2s;
}

.stat-card:hover {
  transform: translateY(-2px);
  background: rgba(255, 255, 255, 0.2);
}

.stat-card.highlight {
  background: rgba(255, 255, 255, 0.25);
  grid-column: span 2;
}

.stat-card :deep(.el-statistic__head) {
  color: rgba(255, 255, 255, 0.9);
  font-size: 14px;
  margin-bottom: 8px;
}

.stat-card :deep(.el-statistic__content) {
  color: white;
  font-size: 32px;
  font-weight: 700;
}

.stat-unit {
  font-size: 16px;
  margin-left: 4px;
  opacity: 0.9;
}

.overall-progress {
  margin-top: 15px;
}

.overall-progress :deep(.el-progress__text) {
  color: white !important;
}

/* Status Distribution */
.status-distribution {
  display: flex;
  flex-direction: column;
  gap: 15px;
}

.status-item {
  display: flex;
  justify-content: space-between;
  align-items: center;
  padding: 15px;
  background: #f5f7fa;
  border-radius: 8px;
  transition: background 0.2s;
}

.status-item:hover {
  background: #e8eaf0;
}

.status-info {
  display: flex;
  align-items: center;
  gap: 15px;
}

.status-tag {
  font-size: 14px;
  padding: 8px 16px;
}

.status-count {
  font-size: 16px;
  font-weight: 600;
  color: #303133;
}

.status-percentage {
  font-size: 24px;
  font-weight: 700;
  color: #409eff;
}

/* Student Distribution */
.distribution-content {
  display: flex;
  flex-direction: column;
  gap: 20px;
}

.course-distribution-item {
  padding: 20px;
  background: #f5f7fa;
  border-radius: 8px;
  border-left: 4px solid #409eff;
  transition: all 0.2s;
}

.course-distribution-item:hover {
  background: #e8eaf0;
  border-left-color: #667eea;
  transform: translateX(2px);
}

.course-info-header {
  display: flex;
  justify-content: space-between;
  align-items: flex-start;
  margin-bottom: 15px;
}

.course-name-section h4 {
  margin: 0 0 5px 0;
  font-size: 16px;
  color: #303133;
  font-weight: 600;
}

.course-code {
  color: #909399;
  font-size: 13px;
}

.course-stats-section {
  display: flex;
  align-items: center;
  gap: 10px;
}

.enrollment-count {
  font-size: 16px;
  font-weight: 600;
  color: #303133;
}

.course-progress-section {
  margin-bottom: 15px;
}

.progress-text {
  font-weight: 600;
}

.course-metrics {
  display: flex;
  justify-content: space-around;
  padding-top: 15px;
  border-top: 1px solid #dcdfe6;
}

.metric-item {
  display: flex;
  flex-direction: column;
  align-items: center;
  gap: 5px;
}

.metric-label {
  font-size: 12px;
  color: #909399;
}

.metric-value {
  font-size: 14px;
  font-weight: 600;
  color: #303133;
}

/* Capacity Utilization Analysis */
.analysis-content {
  display: grid;
  grid-template-columns: repeat(auto-fit, minmax(300px, 1fr));
  gap: 20px;
}

.analysis-section h4 {
  margin: 0 0 15px 0;
  font-size: 16px;
  color: #303133;
  font-weight: 600;
  padding-bottom: 10px;
  border-bottom: 2px solid #ebeef5;
}

.course-list {
  display: flex;
  flex-direction: column;
  gap: 10px;
}

.course-list-item {
  display: flex;
  justify-content: space-between;
  align-items: center;
  padding: 12px;
  border-radius: 6px;
  transition: all 0.2s;
}

.course-list-item.high {
  background: #fef0f0;
  border-left: 3px solid #f56c6c;
}

.course-list-item.high:hover {
  background: #fde2e2;
}

.course-list-item.medium {
  background: #fdf6ec;
  border-left: 3px solid #e6a23c;
}

.course-list-item.medium:hover {
  background: #faecd8;
}

.course-list-item.low {
  background: #f4f4f5;
  border-left: 3px solid #909399;
}

.course-list-item.low:hover {
  background: #e9e9eb;
}

.course-list-item .course-name {
  font-size: 14px;
  color: #303133;
  font-weight: 500;
}

/* Responsive design */
@media (max-width: 768px) {
  .summary-stats {
    grid-template-columns: 1fr;
  }
  
  .stat-card.highlight {
    grid-column: span 1;
  }
  
  .analysis-content {
    grid-template-columns: 1fr;
  }
  
  .course-info-header {
    flex-direction: column;
    gap: 10px;
  }
  
  .course-stats-section {
    width: 100%;
    justify-content: space-between;
  }
}
</style>
