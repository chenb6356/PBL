import axios from 'axios'
import { useAuthStore } from '@/stores/auth'
import router from '@/router'

const apiClient = axios.create({
  baseURL: import.meta.env.VITE_API_BASE_URL || 'http://localhost:5000/api',
  timeout: 10000,
  headers: {
    'Content-Type': 'application/json'
  }
})

/**
 * Request interceptor
 * Validates: Requirements 10.4
 * Automatically adds authentication token to requests
 */
apiClient.interceptors.request.use(
  (config) => {
    const authStore = useAuthStore()
    
    // Add authentication token if available
    if (authStore.token) {
      // Validate token before sending request
      if (!authStore.isTokenValid()) {
        // Token is invalid or expired
        authStore.logout()
        router.push('/login')
        return Promise.reject(new Error('认证令牌已过期，请重新登录'))
      }
      
      config.headers.Authorization = `Bearer ${authStore.token}`
    }
    
    return config
  },
  (error) => {
    return Promise.reject(error)
  }
)

// Track if we're currently refreshing the token to avoid multiple refresh attempts
let isRefreshing = false
let failedQueue = []

const processQueue = (error, token = null) => {
  failedQueue.forEach(prom => {
    if (error) {
      prom.reject(error)
    } else {
      prom.resolve(token)
    }
  })
  
  failedQueue = []
}

/**
 * Response interceptor
 * Validates: Requirements 10.3, 2.5
 * Handles errors and token expiration
 */
apiClient.interceptors.response.use(
  (response) => {
    return response
  },
  async (error) => {
    const authStore = useAuthStore()
    const originalRequest = error.config
    
    if (error.response) {
      const { status, data } = error.response
      
      // Handle authentication errors (401)
      if (status === 401 && !originalRequest._retry) {
        // Check if this is a token refresh request that failed
        if (originalRequest.url?.includes('/auth/refresh')) {
          // Refresh token itself is invalid, logout user
          authStore.logout()
          
          if (router.currentRoute.value.path !== '/login') {
            router.push({
              path: '/login',
              query: { redirect: router.currentRoute.value.fullPath }
            })
          }
          
          return Promise.reject(new Error('认证失败，请重新登录'))
        }
        
        // Try to refresh the token
        if (isRefreshing) {
          // If already refreshing, queue this request
          return new Promise((resolve, reject) => {
            failedQueue.push({ resolve, reject })
          }).then(token => {
            originalRequest.headers.Authorization = `Bearer ${token}`
            return apiClient(originalRequest)
          }).catch(err => {
            return Promise.reject(err)
          })
        }
        
        originalRequest._retry = true
        isRefreshing = true
        
        try {
          // Attempt to refresh the token
          await authStore.refreshAuthToken()
          
          // Token refreshed successfully
          isRefreshing = false
          processQueue(null, authStore.token)
          
          // Retry the original request with new token
          originalRequest.headers.Authorization = `Bearer ${authStore.token}`
          return apiClient(originalRequest)
        } catch (refreshError) {
          // Refresh failed, logout user
          isRefreshing = false
          processQueue(refreshError, null)
          authStore.logout()
          
          if (router.currentRoute.value.path !== '/login') {
            router.push({
              path: '/login',
              query: { redirect: router.currentRoute.value.fullPath }
            })
          }
          
          return Promise.reject(new Error('认证失败，请重新登录'))
        }
      }
      
      // Handle authorization errors (403)
      if (status === 403) {
        return Promise.reject(new Error('您没有权限执行此操作'))
      }
      
      // Handle not found errors (404)
      if (status === 404) {
        return Promise.reject(new Error('请求的资源不存在'))
      }
      
      // Handle validation errors (400)
      if (status === 400) {
        const errorMessage = data?.error?.message || '请求参数错误'
        return Promise.reject(new Error(errorMessage))
      }
      
      // Handle conflict errors (409)
      if (status === 409) {
        const errorMessage = data?.error?.message || '数据冲突'
        return Promise.reject(new Error(errorMessage))
      }
      
      // Handle server errors (500)
      if (status >= 500) {
        return Promise.reject(new Error('服务器错误，请稍后重试'))
      }
      
      // Handle other errors
      const errorMessage = data?.error?.message || data?.message || '请求失败'
      return Promise.reject(new Error(errorMessage))
    }
    
    // Handle network errors
    if (error.request) {
      return Promise.reject(new Error('网络错误，请检查您的网络连接'))
    }
    
    // Handle other errors
    return Promise.reject(error)
  }
)

export default apiClient
