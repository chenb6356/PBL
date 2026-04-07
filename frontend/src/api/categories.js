import apiClient from './axios'

export const categoriesAPI = {
  getCategories() {
    return apiClient.get('/categories')
  },
  
  getCategory(categoryId) {
    return apiClient.get(`/categories/${categoryId}`)
  },
  
  createCategory(categoryData) {
    return apiClient.post('/categories', categoryData)
  },
  
  updateCategory(categoryId, categoryData) {
    return apiClient.put(`/categories/${categoryId}`, categoryData)
  },
  
  deleteCategory(categoryId) {
    return apiClient.delete(`/categories/${categoryId}`)
  }
}
