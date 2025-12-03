<template>
  <div class="register-container">
    <div class="register-form">
      <div class="coco-header">
        <h2>CocoLumber Registration</h2>
        <div class="logo-placeholder">🌴</div>
      </div>
      <form @submit.prevent="handleRegister">
        <div class="form-group">
          <label>Username:</label>
          <input 
            type="text" 
            v-model="userData.username" 
            class="form-control" 
            required 
          />
        </div>
        <div class="form-group">
          <label>Email:</label>
          <input 
            type="email" 
            v-model="userData.email" 
            class="form-control" 
            required 
          />
        </div>
        <div class="form-group">
          <label>Password:</label>
          <input 
            type="password" 
            v-model="userData.password" 
            class="form-control" 
            required 
          />
        </div>
        <div class="form-group">
          <label>Role:</label>
          <select v-model="userData.role" class="form-control">
            <option value="user">User</option>
            <option value="admin">Admin</option>
          </select>
        </div>
        <button type="submit" class="btn btn-primary" :disabled="loading">
          {{ loading ? 'Registering...' : 'Create Account' }}
        </button>
      </form>
      <p v-if="error" class="error-message">{{ error }}</p>
      <p v-if="success" class="success-message">
        Registration successful! 
        <button @click="$emit('show-login')" class="btn-link">Login here</button>
      </p>
      <p class="auth-switch">
        Already have an account? 
        <button @click="$emit('show-login')" class="btn-link">Login here</button>
      </p>
    </div>
  </div>
</template>

<script>
import { ref } from 'vue'
import axios from 'axios'

export default {
  name: 'Register',
  emits: ['register-success', 'show-login'],
  setup(props, { emit }) {
    const userData = ref({
      username: '',
      email: '',
      password: '',
      role: 'user'
    })
    const loading = ref(false)
    const error = ref('')
    const success = ref(false)

    const handleRegister = async () => {
  loading.value = true
  error.value = ''
  success.value = false
  
  try {
    console.log('Registering user:', userData.value)
    
    const response = await axios.post('http://localhost:5000/api/auth/register', userData.value)
    
    console.log('Registration response:', response.data)
    
    if (response.status === 201) {
      success.value = true
      error.value = ''
      userData.value = { username: '', email: '', password: '', role: 'user' }
      
      // Auto-redirect to login after 2 seconds
      setTimeout(() => {
        emit('show-login')
      }, 2000)
    }
  } catch (err) {
    console.error('Registration error:', err)
    console.error('Error response:', err.response?.data)
    
    if (err.response?.data?.message) {
      error.value = err.response.data.message
    } else if (err.code === 'NETWORK_ERROR') {
      error.value = 'Cannot connect to server. Please check your backend.'
    } else {
      error.value = 'Registration failed. Please try again.'
    }
  } finally {
    loading.value = false
  }
}

    return {
      userData,
      loading,
      error,
      success,
      handleRegister
    }
  }
}
</script>

<style scoped>
.register-container {
  display: flex;
  justify-content: center;
  align-items: center;
  min-height: 80vh;
  background: linear-gradient(135deg, #f5f5f5 0%, #e8f5e8 100%);
  padding: 20px;
}

.register-form {
  background: white;
  padding: 2.5rem;
  border-radius: 12px;
  box-shadow: 0 4px 20px rgba(139, 69, 19, 0.1);
  width: 100%;
  max-width: 450px;
  border-top: 5px solid #8B4513;
  position: relative;
  overflow: hidden;
}

.register-form::before {
  content: '';
  position: absolute;
  top: 0;
  left: 0;
  right: 0;
  height: 4px;
  background: linear-gradient(90deg, #8B4513, #4CAF50);
}

.coco-header {
  text-align: center;
  margin-bottom: 2rem;
}

.coco-header h2 {
  color: #5D4037;
  margin-bottom: 0.5rem;
  font-weight: 600;
}

.logo-placeholder {
  font-size: 2.5rem;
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
  border-color: #8B4513;
  box-shadow: 0 0 0 3px rgba(139, 69, 19, 0.1);
}

select.form-control {
  appearance: none;
  background-image: url("data:image/svg+xml;charset=UTF-8,%3csvg xmlns='http://www.w3.org/2000/svg' viewBox='0 0 24 24' fill='none' stroke='%235D4037' stroke-width='2' stroke-linecap='round' stroke-linejoin='round'%3e%3cpolyline points='6 9 12 15 18 9'%3e%3c/polyline%3e%3c/svg%3e");
  background-repeat: no-repeat;
  background-position: right 15px center;
  background-size: 16px;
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
}

.btn-primary {
  background: linear-gradient(135deg, #8B4513 0%, #5D4037 100%);
  color: white;
}

.btn-primary:hover:not(:disabled) {
  transform: translateY(-2px);
  box-shadow: 0 4px 8px rgba(139, 69, 19, 0.3);
}

.btn-primary:disabled {
  background: #BCAAA4;
  cursor: not-allowed;
  transform: none;
  box-shadow: none;
}

.error-message {
  color: #D32F2F;
  margin-top: 1rem;
  padding: 10px;
  background-color: #FFEBEE;
  border-radius: 4px;
  border-left: 4px solid #D32F2F;
}

.success-message {
  color: #2E7D32;
  margin-top: 1rem;
  padding: 10px;
  background-color: #E8F5E9;
  border-radius: 4px;
  border-left: 4px solid #2E7D32;
  text-align: center;
}

.auth-switch {
  text-align: center;
  margin-top: 1.5rem;
  color: #5D4037;
}

.btn-link {
  background: none;
  border: none;
  color: #8B4513;
  text-decoration: underline;
  cursor: pointer;
  font-weight: 500;
}

.btn-link:hover {
  color: #4CAF50;
}
</style>