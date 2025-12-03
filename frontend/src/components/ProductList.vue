<template>
  <div class="product-list">
    <div class="page-header">
      <h2>Available Products</h2>
      <p class="subtitle">Browse our premium CocoLumber products</p>
      <div class="user-info" v-if="user">
        Welcome, <strong>{{ user.username }}</strong> ({{ user.role }})
      </div>
      
      <div class="connection-test">
        <button @click="testConnection" class="btn-test">Test Backend Connection</button>
        <span v-if="connectionStatus" :class="connectionStatusClass">{{ connectionStatus }}</span>
      </div>
    </div>

    <div v-if="loading" class="loading">
      <div class="spinner"></div>
      <p>Loading products...</p>
    </div>

    <div v-else-if="error" class="error-message">
      <h3>Error Loading Products</h3>
      <p>{{ error }}</p>
      
      <div class="debug-info">
        <p><strong>Token:</strong> {{ token ? 'PRESENT' : 'MISSING' }}</p>
        <p><strong>Backend URL:</strong> http://localhost:5000/api/sales/products</p>
      </div>
      
      <button @click="fetchProducts" class="btn-retry">Try Again</button>
      <button @click="forceRefresh" class="btn-refresh">Force Refresh</button>
    </div>

    <div v-else-if="products.length === 0" class="no-products">
      <h3>No Products Available</h3>
      <p>There are no products in the database.</p>
      <button @click="fetchProducts" class="btn-retry">Reload</button>
    </div>

    <div v-else class="products-container">
      <div class="products-count">
        Found {{ products.length }} products
      </div>
      <div class="products-grid">
        <ProductCard 
          v-for="product in products" 
          :key="product.id" 
          :product="product"
          @product-purchased="fetchProducts"
        />
      </div>
    </div>
  </div>
</template>

<script>
import { ref, onMounted, computed } from 'vue'
import axios from 'axios'
import ProductCard from './ProductCard.vue'

export default {
  name: 'ProductList',
  components: {
    ProductCard
  },
  props: {
    user: {
      type: Object,
      default: null
    }
  },
  setup(props) {
    const products = ref([])
    const loading = ref(true)
    const error = ref('')
    const connectionStatus = ref('')

    const token = computed(() => localStorage.getItem('token'))

    const connectionStatusClass = computed(() => {
      return connectionStatus.value.includes('✅') ? 'status-success' : 'status-error'
    })

    const testConnection = async () => {
      connectionStatus.value = 'Testing...'
      try {
        const response = await axios.get('http://localhost:5000/')
        connectionStatus.value = '✅ Backend is running!'
      } catch (err) {
        connectionStatus.value = '❌ Backend not responding'
      }
    }

    const forceRefresh = () => {
      localStorage.removeItem('token')
      localStorage.removeItem('user')
      window.location.reload()
    }

    const fetchProducts = async () => {
      loading.value = true
      error.value = ''
      
      try {
        const currentToken = token.value
        
        if (!currentToken) {
          error.value = 'Please login first to view products'
          loading.value = false
          return
        }

        console.log('🔄 Fetching products...')
        
        const response = await axios.get('http://localhost:5000/api/sales/products', {
          headers: {
            'Authorization': `Bearer ${currentToken}`,
            'Content-Type': 'application/json'
          }
        })
        
        console.log('✅ Products received:', response.data)
        products.value = response.data
        
      } catch (err) {
        console.error('❌ Fetch error:', err)
        
        if (err.response?.status === 401) {
          error.value = 'Session expired. Please login again.'
          localStorage.removeItem('token')
          localStorage.removeItem('user')
          setTimeout(() => window.location.reload(), 2000)
        } else if (err.response?.status === 404) {
          error.value = 'API endpoint not found.'
        } else if (err.response?.status === 500) {
          error.value = 'Server error. Please check backend console.'
        } else if (err.request) {
          error.value = 'Cannot connect to server. Make sure backend is running on http://localhost:5000'
        } else {
          error.value = 'Failed to load products: ' + err.message
        }
      } finally {
        loading.value = false
      }
    }

    onMounted(() => {
      testConnection()
      fetchProducts()
      window.addEventListener('refresh-products', fetchProducts)
    })

    return {
      products,
      loading,
      error,
      connectionStatus,
      connectionStatusClass,
      token,
      fetchProducts,
      testConnection,
      forceRefresh
    }
  }
}
</script>

<style scoped>
.product-list {
  padding: 2rem;
  background: linear-gradient(135deg, #f5f5f5 0%, #e8f5e8 100%);
  min-height: 100vh;
}

.page-header {
  text-align: center;
  margin-bottom: 2.5rem;
}

.page-header h2 {
  color: #2E7D32;
  font-size: 2.2rem;
  margin-bottom: 0.5rem;
  font-weight: 600;
}

.subtitle {
  color: #5D4037;
  font-size: 1.1rem;
  margin-bottom: 0.5rem;
}

.user-info {
  background: #E3F2FD;
  padding: 8px 16px;
  border-radius: 20px;
  display: inline-block;
  font-size: 0.9rem;
  color: #1976D2;
  margin-bottom: 1rem;
}

.connection-test {
  margin: 15px 0;
}

.btn-test {
  background: #2196F3;
  color: white;
  border: none;
  padding: 8px 16px;
  border-radius: 5px;
  cursor: pointer;
  margin-right: 10px;
}

.status-success {
  color: #4CAF50;
  font-weight: bold;
}

.status-error {
  color: #f44336;
  font-weight: bold;
}

.products-container {
  max-width: 1200px;
  margin: 0 auto;
}

.products-count {
  text-align: center;
  margin-bottom: 1rem;
  color: #5D4037;
  font-weight: 500;
}

.products-grid {
  display: grid;
  grid-template-columns: repeat(auto-fill, minmax(320px, 1fr));
  gap: 25px;
}

.loading {
  text-align: center;
  padding: 40px;
  display: flex;
  flex-direction: column;
  align-items: center;
  gap: 15px;
}

.spinner {
  width: 40px;
  height: 40px;
  border: 4px solid #C8E6C9;
  border-top: 4px solid #4CAF50;
  border-radius: 50%;
  animation: spin 1s linear infinite;
}

@keyframes spin {
  0% { transform: rotate(0deg); }
  100% { transform: rotate(360deg); }
}

.loading p {
  color: #5D4037;
  font-size: 18px;
  margin: 0;
}

.error-message {
  text-align: center;
  padding: 30px;
  background-color: #FFEBEE;
  border-radius: 8px;
  border-left: 5px solid #D32F2F;
  max-width: 500px;
  margin: 20px auto;
}

.error-message h3 {
  color: #D32F2F;
  margin-bottom: 15px;
}

.error-message p {
  color: #5D4037;
  margin-bottom: 20px;
}

.debug-info {
  background: #f8f9fa;
  padding: 15px;
  border-radius: 5px;
  margin: 15px 0;
  text-align: left;
}

.debug-info p {
  margin: 5px 0;
  font-family: monospace;
}

.btn-retry {
  background: #4CAF50;
  color: white;
  border: none;
  padding: 10px 20px;
  border-radius: 5px;
  cursor: pointer;
  margin: 5px;
}

.btn-refresh {
  background: #FF9800;
  color: white;
  border: none;
  padding: 10px 20px;
  border-radius: 5px;
  cursor: pointer;
  margin: 5px;
}

.no-products {
  text-align: center;
  padding: 40px;
  color: #5D4037;
}

.no-products h3 {
  color: #FF9800;
  margin-bottom: 10px;
}
</style>