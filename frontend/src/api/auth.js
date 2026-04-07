import apiClient from './axios'

export const authAPI = {
  register(userData) {
    return apiClient.post('/auth/register', userData)
  },
  
  login(credentials) {
    return apiClient.post('/auth/login', credentials)
  },
  
  refresh(refreshToken) {
    return apiClient.post('/auth/refresh', {}, {
      headers: {
        Authorization: `Bearer ${refreshToken}`
      }
    })
  },
  
  getProfile() {
    return apiClient.get('/auth/profile')
  },
  
  getTeacherProfile() {
    return apiClient.get('/auth/teacher-profile')
  }
}
