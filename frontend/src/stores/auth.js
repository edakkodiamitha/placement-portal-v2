import { defineStore } from 'pinia'
import { ref, computed } from 'vue'
import api from '@/services/api'
import router from '@/router'

export const useAuthStore = defineStore('auth', () => {
  const user = ref(null)
  const token = ref(localStorage.getItem('token') || null)
  const loading = ref(false)
  const error = ref(null)
  
  const isAuthenticated = computed(() => !!token.value && !!user.value)
  
  async function login(email, password) {
    loading.value = true
    error.value = null
    
    try {
      const response = await api.post('/auth/login', { email, password })
      const { access_token, refresh_token, user: userData } = response.data
      
      token.value = access_token
      user.value = userData
      
      localStorage.setItem('token', access_token)
      localStorage.setItem('refresh_token', refresh_token)
      
      // Redirect based on role
      router.push({ name: `${userData.role}-dashboard` })
      
      return true
    } catch (err) {
      error.value = err.response?.data?.error || 'Login failed'
      return false
    } finally {
      loading.value = false
    }
  }
  
  async function registerStudent(data) {
    loading.value = true
    error.value = null
    
    try {
      await api.post('/auth/register/student', data)
      return true
    } catch (err) {
      error.value = err.response?.data?.error || 'Registration failed'
      return false
    } finally {
      loading.value = false
    }
  }
  
  async function registerCompany(data) {
    loading.value = true
    error.value = null
    
    try {
      await api.post('/auth/register/company', data)
      return true
    } catch (err) {
      error.value = err.response?.data?.error || 'Registration failed'
      return false
    } finally {
      loading.value = false
    }
  }
  
  async function checkAuth() {
    if (!token.value) return false
    
    try {
      const response = await api.get('/auth/me')
      user.value = response.data.user
      return true
    } catch (err) {
      logout()
      return false
    }
  }
  
  async function refreshToken() {
    const refresh = localStorage.getItem('refresh_token')
    if (!refresh) return false
    
    try {
      const response = await api.post('/auth/refresh', {}, {
        headers: { Authorization: `Bearer ${refresh}` }
      })
      token.value = response.data.access_token
      localStorage.setItem('token', response.data.access_token)
      return true
    } catch (err) {
      logout()
      return false
    }
  }
  
  function logout() {
    user.value = null
    token.value = null
    localStorage.removeItem('token')
    localStorage.removeItem('refresh_token')
    router.push({ name: 'login' })
  }
  
  async function changePassword(currentPassword, newPassword) {
    loading.value = true
    error.value = null
    
    try {
      await api.post('/auth/change-password', {
        current_password: currentPassword,
        new_password: newPassword
      })
      return true
    } catch (err) {
      error.value = err.response?.data?.error || 'Password change failed'
      return false
    } finally {
      loading.value = false
    }
  }
  
  return {
    user,
    token,
    loading,
    error,
    isAuthenticated,
    login,
    registerStudent,
    registerCompany,
    checkAuth,
    refreshToken,
    logout,
    changePassword
  }
})
