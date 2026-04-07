<template>
  <div class="data-table">
    <!-- Table -->
    <el-table
      :data="paginatedData"
      :stripe="stripe"
      :border="border"
      :loading="loading"
      :empty-text="emptyText"
      :default-sort="defaultSort"
      @sort-change="handleSortChange"
      @selection-change="handleSelectionChange"
      style="width: 100%"
      v-bind="$attrs"
    >
      <!-- Selection Column (optional) -->
      <el-table-column
        v-if="showSelection"
        type="selection"
        width="55"
        align="center"
      />

      <!-- Index Column (optional) -->
      <el-table-column
        v-if="showIndex"
        type="index"
        label="序号"
        width="60"
        align="center"
        :index="indexMethod"
      />

      <!-- Dynamic Columns -->
      <el-table-column
        v-for="column in columns"
        :key="column.prop"
        :prop="column.prop"
        :label="column.label"
        :width="column.width"
        :min-width="column.minWidth"
        :align="column.align || 'left'"
        :sortable="column.sortable ? 'custom' : false"
        :fixed="column.fixed"
        :show-overflow-tooltip="column.showOverflowTooltip !== false"
      >
        <!-- Custom Column Content -->
        <template #default="scope">
          <slot
            v-if="column.slot"
            :name="column.slot"
            :row="scope.row"
            :column="column"
            :$index="scope.$index"
          />
          <span v-else>{{ scope.row[column.prop] }}</span>
        </template>
      </el-table-column>

      <!-- Actions Column (optional) -->
      <el-table-column
        v-if="showActions"
        label="操作"
        :width="actionsWidth"
        :fixed="actionsFixed"
        align="center"
      >
        <template #default="scope">
          <slot name="actions" :row="scope.row" :$index="scope.$index" />
        </template>
      </el-table-column>
    </el-table>

    <!-- Pagination -->
    <div v-if="showPagination" class="pagination-container">
      <el-pagination
        v-model:current-page="currentPage"
        v-model:page-size="pageSize"
        :page-sizes="pageSizes"
        :total="filteredTotal"
        :layout="paginationLayout"
        :background="true"
        @size-change="handleSizeChange"
        @current-change="handleCurrentChange"
      />
    </div>
  </div>
</template>

<script setup>
import { ref, computed, watch } from 'vue'

/**
 * DataTable Component Props
 * A reusable data table component with pagination, sorting, and filtering support
 */
const props = defineProps({
  // Table data
  data: {
    type: Array,
    default: () => []
  },
  // Column definitions
  columns: {
    type: Array,
    required: true
  },
  // Loading state
  loading: {
    type: Boolean,
    default: false
  },
  // Show stripe style
  stripe: {
    type: Boolean,
    default: true
  },
  // Show border
  border: {
    type: Boolean,
    default: true
  },
  // Empty text
  emptyText: {
    type: String,
    default: '暂无数据'
  },
  // Show selection column
  showSelection: {
    type: Boolean,
    default: false
  },
  // Show index column
  showIndex: {
    type: Boolean,
    default: false
  },
  // Show actions column
  showActions: {
    type: Boolean,
    default: false
  },
  // Actions column width
  actionsWidth: {
    type: [String, Number],
    default: 180
  },
  // Actions column fixed
  actionsFixed: {
    type: [String, Boolean],
    default: 'right'
  },
  // Show pagination
  showPagination: {
    type: Boolean,
    default: true
  },
  // Page size
  pageSize: {
    type: Number,
    default: 10
  },
  // Page sizes options
  pageSizes: {
    type: Array,
    default: () => [10, 20, 50, 100]
  },
  // Pagination layout
  paginationLayout: {
    type: String,
    default: 'total, sizes, prev, pager, next, jumper'
  },
  // Default sort
  defaultSort: {
    type: Object,
    default: () => ({})
  },
  // Filter function
  filterFunction: {
    type: Function,
    default: null
  }
})

const emit = defineEmits([
  'selection-change',
  'sort-change',
  'page-change',
  'size-change'
])

// Pagination state
const currentPage = ref(1)
const internalPageSize = ref(props.pageSize)

// Sorting state
const sortProp = ref(props.defaultSort.prop || '')
const sortOrder = ref(props.defaultSort.order || '')

/**
 * Filtered data based on filter function
 */
const filteredData = computed(() => {
  if (!props.filterFunction) {
    return props.data
  }
  return props.data.filter(props.filterFunction)
})

/**
 * Sorted data
 */
const sortedData = computed(() => {
  if (!sortProp.value || !sortOrder.value) {
    return filteredData.value
  }

  const data = [...filteredData.value]
  const order = sortOrder.value === 'ascending' ? 1 : -1

  return data.sort((a, b) => {
    const aVal = a[sortProp.value]
    const bVal = b[sortProp.value]

    if (aVal === bVal) return 0
    if (aVal === null || aVal === undefined) return 1
    if (bVal === null || bVal === undefined) return -1

    if (typeof aVal === 'string') {
      return aVal.localeCompare(bVal) * order
    }

    return (aVal > bVal ? 1 : -1) * order
  })
})

/**
 * Paginated data for current page
 */
const paginatedData = computed(() => {
  if (!props.showPagination) {
    return sortedData.value
  }

  const start = (currentPage.value - 1) * internalPageSize.value
  const end = start + internalPageSize.value
  return sortedData.value.slice(start, end)
})

/**
 * Total count after filtering
 */
const filteredTotal = computed(() => filteredData.value.length)

/**
 * Index method for index column
 */
const indexMethod = (index) => {
  return (currentPage.value - 1) * internalPageSize.value + index + 1
}

/**
 * Handle sort change
 */
const handleSortChange = ({ prop, order }) => {
  sortProp.value = prop
  sortOrder.value = order
  emit('sort-change', { prop, order })
}

/**
 * Handle selection change
 */
const handleSelectionChange = (selection) => {
  emit('selection-change', selection)
}

/**
 * Handle page size change
 */
const handleSizeChange = (size) => {
  internalPageSize.value = size
  currentPage.value = 1
  emit('size-change', size)
  emit('page-change', { page: currentPage.value, size })
}

/**
 * Handle current page change
 */
const handleCurrentChange = (page) => {
  emit('page-change', { page, size: internalPageSize.value })
}

/**
 * Reset to first page when data changes
 */
watch(() => props.data, () => {
  currentPage.value = 1
})

/**
 * Watch page size prop changes
 */
watch(() => props.pageSize, (newSize) => {
  internalPageSize.value = newSize
})

/**
 * Expose methods for parent component
 */
defineExpose({
  currentPage,
  pageSize: internalPageSize,
  resetPage: () => {
    currentPage.value = 1
  }
})
</script>

<style scoped>
.data-table {
  width: 100%;
}

.pagination-container {
  display: flex;
  justify-content: flex-end;
  margin-top: 20px;
  padding: 10px 0;
}

/* Responsive adjustments */
@media (max-width: 768px) {
  .pagination-container {
    justify-content: center;
  }
}
</style>
