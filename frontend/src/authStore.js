import { reactive } from 'vue'
import axios from 'axios'

const API_URL = import.meta.env.VITE_API_BASE || 'http://localhost:5000/api'

export const authStore = reactive({
  token: localStorage.getItem('token'),
  user: JSON.parse(localStorage.getItem('user') || 'null'),
  isAuthenticated: !!localStorage.getItem('token'),
  isAdmin: JSON.parse(localStorage.getItem('user') || 'null')?.role === 'admin',

  async login(credentials) {
    try {
      const response = await axios.post(`${API_URL}/auth/login`, credentials)
      
      // Decode JWT token to get user data
      const tokenParts = response.data.access_token.split('.');
      const payload = JSON.parse(atob(tokenParts[1]));
      
      const userData = {
        id: payload.identity?.id,
        username: payload.identity?.username,
        role: payload.identity?.role
      }
      
      this.setAuth(userData, response.data.access_token)
      return { success: true }
    } catch (error) {
      return { 
        success: false, 
        error: error.response?.data?.message || 'Login failed' 
      }
    }
  },

  async register(userData) {
    try {
      await axios.post(`${API_URL}/auth/register`, userData)
      return { success: true }
    } catch (error) {
      return { 
        success: false, 
        error: error.response?.data?.message || 'Registration failed' 
      }
    }
  },

  setAuth(userData, authToken) {
    this.token = authToken
    this.user = userData
    this.isAuthenticated = true
    this.isAdmin = userData.role === 'admin'
    localStorage.setItem('token', authToken)
    localStorage.setItem('user', JSON.stringify(userData))
    axios.defaults.headers.common['Authorization'] = `Bearer ${authToken}`
  },

  clearAuth() {
    this.token = null
    this.user = null
    this.isAuthenticated = false
    this.isAdmin = false
    localStorage.removeItem('token')
    localStorage.removeItem('user')
    delete axios.defaults.headers.common['Authorization']
  }
})

// Initialize axios header if token exists
if (authStore.token) {
  axios.defaults.headers.common['Authorization'] = `Bearer ${authStore.token}`
}