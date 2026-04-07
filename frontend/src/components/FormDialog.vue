<template>
  <el-dialog
    v-model="dialogVisible"
    :title="dialogTitle"
    :width="width"
    :close-on-click-modal="closeOnClickModal"
    :close-on-press-escape="closeOnPressEscape"
    :show-close="showClose"
    :before-close="handleBeforeClose"
    :destroy-on-close="destroyOnClose"
    @open="handleOpen"
    @opened="handleOpened"
    @close="handleClose"
    @closed="handleClosed"
  >
    <!-- Form Content -->
    <el-form
      ref="formRef"
      :model="formData"
      :rules="formRules"
      :label-width="labelWidth"
      :label-position="labelPosition"
      :disabled="formDisabled"
      @submit.prevent="handleSubmit"
    >
      <!-- Dynamic Form Items -->
      <el-form-item
        v-for="field in fields"
        :key="field.prop"
        :label="field.label"
        :prop="field.prop"
        :required="field.required"
      >
        <!-- Slot for custom field content -->
        <slot
          v-if="field.slot"
          :name="field.slot"
          :field="field"
          :value="formData[field.prop]"
          :update="(val) => updateField(field.prop, val)"
        />

        <!-- Input -->
        <el-input
          v-else-if="!field.type || field.type === 'input'"
          v-model="formData[field.prop]"
          :placeholder="field.placeholder || `请输入${field.label}`"
          :disabled="field.disabled"
          :clearable="field.clearable !== false"
          :maxlength="field.maxlength"
          :show-word-limit="field.showWordLimit"
        />

        <!-- Password Input -->
        <el-input
          v-else-if="field.type === 'password'"
          v-model="formData[field.prop]"
          type="password"
          :placeholder="field.placeholder || `请输入${field.label}`"
          :disabled="field.disabled"
          :clearable="field.clearable !== false"
          :show-password="true"
        />

        <!-- Textarea -->
        <el-input
          v-else-if="field.type === 'textarea'"
          v-model="formData[field.prop]"
          type="textarea"
          :placeholder="field.placeholder || `请输入${field.label}`"
          :disabled="field.disabled"
          :rows="field.rows || 3"
          :maxlength="field.maxlength"
          :show-word-limit="field.showWordLimit"
        />

        <!-- Number Input -->
        <el-input-number
          v-else-if="field.type === 'number'"
          v-model="formData[field.prop]"
          :placeholder="field.placeholder"
          :disabled="field.disabled"
          :min="field.min"
          :max="field.max"
          :step="field.step || 1"
          :precision="field.precision"
          style="width: 100%"
        />

        <!-- Select -->
        <el-select
          v-else-if="field.type === 'select'"
          v-model="formData[field.prop]"
          :placeholder="field.placeholder || `请选择${field.label}`"
          :disabled="field.disabled"
          :clearable="field.clearable !== false"
          :multiple="field.multiple"
          :filterable="field.filterable"
          style="width: 100%"
        >
          <el-option
            v-for="option in field.options"
            :key="option.value"
            :label="option.label"
            :value="option.value"
            :disabled="option.disabled"
          />
        </el-select>

        <!-- Date Picker -->
        <el-date-picker
          v-else-if="field.type === 'date'"
          v-model="formData[field.prop]"
          :type="field.dateType || 'date'"
          :placeholder="field.placeholder || `请选择${field.label}`"
          :disabled="field.disabled"
          :clearable="field.clearable !== false"
          :format="field.format"
          :value-format="field.valueFormat"
          style="width: 100%"
        />

        <!-- Switch -->
        <el-switch
          v-else-if="field.type === 'switch'"
          v-model="formData[field.prop]"
          :disabled="field.disabled"
          :active-text="field.activeText"
          :inactive-text="field.inactiveText"
        />

        <!-- Radio Group -->
        <el-radio-group
          v-else-if="field.type === 'radio'"
          v-model="formData[field.prop]"
          :disabled="field.disabled"
        >
          <el-radio
            v-for="option in field.options"
            :key="option.value"
            :label="option.value"
            :disabled="option.disabled"
          >
            {{ option.label }}
          </el-radio>
        </el-radio-group>

        <!-- Checkbox Group -->
        <el-checkbox-group
          v-else-if="field.type === 'checkbox'"
          v-model="formData[field.prop]"
          :disabled="field.disabled"
        >
          <el-checkbox
            v-for="option in field.options"
            :key="option.value"
            :label="option.value"
            :disabled="option.disabled"
          >
            {{ option.label }}
          </el-checkbox>
        </el-checkbox-group>
      </el-form-item>

      <!-- Custom slot for additional form content -->
      <slot name="form-content" :formData="formData" />
    </el-form>

    <!-- Dialog Footer -->
    <template #footer>
      <slot name="footer" :formData="formData" :submit="handleSubmit" :cancel="handleCancel">
        <div class="dialog-footer">
          <el-button @click="handleCancel" :disabled="submitting">
            取消
          </el-button>
          <el-button
            type="primary"
            @click="handleSubmit"
            :loading="submitting"
            :disabled="submitting"
          >
            {{ submitButtonText }}
          </el-button>
        </div>
      </slot>
    </template>
  </el-dialog>
</template>

<script setup>
import { ref, computed, watch, nextTick } from 'vue'
import { ElMessage } from 'element-plus'

/**
 * FormDialog Component Props
 * A reusable form dialog component supporting create and edit modes
 */
