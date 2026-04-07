<template>
  <div class="my-courses-container">
    <el-card class="header-card">
      <h2>我的选课</h2>
    </el-card>

    <el-card class="courses-card" v-loading="loading">
      <div v-if="enrollments.length === 0" class="empty-state">
        <el-empty description="您还没有选课">
          <el-button type="primary" @click="goToCourseList">
            去选课
          </el-button>
        </el-empty>
      </div>
      
      <el-table
        v-else
        :data="enrollments"
        style="width: 100%"
        stripe
      >
        <el-table-column prop="course.code" label="课程代码" width="120" />
        <el-table-column prop="course.name" label="课程名称" min-width="200" />
        <el-table-column label="学分" width="80" align="center">
          <template #default="{ row }">
            {{ row.course?.credits || '-' }}
          </template>
        </el-table-column>
        <el-table-column label="教师" width="120">
          <template #default="{ row }">
            {{ row.course?.teacher?.name || '未分配' }}
          </template>
        </el-table-column>
        <el-table-column label="类别" width="120">
          <template #default="{ row }">
            {{ row.course?.category?.name || '未分类' }}
          </template>
        </el-table-column>
        <el-table-column label="时间" width="150">
          <template #default="{ row }">
            {{ row.course?.schedule || '-' }}
          </template>
        </el-table-column>
        <el-table-column label="地点" width="120">
          <template #default="{ row }">
            {{ row.course?.location || '-' }}
          </template>
        </el-table-column>
        <el-table-column label="选课时间" width="180">
          <template #default="{ row }">
            {{ formatDate(row.enrolled_at) }}
          </template>
        </el-table-column>
        <el-table-column label="状态" width="100" align="center">
          <template #default="{ row }">
            <el-tag :type="getStatusType(row.status)">
              {{ getStatusText(row.status) }}
            </el-tag>
          </template>
        </el-table-column>
        <el-table-column label="操作" width="150" fixed="right" align="center">
          <template #default="{ row }">
            <el-button
              type="primary"
              size="small"
              link
              @click="handleViewDetails(row)"
            >
              详情
            </el-button>
            <el-button
              type="danger"
              size="small"
              link
              :disabled="row.status !== 'enrolled'"
              @click="handleDrop(row)"
            >
              退课
            </el-button>
          </template>
        </el-table-column>
      </el-table>
    </el-card>

    <!-- Course Details Dialog -->
    <el-dialog
      v-model="detailsDialogVisible"
      :title="selectedEnrollment?.course?.name"
      width="600px"
    >
      <div v-if="selectedEnrollment" class="course-details-dialog">
        <el-descriptions :column="1" border>
          <el-descriptions-item label="课程代码">
            {{ selectedEnrollment.course.code }}
          </el-descriptions-item>
          <el-descriptions-item label="课程名称">
            {{ selectedEnrollment.course.name }}
          </el-descriptions-item>
          <el-descriptions-item label="学分">
            {{ selectedEnrollment.course.credits }}
          </el-descriptions-item>
          <el-descriptions-item label="教师">
            {{ selectedEnrollment.course.teacher?.name || '未分配' }}
          </el-descriptions-item>
          <el-descriptions-item label="教师邮箱" v-if="selectedEnrollment.course.teacher?.email">
            {{ selectedEnrollment.course.teacher.email }}
          </el-descriptions-item>
          <el-descriptions-item label="类别">
            {{ selectedEnrollment.course.category?.name || '未分类' }}
          </el-descriptions-item>
          <el-descriptions-item label="时间" v-if="selectedEnrollment.course.schedule">
            {{ selectedEnrollment.course.schedule }}
          </el-descriptions-item>
          <el-descriptions-item label="地点" v-if="selectedEnrollment.course.location">
            {{ selectedEnrollment.course.location }}
          </el-descriptions-item>
          <el-descriptions-item label="选课时间">
            {{ formatDate(selectedEnrollment.enrolled_at) }}
          </el-descriptions-item>
          <el-descriptions-item label="状态">
            <el-tag :type="getStatusType(selectedEnrollment.status)">
              {{ getStatusText(selectedEnrollment.status) }}
            </el-tag>
          </el-descriptions-item>
          <el-descriptions-item label="成绩" v-if="selectedEnrollment.grade">
            {{ selectedEnrollment.grade }}
          </el-descriptions-item>
          <el-descriptions-item label="课程描述">
            {{ selectedEnrollment.course.description || '暂无描述' }}
          </el-descriptions-item>
        </el-descriptions>
      </div>
      
      <template #footer>
        <el-button @click="detailsDialogVisible = false">关闭</el-button>
        <el-button
          type="danger"
          :disabled="selectedEnrollment?.status !== 'enrolled'"
          @click="handleDropFromDialog"
        >
          退课
        </el-button>
      </template>
    </el-dialog>
  </div>
</template>

<script setup>
import { ref, onMounted } from 'vue'
import { useRouter } from 'vue-router'
import { ElMessage, ElMessageBox } from 'element-plus'
import { enrollmentsAPI } from '@/api/enrollments'

/**
 * MyCourses Component
 * Validates: Requirements 5.4, 5.5
 * 
 * Features:
 * - Display student's enrollment records (Requirement 5.5)
 * - Drop courses (Requirement 5.4)
 */

const router = useRouter()

// State
const loading = ref(false)
const enrollments = ref([])
const detailsDialogVisible = ref(false)
const selectedEnrollment = ref(null)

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

const getStatusType = (status) => {
  const statusMap = {
    'enrolled': 'success',
    'dropped': 'info',
    'completed': 'primary'
  }
  return statusMap[status] || 'info'
}

const getStatusText = (status) => {
  const statusMap = {
    'enrolled': '已选课',
    'dropped': '已退课',
    'completed': '已完成'
  }
  return statusMap[status] || status
}

const fetchEnrollments = async () => {
  loading.value = true
  try {
    const response = await enrollmentsAPI.getMyEnrollments()
    enrollments.value = response.data.enrollments || []
  } catch (error) {
    console.error('Failed to fetch enrollments:', error)
    ElMessage.error('获取选课记录失败')
  } finally {
    loading.value = false
  }
}

const handleViewDetails = (enrollment) => {
  selectedEnrollment.value = enrollment
  detailsDialogVisible.value = true
}

const handleDrop = async (enrollment) => {
  try {
    await ElMessageBox.confirm(
      `确定要退选课程 "${enrollment.course.name}" 吗？`,
      '确认退课',
      {
        confirmButtonText: '确定',
        cancelButtonText: '取消',
        type: 'warning'
      }
    )
    
    loading.value = true
    await enrollmentsAPI.deleteEnrollment(enrollment.id)
    
    ElMessage.success('退课成功')
    
    // Refresh data
    await fetchEnrollments()
  } catch (error) {
    if (error === 'cancel') {
      return
    }
    console.error('Failed to drop course:', error)
    ElMessage.error(error.message || '退课失败')
  } finally {
    loading.value = false
  }
}

const handleDropFromDialog = async () => {
  if (selectedEnrollment.value) {
    await handleDrop(selectedEnrollment.value)
    detailsDialogVisible.value = false
  }
}

const goToCourseList = () => {
  router.push('/courses')
}

// Lifecycle
onMounted(() => {
  fetchEnrollments()
})
</script>

<style scoped>
.my-courses-container {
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

.courses-card {
  min-height: 400px;
}

.empty-state {
  display: flex;
  justify-content: center;
  align-items: center;
  min-height: 300px;
}

.course-details-dialog {
  padding: 10px 0;
}
</style>
