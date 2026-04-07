import apiClient from './axios'

/**
 * Teacher API service module
 * Provides methods for teacher-specific operations
 * 
 * Requirements: 3.1, 4.1, 5.1, 6.1, 7.1
 */
export const teacherAPI = {
  /**
   * Get all courses for the current teacher
   * 
   * @returns {Promise} Promise resolving to courses list with statistics
   * Requirements: 3.1, 3.4, 3.5
   */
  getMyCourses() {
    return apiClient.get('/teacher/courses')
  },

  /**
   * Get detailed information for a specific course
   * 
   * @param {number} courseId - Course ID
   * @returns {Promise} Promise resolving to course details
   * Requirements: 3.2
   */
  getCourseDetail(courseId) {
    return apiClient.get(`/teacher/courses/${courseId}`)
  },

  /**
   * Update course information
   * 
   * @param {number} courseId - Course ID
   * @param {Object} courseData - Course data to update
   * @param {string} [courseData.description] - Course description
   * @param {string} [courseData.schedule] - Course schedule
   * @param {string} [courseData.location] - Course location
   * @param {number} [courseData.capacity] - Course capacity
   * @param {string} [courseData.status] - Course status (active/inactive)
   * @returns {Promise} Promise resolving to updated course
   * Requirements: 5.1, 5.2, 5.4, 5.5
   */
  updateCourse(courseId, courseData) {
    return apiClient.put(`/teacher/courses/${courseId}`, courseData)
  },

  /**
   * Get list of students enrolled in a specific course
   * 
   * @param {number} courseId - Course ID
   * @returns {Promise} Promise resolving to students list
   * Requirements: 4.1, 4.2, 4.4
   */
  getCourseStudents(courseId) {
    return apiClient.get(`/teacher/courses/${courseId}/students`)
  },

  /**
   * Get the current teacher's complete profile information
   * 
   * @returns {Promise} Promise resolving to teacher profile with user account info
   * Requirements: 6.1, 6.5
   */
  getProfile() {
    return apiClient.get('/teacher/profile')
  },

  /**
   * Update the current teacher's profile information
   * 
   * @param {Object} profileData - Profile data to update
   * @param {string} [profileData.name] - Teacher name
   * @param {string} [profileData.email] - Teacher email
   * @param {string} [profileData.phone] - Teacher phone
   * @param {string} [profileData.department] - Teacher department
   * @param {string} [profileData.title] - Teacher title
   * @param {string} [profileData.bio] - Teacher bio
   * @returns {Promise} Promise resolving to updated profile
   * Requirements: 6.2, 6.3, 6.4
   */
  updateProfile(profileData) {
    return apiClient.put('/teacher/profile', profileData)
  },

  /**
   * Get statistics for a specific course
   * 
   * @param {number} courseId - Course ID
   * @returns {Promise} Promise resolving to course statistics
   * Requirements: 7.1
   */
  getCourseStatistics(courseId) {
    return apiClient.get(`/teacher/courses/${courseId}/statistics`)
  },

  /**
   * Get aggregated statistics for all courses taught by the current teacher
   * 
   * @returns {Promise} Promise resolving to aggregated statistics
   * Requirements: 7.2, 7.3
   */
  getStatistics() {
    return apiClient.get('/teacher/statistics')
  }
}
