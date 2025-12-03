<template>
  <div id="app">
    <NavBar 
      v-if="isAuthenticated" 
      :user="currentUser"
      @show-products="showProducts"
      @show-cart="showCart"
      @logout="logout"
    />
    <main class="container">
      <div v-if="currentView === 'login'">
        <Login @login-success="handleLoginSuccess" @show-register="showRegister" />
      </div>
      <div v-else-if="currentView === 'register'">
        <Register @register-success="showLogin" @show-login="showLogin" />
      </div>
      <div v-else-if="currentView === 'products'">
        <ProductList :user="currentUser" />
      </div>
      <div v-else-if="currentView === 'cart'">
        <ShoppingCart :user="currentUser" />
      </div>
    </main>
  </div>
</template>

<script>
import { ref, onMounted } from 'vue'
import NavBar from './components/NavBar.vue'
import Login from './components/Login.vue'
import Register from './components/Register.vue'
import ProductList from './components/ProductList.vue'
import ShoppingCart from './components/ShoppingCart.vue'

export default {
  name: 'App',
  components: {
    NavBar,
    Login,
    Register,
    ProductList,
    ShoppingCart
  },
  setup() {
    const currentView = ref('login')
    const isAuthenticated = ref(false)
    const currentUser = ref(null)

    // Check if user is logged in on app start
    onMounted(() => {
      const token = localStorage.getItem('token')
      const user = localStorage.getItem('user')
      if (token && user) {
        isAuthenticated.value = true
        currentUser.value = JSON.parse(user)
        currentView.value = 'products'
      }

      // Add event listeners for navigation
      window.addEventListener('navigate-to-products', () => {
        console.log('🔄 Navigation event: navigate-to-products')
        currentView.value = 'products'
      })
    })

    const handleLoginSuccess = (userData) => {
      console.log('✅ Login success in App.vue:', userData)
      isAuthenticated.value = true
      currentUser.value = userData
      currentView.value = 'products'
    }

    const showLogin = () => {
      currentView.value = 'login'
    }

    const showRegister = () => {
      currentView.value = 'register'
    }

    const showProducts = () => {
      currentView.value = 'products'
    }

    const showCart = () => {
      currentView.value = 'cart'
    }

    const logout = () => {
      isAuthenticated.value = false
      currentUser.value = null
      currentView.value = 'login'
      localStorage.removeItem('token')
      localStorage.removeItem('user')
    }

    return {
      currentView,
      isAuthenticated,
      currentUser,
      handleLoginSuccess,
      showLogin,
      showRegister,
      showProducts,
      showCart,
      logout
    }
  }
}
</script>

<style>
* {
  margin: 0;
  padding: 0;
  box-sizing: border-box;
}

body {
  font-family: 'Segoe UI', Tahoma, Geneva, Verdana, sans-serif;
  background-color: #f5f5f5;
}

.container {
  max-width: 1200px;
  margin: 0 auto;
  padding: 20px;
}

.btn {
  padding: 10px 16px;
  border: none;
  border-radius: 6px;
  cursor: pointer;
  font-size: 14px;
  font-weight: 500;
  transition: all 0.3s ease;
  margin: 5px;
}

.btn-primary {
  background-color: #4CAF50;
  color: white;
}

.btn-primary:hover {
  background-color: #388E3C;
  transform: translateY(-2px);
}

.btn-success {
  background-color: #28a745;
  color: white;
}

.btn-danger {
  background-color: #dc3545;
  color: white;
}

.btn-danger:hover {
  background-color: #c82333;
}

.form-group {
  margin-bottom: 15px;
}

.form-control {
  width: 100%;
  padding: 10px 12px;
  border: 2px solid #ddd;
  border-radius: 6px;
  font-size: 16px;
  transition: border-color 0.3s ease;
}

.form-control:focus {
  outline: none;
  border-color: #4CAF50;
  box-shadow: 0 0 0 3px rgba(76, 175, 80, 0.1);
}

.card {
  border: 1px solid #ddd;
  border-radius: 8px;
  padding: 15px;
  margin-bottom: 15px;
  box-shadow: 0 2px 4px rgba(0,0,0,0.1);
  background: white;
}
</style>