<template>
  <div class="category-management">
    <el-card>
      <template #header>
        <div class="card-header">
          <h2>课程类别管理</h2>
          <el-button type="primary" @click="handleCreate">
            <el-icon><Plus /></el-icon>
            新增类别
          </el-button>
        </div>
      </template>

      <!-- Search Bar -->
      <div class="search-bar">
        <el-input
          v-model="searchQuery"
          placeholder="搜索类别名称"
          clearable
          style="width: 300px"
          @input="handleSearch"
        >
          <template #prefix>
            <el-icon><Search /></el-icon>
          </template>
        </el-input>
      </div>

      <!-- Category Table -->
      <el-table
        v-loading="loading"
        :data="filteredCategories"
        stripe
        style="width: 100%; margin-top: 20px"
      >
        <el-table-column prop="id" label="ID" width="80" />
        <el-table-column prop="name" label="类别名称" width="200" />
        <el-table-column prop="description" label="描述" min-width="300" show-overflow-tooltip />
        <el-table-column prop="created_at" label="创建时间" width="180">
          <template #default="{ row }">
            {{ formatDate(row.created_at) }}
          </template>
        </el-table-column>
        <el-table-column prop="updated_at" label="更新时间" width="180">
          <template #default="{ row }">
            {{ formatDate(row.updated_at) }}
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
      :title="dialogMode === 'create' ? '新增类别' : '编辑类别'"
      width="500px"
      @close="resetForm"
    >
      <el-form
        ref="formRef"
        :model="formData"
        :rules="formRules"
        label-width="100px"
      >
        <el-form-item label="类别名称" prop="name">
          <el-input
            v-model="formData.name"
            placeholder="请输入类别名称"
          />
        </el-form-item>
        <el-form-item label="类别描述" prop="description">
          <el-input
            v-model="formData.description"
            type="textarea"
            :rows="4"
            placeholder="请输入类别描述"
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
  </div>
</template>

<script setup>
import { ref, reactive, computed, onMounted } from 'vue'
import { ElMessage, ElMessageBox } from 'element-plus'
import { Plus, Search } from '@element-plus/icons-vue'
import { categoriesAPI } from '@/api/categories'

// State
const loading = ref(false)
const submitting = ref(false)
const categories = ref([])
const searchQuery = ref('')
const dialogVisible = ref(false)
const dialogMode = ref('create') // 'create' or 'edit'
const formRef = ref(null)

// Form data
const formData = reactive({
  id: null,
  name: '',
  description: ''
})

// Form validation rules
// Validates: Requirements 7.1, 7.2
const formRules = {
  name: [
    { required: true, message: '请输入类别名称', trigger: 'blur' },
    { min: 2, max: 100, message: '类别名称长度在 2 到 100 个字符', trigger: 'blur' }
  ]
}

// Computed
const filteredCategories = computed(() => {
  let result = categories.value

  // Filter by search query
  if (searchQuery.value) {
    const query = searchQuery.value.toLowerCase()
    result = result.filter(category =>
      category.name.toLowerCase().includes(query) ||
      (category.description && category.description.toLowerCase().includes(query))
    )
  }

  return result
})

// Methods
/**
 * Fetch all categories
 * Validates: Requirements 7.4
 */
async function fetchCategories() {
  loading.value = true
  try {
    const response = await categoriesAPI.getCategories()
    categories.value = response.data.categories || []
  } catch (error) {
    ElMessage.error(error.message || '获取类别列表失败')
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
 * Handle create category
 */
function handleCreate() {
  dialogMode.value = 'create'
  dialogVisible.value = true
}

/**
 * Handle edit category
 * @param {Object} category - Category to edit
 */
function handleEdit(category) {
  dialogMode.value = 'edit'
  formData.id = category.id
  formData.name = category.name
  formData.description = category.description || ''
  dialogVisible.value = true
}

/**
 * Handle delete category
 * Validates: Requirements 7.3
 * @param {Object} category - Category to delete
 */
async function handleDelete(category) {
  try {
    await ElMessageBox.confirm(
      `确定要删除类别 "${category.name}" 吗？此操作不可恢复。`,
      '确认删除',
      {
        confirmButtonText: '确定',
        cancelButtonText: '取消',
        type: 'warning'
      }
    )

    loading.value = true
    await categoriesAPI.deleteCategory(category.id)
    ElMessage.success('删除成功')
    await fetchCategories()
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
 * Validates: Requirements 7.1, 7.2
 */
async function handleSubmit() {
  if (!formRef.value) return

  try {
    await formRef.value.validate()
    submitting.value = true

    const categoryData = {
      name: formData.name,
      description: formData.description
    }

    if (dialogMode.value === 'create') {
      await categoriesAPI.createCategory(categoryData)
      ElMessage.success('创建成功')
    } else {
      await categoriesAPI.updateCategory(formData.id, categoryData)
      ElMessage.success('更新成功')
    }

    dialogVisible.value = false
    await fetchCategories()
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
  formData.description = ''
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

// Lifecycle
onMounted(() => {
  fetchCategories()
})
</script>

<style scoped>
.category-management {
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
