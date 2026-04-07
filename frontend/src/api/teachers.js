import apiClient from './axios'

export const teachersAPI = {
  getTeachers() {
    return apiClient.get('/teachers')
  },
  
  getTeacher(teacherId) {
    return apiClient.get(`/teachers/${teacherId}`)
  },
  
  createTeacher(teacherData) {
    return apiClient.post('/teachers', teacherData)
  },
  
  updateTeacher(teacherId, teacherData) {
    return apiClient.put(`/teachers/${teacherId}`, teacherData)
  },
  
  deleteTeacher(teacherId) {
    return apiClient.delete(`/teachers/${teacherId}`)
  },
  
  // User linking endpoints
  linkUser(teacherId, userId) {
    return apiClient.post(`/teachers/${teacherId}/link-user`, { user_id: userId })
  },
  
  unlinkUser(teacherId) {
    return apiClient.delete(`/teachers/${teacherId}/unlink-user`)
  }
}
