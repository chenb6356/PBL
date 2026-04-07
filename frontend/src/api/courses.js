import apiClient from './axios'

export const coursesAPI = {
  getCourses(params) {
    return apiClient.get('/courses', { params })
  },
  
  getCourse(courseId) {
    return apiClient.get(`/courses/${courseId}`)
  },
  
  createCourse(courseData) {
    return apiClient.post('/courses', courseData)
  },
  
  updateCourse(courseId, courseData) {
    return apiClient.put(`/courses/${courseId}`, courseData)
  },
  
  deleteCourse(courseId) {
    return apiClient.delete(`/courses/${courseId}`)
  }
}
