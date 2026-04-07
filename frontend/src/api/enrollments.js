import apiClient from './axios'

export const enrollmentsAPI = {
  getEnrollments() {
    return apiClient.get('/enrollments')
  },
  
  getMyEnrollments() {
    return apiClient.get('/enrollments/my')
  },
  
  createEnrollment(enrollmentData) {
    return apiClient.post('/enrollments', enrollmentData)
  },
  
  deleteEnrollment(enrollmentId) {
    return apiClient.delete(`/enrollments/${enrollmentId}`)
  }
}
