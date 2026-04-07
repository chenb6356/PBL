import apiClient from './axios'

export const usersAPI = {
  getUsers() {
    return apiClient.get('/users')
  },
  
  getUser(userId) {
    return apiClient.get(`/users/${userId}`)
  },
  
  createUser(userData) {
    return apiClient.post('/users', userData)
  },
  
  updateUser(userId, userData) {
    return apiClient.put(`/users/${userId}`, userData)
  },
  
  deleteUser(userId) {
    return apiClient.delete(`/users/${userId}`)
  },
  
  // Profile management endpoints
  getMyProfile() {
    return apiClient.get('/users/me')
  },
  
  updateMyProfile(profileData) {
    return apiClient.put('/users/me', profileData)
  },
  
  updateMyPassword(passwordData) {
    return apiClient.put('/users/me/password', passwordData)
  }
}
