<template>
  <div class="login-container">
    <div class="login-form">
      <div class="coco-header">
        <h2>CocoLumber Login</h2>
        <div class="logo-placeholder">🌴</div>
      </div>
      
      <!-- Debug Information -->
      <div class="debug-info" v-if="showDebug">
        <h4>Debug Information:</h4>
        <p>Backend: http://localhost:5000/api/auth/login</p>
        <p>Username: {{ credentials.username }}</p>
        <p>Last Request: {{ lastRequest }}</p>
        <p>Last Response: {{ lastResponse }}</p>
      </div>

      <form @submit.prevent="handleLogin">
        <div class="form-group">
          <label>Username:</label>
          <input 
            type="text" 
            v-model="credentials.username" 
            class="form-control" 
            required 
            placeholder="Enter username"
          />
        </div>
        <div class="form-group">
          <label>Password:</label>
          <input 
            type="password" 
            v-model="credentials.password" 
            class="form-control" 
            required 
            placeholder="Enter password"
          />
        </div>
        <button type="submit" class="btn btn-primary" :disabled="loading">
          {{ loading ? 'Logging in...' : 'Login' }}
        </button>
      </form>

      <p v-if="error" class="error-message">{{ error }}</p>
      
      <div class="action-buttons">
        <button @click="$emit('show-register')" class="btn-link">Register New Account</button>
        <button @click="toggleDebug" class="btn-debug">Toggle Debug</button>
      </div>
    </div>
  </div>
</template>

<script>
import { ref } from 'vue'
import axios from 'axios'

export default {
  name: 'Login',
  emits: ['login-success', 'show-register'],
  setup(props, { emit }) {
    const credentials = ref({
      username: '',
      password: ''
    })
    const loading = ref(false)
    const error = ref('')
    const showDebug = ref(true)
    const lastRequest = ref('')
    const lastResponse = ref('')

    const toggleDebug = () => {
      showDebug.value = !showDebug.value
    }

    const handleLogin = async () => {
      loading.value = true
      error.value = ''
      
      try {
        console.log('🔄 Sending login request...')
        lastRequest.value = JSON.stringify(credentials.value, null, 2)

        const response = await axios.post('http://localhost:5000/api/auth/login', {
          username: credentials.value.username,
          password: credentials.value.password
        }, {
          timeout: 10000,
          headers: {
            'Content-Type': 'application/json'
          }
        })
        
        console.log('✅ Login response received:', response.data)
        lastResponse.value = JSON.stringify(response.data, null, 2)

        if (response.data.access_token) {
          // Store token in localStorage
          localStorage.setItem('token', response.data.access_token)
          
          // Get user data from response
          const userData = {
            username: response.data.identity?.username || credentials.value.username,
            role: response.data.identity?.role || 'user',
            id: response.data.identity?.id
          }
          
          localStorage.setItem('user', JSON.stringify(userData))
          console.log('💾 User data stored:', userData)
          
          // Emit success event
          emit('login-success', userData)
        } else {
          error.value = 'No access token received from server'
        }
      } catch (err) {
        console.error('❌ Login error:', err)
        
        // Detailed error logging
        if (err.response) {
          console.error('📡 Server response:', err.response.status, err.response.data)
          lastResponse.value = JSON.stringify({
            status: err.response.status,
            data: err.response.data
          }, null, 2)
          
          if (err.response.status === 401) {
            error.value = 'Invalid username or password. Please check your credentials.'
          } else if (err.response.status === 400) {
            error.value = 'Bad request. Please check your input.'
          } else if (err.response.status === 500) {
            error.value = 'Server error. Please try again later.'
          } else {
            error.value = `Error ${err.response.status}: ${err.response.data?.message || 'Unknown error'}`
          }
        } else if (err.request) {
          console.error('🌐 No response received:', err.request)
          error.value = 'Cannot connect to server. Please make sure: 1) Backend is running on http://localhost:5000, 2) No CORS issues'
        } else {
          console.error('⚡ Other error:', err.message)
          error.value = `Login failed: ${err.message}`
        }
      } finally {
        loading.value = false
      }
    }

    return {
      credentials,
      loading,
      error,
      showDebug,
      lastRequest,
      lastResponse,
      handleLogin,
      toggleDebug
    }
  }
}
</script>

<style scoped>
.login-container {
  display: flex;
  justify-content: center;
  align-items: center;
  min-height: 80vh;
  background: linear-gradient(135deg, #f5f5f5 0%, #e8f5e8 100%);
  padding: 20px;
}

.login-form {
  background: white;
  padding: 2.5rem;
  border-radius: 12px;
  box-shadow: 0 4px 20px rgba(139, 69, 19, 0.1);
  width: 100%;
  max-width: 450px;
  border-top: 5px solid #4CAF50;
}

.coco-header {
  text-align: center;
  margin-bottom: 2rem;
}

.coco-header h2 {
  color: #2E7D32;
  margin-bottom: 0.5rem;
  font-weight: 600;
}

.logo-placeholder {
  font-size: 2.5rem;
  margin-bottom: 0.5rem;
}

.debug-info {
  background: #e3f2fd;
  border: 1px solid #2196f3;
  border-radius: 8px;
  padding: 1rem;
  margin-bottom: 1.5rem;
  font-family: monospace;
  font-size: 12px;
}

.debug-info h4 {
  color: #1976d2;
  margin-bottom: 0.5rem;
}

.form-group {
  margin-bottom: 1.5rem;
}

.form-group label {
  display: block;
  margin-bottom: 0.5rem;
  color: #5D4037;
  font-weight: 500;
}

.form-control {
  width: 100%;
  padding: 12px 15px;
  border: 2px solid #C8E6C9;
  border-radius: 6px;
  font-size: 16px;
  transition: all 0.3s;
  box-sizing: border-box;
}

.form-control:focus {
  outline: none;
  border-color: #4CAF50;
  box-shadow: 0 0 0 3px rgba(76, 175, 80, 0.1);
}

.btn {
  width: 100%;
  padding: 12px;
  border: none;
  border-radius: 6px;
  font-size: 16px;
  font-weight: 600;
  cursor: pointer;
  transition: all 0.3s;
  margin-bottom: 1rem;
}

.btn-primary {
  background-color: #4CAF50;
  color: white;
}

.btn-primary:hover:not(:disabled) {
  background-color: #388E3C;
  transform: translateY(-2px);
  box-shadow: 0 4px 8px rgba(76, 175, 80, 0.3);
}

.btn-primary:disabled {
  background-color: #A5D6A7;
  cursor: not-allowed;
  transform: none;
  box-shadow: none;
}

.error-message {
  color: #D32F2F;
  margin-top: 1rem;
  padding: 12px;
  background-color: #FFEBEE;
  border-radius: 6px;
  border-left: 4px solid #D32F2F;
  font-weight: 500;
}

.action-buttons {
  display: flex;
  justify-content: space-between;
  margin-top: 1.5rem;
}

.btn-link {
  background: none;
  border: none;
  color: #4CAF50;
  text-decoration: underline;
  cursor: pointer;
  font-weight: 500;
  padding: 5px 10px;
}

.btn-link:hover {
  color: #2E7D32;
}

.btn-debug {
  background: #FF9800;
  color: white;
  border: none;
  border-radius: 4px;
  padding: 5px 10px;
  cursor: pointer;
  font-size: 12px;
}

.btn-debug:hover {
  background: #F57C00;
}
</style>