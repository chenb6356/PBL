/**
 * 认证状态管理模块
 * 
 * 使用Pinia管理用户认证状态，包括：
 * - 用户登录/注册
 * - Token管理（访问令牌和刷新令牌）
 * - 用户信息存储
 * - 教师资料管理
 * - 角色权限检查
 * 
 * 所有认证数据同时存储在内存状态和localStorage中，
 * 以实现页面刷新后的状态持久化。
 */

import { defineStore } from 'pinia'
import { ref, computed } from 'vue'
import { authAPI } from '@/api/auth'

export const useAuthStore = defineStore('auth', () => {
  // ========== 状态定义 ==========
  
  // 访问令牌（从localStorage恢复）
  const token = ref(localStorage.getItem('token') || null)
  
  // 刷新令牌（从localStorage恢复）
  const refreshToken = ref(localStorage.getItem('refreshToken') || null)
  
  // 用户信息（从localStorage恢复）
  const user = ref(JSON.parse(localStorage.getItem('user') || 'null'))
  
  // 教师资料信息（从localStorage恢复，仅教师角色）
  const teacherProfile = ref(JSON.parse(localStorage.getItem('teacherProfile') || 'null'))

  // ========== 计算属性 ==========
  
  // 是否已认证（有token且有用户信息）
  const isAuthenticated = computed(() => !!token.value && !!user.value)
  
  // 是否是管理员角色
  const isAdmin = computed(() => user.value?.role === 'admin')
  
  // 是否是学生角色
  const isStudent = computed(() => user.value?.role === 'student')
  
  // 是否是教师角色
  const isTeacher = computed(() => user.value?.role === 'teacher')

  // ========== 基础方法 ==========

  /**
   * 设置认证数据
   * 
   * 将token和用户信息同时保存到状态和localStorage中。
   * 
   * @param {string} newToken - 新的访问令牌
   * @param {Object} newUser - 用户信息对象
   * @param {string} newRefreshToken - 新的刷新令牌（可选）
   * @param {Object} newTeacherProfile - 教师资料对象（可选，仅教师角色）
   */
  function setAuth(newToken, newUser, newRefreshToken = null, newTeacherProfile = null) {
    // 保存访问令牌
    token.value = newToken
    localStorage.setItem('token', newToken)
    
    // 保存用户信息
    user.value = newUser
    localStorage.setItem('user', JSON.stringify(newUser))
    
    // 保存刷新令牌（如果提供）
    if (newRefreshToken) {
      refreshToken.value = newRefreshToken
      localStorage.setItem('refreshToken', newRefreshToken)
    }
    
    // 保存教师资料（如果提供）
    if (newTeacherProfile) {
      teacherProfile.value = newTeacherProfile
      localStorage.setItem('teacherProfile', JSON.stringify(newTeacherProfile))
    }
  }

  /**
   * 清除认证数据（登出）
   * 
   * 从状态和localStorage中移除所有认证相关数据。
   */
  function logout() {
    // 清除状态
    token.value = null
    refreshToken.value = null
    user.value = null
    teacherProfile.value = null
    
    // 清除localStorage
    localStorage.removeItem('token')
    localStorage.removeItem('refreshToken')
    localStorage.removeItem('user')
    localStorage.removeItem('teacherProfile')
  }

  // ========== API调用方法 ==========

  /**
   * 用户登录
   * 
   * 验证需求: Requirements 2.1, 2.2, 2.3
   * 
   * 流程:
   * 1. 调用登录API
   * 2. 验证响应数据完整性
   * 3. 对于教师用户，验证教师资料是否包含
   * 4. 保存认证数据到状态和localStorage
   * 5. 登录失败时清除所有认证数据
   * 
   * @param {Object} credentials - 登录凭据
   * @param {string} credentials.username - 用户名
   * @param {string} credentials.password - 密码
   * @returns {Promise<Object>} 登录响应数据
   * @throws {Error} 登录失败或数据不完整时抛出错误
   */
  async function login(credentials) {
    try {
      // 调用登录API
      const response = await authAPI.login(credentials)
      const { access_token, refresh_token, user: newUser, teacher_profile } = response.data
      
      // 验证响应数据完整性
      if (!access_token || !newUser) {
        throw new Error('登录响应数据不完整')
      }
      
      // 对于教师用户，验证教师资料是否包含
      if (newUser.role === 'teacher' && !teacher_profile) {
        throw new Error('教师用户登录响应缺少教师信息')
      }
      
      // 保存认证数据
      setAuth(access_token, newUser, refresh_token, teacher_profile)
      return response
    } catch (error) {
      // 登录失败时清除任何现有的认证数据
      logout()
      throw error
    }
  }

  /**
   * 用户注册
   * 
   * 验证需求: Requirements 1.1, 1.2, 1.3
   * 
   * @param {Object} userData - 用户注册数据
   * @param {string} userData.username - 用户名
   * @param {string} userData.email - 邮箱
   * @param {string} userData.password - 密码
   * @param {string} userData.full_name - 真实姓名（可选）
   * @returns {Promise<Object>} 注册响应数据
   * @throws {Error} 注册失败时抛出错误
   */
  async function register(userData) {
    try {
      const response = await authAPI.register(userData)
      return response
    } catch (error) {
      throw error
    }
  }

  /**
   * 刷新访问令牌
   * 
   * 验证需求: Requirements 2.5
   * 
   * 使用刷新令牌获取新的访问令牌，延长用户会话。
   * 如果刷新失败，自动登出用户。
   * 
   * @returns {Promise<Object>} 刷新响应数据
   * @throws {Error} 刷新失败时抛出错误
   */
  async function refreshAuthToken() {
    try {
      // 检查是否有刷新令牌
      if (!refreshToken.value) {
        throw new Error('No refresh token available')
      }
      
      // 调用刷新API
      const response = await authAPI.refresh(refreshToken.value)
      const { access_token } = response.data
      
      // 更新访问令牌
      if (access_token) {
        token.value = access_token
        localStorage.setItem('token', access_token)
      }
      
      return response
    } catch (error) {
      // 刷新失败时登出用户
      logout()
      throw error
    }
  }

  /**
   * 获取当前用户资料
   * 
   * 从服务器获取最新的用户信息并更新本地状态。
   * 
   * @returns {Promise<Object>} 用户资料响应数据
   * @throws {Error} 获取失败时抛出错误
   */
  async function getProfile() {
    try {
      const response = await authAPI.getProfile()
      const profileData = response.data
      
      // 更新用户信息
      if (profileData) {
        user.value = profileData
        localStorage.setItem('user', JSON.stringify(profileData))
      }
      
      return response
    } catch (error) {
      throw error
    }
  }

  /**
   * 获取教师完整资料
   * 
   * 验证需求: Requirements 2.2, 2.3
   * 
   * 获取教师的用户账户信息和教师详细信息。
   * 仅限教师角色调用。
   * 
   * @returns {Promise<Object>} 教师资料响应数据
   * @throws {Error} 获取失败时抛出错误
   */
  async function getTeacherProfile() {
    try {
      const response = await authAPI.getTeacherProfile()
      const { user: userData, teacher_profile } = response.data
      
      // 更新用户信息和教师资料
      if (userData && teacher_profile) {
        user.value = userData
        teacherProfile.value = teacher_profile
        localStorage.setItem('user', JSON.stringify(userData))
        localStorage.setItem('teacherProfile', JSON.stringify(teacher_profile))
      }
      
      return response
    } catch (error) {
      throw error
    }
  }

  // ========== 权限检查方法 ==========

  /**
   * 检查用户是否具有指定角色
   * 
   * 验证需求: Requirements 3.5
   * 
   * @param {string} role - 要检查的角色（'student', 'teacher', 'admin'）
   * @returns {boolean} 如果用户具有该角色返回true，否则返回false
   */
  function hasRole(role) {
    return user.value?.role === role
  }

  /**
   * 检查用户是否具有任一指定角色
   * 
   * @param {Array<string>} roles - 要检查的角色数组
   * @returns {boolean} 如果用户具有任一角色返回true，否则返回false
   */
  function hasAnyRole(roles) {
    return roles.includes(user.value?.role)
  }

  /**
   * 验证当前token是否有效
   * 
   * 验证需求: Requirements 10.4
   * 
   * 检查token的结构和过期时间。
   * 使用60秒的缓冲时间，提前判断token即将过期。
   * 
   * @returns {boolean} 如果token有效返回true，否则返回false
   */
  function isTokenValid() {
    if (!token.value) return false
    
    try {
      // 验证JWT基本结构（header.payload.signature）
      const parts = token.value.split('.')
      if (parts.length !== 3) return false
      
      // 解码payload检查过期时间
      const payload = JSON.parse(atob(parts[1]))
      const exp = payload.exp
      
      // 如果没有设置过期时间，认为token有效
      if (!exp) return true
      
      // 检查token是否过期（使用60秒缓冲时间）
      const now = Math.floor(Date.now() / 1000)
      return exp > now + 60
    } catch (error) {
      return false
    }
  }

  // ========== 导出 ==========
  
  return {
    // 状态
    token,
    refreshToken,
    user,
    teacherProfile,
    
    // 计算属性
    isAuthenticated,
    isAdmin,
    isStudent,
    isTeacher,
    
    // 方法
    setAuth,
    logout,
    login,
    register,
    refreshAuthToken,
    getProfile,
    getTeacherProfile,
    hasRole,
    hasAnyRole,
    isTokenValid
  }
})
