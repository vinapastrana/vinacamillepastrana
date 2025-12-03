<template>
  <div class="product-card">
    <div class="card">
      <div class="card-header">
        <h3>{{ product.name }}</h3>
      </div>
      <div class="card-body">
        <p class="description">{{ product.description }}</p>
        
        <div class="product-details">
          <div class="detail-item">
            <span class="label">Price:</span>
            <span class="price">₱{{ product.price.toFixed(2) }}</span>
          </div>
          <div class="detail-item">
            <span class="label">Stock:</span>
            <span class="stock" :class="{ 
              'low-stock': product.stock < 10, 
              'out-of-stock': product.stock === 0 
            }">
              {{ product.stock }} {{ product.stock === 1 ? 'unit' : 'units' }}
            </span>
          </div>
        </div>

        <div class="purchase-controls">
          <div class="quantity-control">
            <label for="quantity">Quantity:</label>
            <input 
              id="quantity"
              type="number" 
              v-model.number="quantity" 
              :max="product.stock" 
              min="1" 
              class="quantity-input"
              :disabled="product.stock === 0"
              @input="validateQuantity"
            />
          </div>
          
          <button 
            @click="handlePurchase" 
            class="btn btn-purchase"
            :disabled="isPurchaseDisabled"
            :class="{ 
              'btn-success': !isPurchaseDisabled,
              'btn-disabled': isPurchaseDisabled
            }"
          >
            {{ purchaseButtonText }}
          </button>
        </div>
      </div>
    </div>
  </div>
</template>

<script>
import { ref, computed } from 'vue'
import axios from 'axios'

export default {
  name: 'ProductCard',
  props: {
    product: {
      type: Object,
      required: true
    }
  },
  emits: ['product-purchased'],
  setup(props, { emit }) {
    const quantity = ref(1)
    const loading = ref(false)

    const isPurchaseDisabled = computed(() => {
      return loading.value || 
             quantity.value > props.product.stock || 
             quantity.value < 1 || 
             props.product.stock === 0
    })

    const purchaseButtonText = computed(() => {
      if (loading.value) return 'Purchasing...'
      if (props.product.stock === 0) return 'Out of Stock'
      if (quantity.value > props.product.stock) return 'Too Many'
      if (quantity.value < 1) return 'Invalid Qty'
      return `Buy Now - ₱${(props.product.price * quantity.value).toFixed(2)}`
    })

    const validateQuantity = () => {
      if (quantity.value > props.product.stock) {
        quantity.value = props.product.stock
      }
      if (quantity.value < 1) {
        quantity.value = 1
      }
      quantity.value = Math.floor(quantity.value)
    }

    const handlePurchase = async () => {
      const token = localStorage.getItem('token')
      
      if (!token) {
        alert('Please login first to make a purchase')
        return
      }

      if (props.product.stock === 0) {
        alert('This product is out of stock')
        return
      }

      loading.value = true
      
      try {
        const response = await axios.post(
          'http://localhost:5000/api/sales/buy',
          {
            product_id: props.product.id,
            quantity: quantity.value
          },
          {
            headers: {
              'Authorization': `Bearer ${token}`,
              'Content-Type': 'application/json'
            }
          }
        )

        alert(`✅ Purchase Successful!\n\nProduct: ${props.product.name}\nQuantity: ${quantity.value}\nTotal: ₱${(props.product.price * quantity.value).toFixed(2)}`)
        
        emit('product-purchased')
        quantity.value = 1
        
      } catch (error) {
        if (error.response?.status === 401) {
          alert('Session expired. Please login again.')
          localStorage.removeItem('token')
          localStorage.removeItem('user')
          window.location.reload()
        } else if (error.response?.status === 400) {
          alert(error.response.data?.message || 'Invalid request.')
        } else if (error.response?.status === 404) {
          alert('Product not found.')
        } else if (error.response?.status === 500) {
          alert('Server error. Please try again later.')
        } else {
          alert('Purchase failed. Please try again.')
        }
      } finally {
        loading.value = false
      }
    }

    return {
      quantity,
      loading,
      isPurchaseDisabled,
      purchaseButtonText,
      handlePurchase,
      validateQuantity
    }
  }
}
</script>

<style scoped>
.product-card {
  height: 100%;
}

.card {
  height: 100%;
  display: flex;
  flex-direction: column;
  background: white;
  border-radius: 10px;
  overflow: hidden;
  box-shadow: 0 4px 15px rgba(139, 69, 19, 0.1);
  transition: all 0.3s;
  border: 1px solid #E8F5E9;
}

.card:hover {
  transform: translateY(-5px);
  box-shadow: 0 8px 25px rgba(139, 69, 19, 0.15);
}

.card-header {
  background: linear-gradient(135deg, #4CAF50 0%, #2E7D32 100%);
  padding: 1rem;
  color: white;
}

.card-header h3 {
  margin: 0;
  font-weight: 600;
}

.card-body {
  padding: 1.5rem;
  flex-grow: 1;
  display: flex;
  flex-direction: column;
}

.description {
  flex-grow: 1;
  color: #5D4037;
  margin-bottom: 15px;
  line-height: 1.5;
  min-height: 60px;
}

.product-details {
  margin-bottom: 20px;
}

.detail-item {
  display: flex;
  justify-content: space-between;
  margin-bottom: 8px;
  padding-bottom: 8px;
  border-bottom: 1px solid #E8F5E9;
}

.label {
  color: #5D4037;
  font-weight: 500;
}

.price {
  font-weight: bold;
  color: #2E7D32;
  font-size: 1.2em;
}

.stock {
  font-weight: 500;
}

.low-stock {
  color: #FF9800;
  font-weight: bold;
}

.out-of-stock {
  color: #f44336;
  font-weight: bold;
}

.purchase-controls {
  margin-top: auto;
}

.quantity-control {
  margin-bottom: 15px;
}

.quantity-control label {
  display: block;
  margin-bottom: 5px;
  color: #5D4037;
  font-weight: 500;
}

.quantity-input {
  width: 100%;
  padding: 8px 12px;
  border: 2px solid #C8E6C9;
  border-radius: 6px;
  font-size: 16px;
  transition: all 0.3s;
}

.quantity-input:focus {
  outline: none;
  border-color: #4CAF50;
  box-shadow: 0 0 0 3px rgba(76, 175, 80, 0.1);
}

.quantity-input:disabled {
  background-color: #f5f5f5;
  cursor: not-allowed;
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

.btn-success {
  background: linear-gradient(135deg, #4CAF50 0%, #2E7D32 100%);
  color: white;
}

.btn-success:hover:not(:disabled) {
  transform: translateY(-2px);
  box-shadow: 0 4px 12px rgba(76, 175, 80, 0.4);
}

.btn-disabled {
  background: #cccccc;
  color: #666666;
  cursor: not-allowed;
  transform: none;
  box-shadow: none;
}
</style>