const props = defineProps({
  // Dialog visibility (v-model)
  modelValue: {
    type: Boolean,
    default: false
  },
  // Dialog title
  title: {
    type: String,
    default: ''
  },
  // Form mode: 'create' or 'edit'
  mode: {
    type: String,
    default: 'create',
    validator: (value) => ['create', 'edit'].includes(value)
  },
  // Form fields configuration
  fields: {
    type: Array,
    required: true
  },
  // Form data
  data: {
    type: Object,
    default: () => ({})
  },
  // Form validation rules
  rules: {
    type: Object,
    default: () => ({})
  },
  // Dialog width
  width: {
    type: String,
    default: '600px'
  },
  // Label width
  labelWidth: {
    type: String,
    default: '100px'
  },
  // Label position
  labelPosition: {
    type: String,
    default: 'right'
  },
  // Close on click modal
  closeOnClickModal: {
    type: Boolean,
    default: false
  },
  // Close on press escape
  closeOnPressEscape: {
    type: Boolean,
    default: true
  },
  // Show close button
  showClose: {
    type: Boolean,
    default: true
  },
  // Destroy on close
  destroyOnClose: {
    type: Boolean,
    default: true
  },
  // Submit button text
  submitText: {
    type: String,
    default: ''
  },
  // Form disabled state
  disabled: {
    type: Boolean,
    default: false
  }
})

const emit = defineEmits([
  'update:modelValue',
  'submit',
  'cancel',
  'open',
  'opened',
  'close',
  'closed'
])

// Form reference
const formRef = ref(null)

// Form data
const formData = ref({})

// Submitting state
const submitting = ref(false)

// Form disabled state
const formDisabled = computed(() => props.disabled || submitting.value)

// Dialog visibility
const dialogVisible = computed({
  get: () => props.modelValue,
  set: (value) => emit('update:modelValue', value)
})

// Dialog title based on mode
const dialogTitle = computed(() => {
  if (props.title) return props.title
  return props.mode === 'create' ? '新建' : '编辑'
})

// Submit button text based on mode
const submitButtonText = computed(() => {
  if (props.submitText) return props.submitText
  return props.mode === 'create' ? '创建' : '保存'
})

// Form rules
const formRules = computed(() => {
  const rules = { ...props.rules }
  
  // Add default required rules for required fields
  props.fields.forEach(field => {
    if (field.required && !rules[field.prop]) {
      rules[field.prop] = [
        {
          required: true,
          message: `${field.label}不能为空`,
          trigger: field.type === 'select' ? 'change' : 'blur'
        }
      ]
    }
  })
  
  return rules
})

/**
 * Initialize form data
 */
const initFormData = () => {
  const data = {}
  
  props.fields.forEach(field => {
    // Use provided data or default value
    if (props.data && props.data[field.prop] !== undefined) {
      data[field.prop] = props.data[field.prop]
    } else if (field.defaultValue !== undefined) {
      data[field.prop] = field.defaultValue
    } else {
      // Set default values based on field type
      if (field.type === 'number') {
        data[field.prop] = 0
      } else if (field.type === 'switch') {
        data[field.prop] = false
      } else if (field.type === 'checkbox' || field.multiple) {
        data[field.prop] = []
      } else {
        data[field.prop] = ''
      }
    }
  })
  
  formData.value = data
}

/**
 * Update field value
 */
const updateField = (prop, value) => {
  formData.value[prop] = value
}

/**
 * Handle dialog open
 */
const handleOpen = () => {
  initFormData()
  emit('open')
}

/**
 * Handle dialog opened
 */
const handleOpened = () => {
  emit('opened')
}

/**
 * Handle before close
 */
const handleBeforeClose = (done) => {
  if (submitting.value) {
    ElMessage.warning('正在提交，请稍候...')
    return
  }
  done()
}

/**
 * Handle dialog close
 */
const handleClose = () => {
  emit('close')
}

/**
 * Handle dialog closed
 */
const handleClosed = () => {
  // Reset form
  if (formRef.value) {
    formRef.value.resetFields()
  }
  submitting.value = false
  emit('closed')
}

/**
 * Handle form submit
 */
const handleSubmit = async () => {
  if (!formRef.value) return
  
  try {
    // Validate form
    await formRef.value.validate()
    
    submitting.value = true
    
    // Emit submit event with form data
    emit('submit', { ...formData.value }, (success = true) => {
      submitting.value = false
      if (success) {
        dialogVisible.value = false
      }
    })
  } catch (error) {
    console.error('Form validation failed:', error)
    ElMessage.error('请检查表单填写是否正确')
  }
}

/**
 * Handle cancel
 */
const handleCancel = () => {
  dialogVisible.value = false
  emit('cancel')
}

/**
 * Reset form
 */
const resetForm = () => {
  if (formRef.value) {
    formRef.value.resetFields()
  }
  initFormData()
}

/**
 * Validate form
 */
const validate = async () => {
  if (!formRef.value) return false
  try {
    await formRef.value.validate()
    return true
  } catch (error) {
    return false
  }
}

/**
 * Watch data prop changes
 */
watch(() => props.data, () => {
  if (dialogVisible.value) {
    initFormData()
  }
}, { deep: true })

/**
 * Expose methods for parent component
 */
defineExpose({
  formData,
  resetForm,
  validate,
  formRef
})
</script>

<style scoped>
.dialog-footer {
  display: flex;
  justify-content: flex-end;
  gap: 10px;
}

/* Form item spacing */
:deep(.el-form-item) {
  margin-bottom: 22px;
}

/* Last form item no margin */
:deep(.el-form-item:last-child) {
  margin-bottom: 0;
}
</style>
