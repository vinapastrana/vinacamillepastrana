<template>
  <div class="shopping-cart">
    <div class="page-header">
      <h2>Shopping Cart</h2>
      <p class="subtitle">Review your CocoLumber selections</p>
      <div class="user-info" v-if="user">
        Shopping as: <strong>{{ user.username }}</strong>
      </div>
    </div>

    <div v-if="cartItems.length === 0" class="empty-cart">
      <div class="empty-icon">🛒</div>
      <h3>Your cart is empty</h3>
      <p>Browse our products and add some items to your cart</p>
      <button @click="goToProducts" class="btn-browse">Browse Products</button>
    </div>

    <div v-else>
      <div class="cart-summary">
        <div class="summary-item">
          <span>Total Items:</span>
          <span>{{ totalItems }}</span>
        </div>
        <div class="summary-item">
          <span>Total Products:</span>
          <span>{{ cartItems.length }}</span>
        </div>
        <div class="summary-item total">
          <span>Total Price:</span>
          <span>₱{{ totalPrice.toFixed(2) }}</span>
        </div>
      </div>

      <div class="cart-items">
        <div v-for="(item, index) in cartItems" :key="index" class="cart-item card">
          <div class="item-header">
            <h3>{{ item.name }}</h3>
            <button @click="removeFromCart(index)" class="btn-remove" title="Remove item">
              ×
            </button>
          </div>
          <div class="item-details">
            <div class="detail">
              <span class="label">Price:</span>
              <span class="value">₱{{ item.price.toFixed(2) }}</span>
            </div>
            <div class="detail">
              <span class="label">Quantity:</span>
              <div class="quantity-controls">
                <button @click="decreaseQuantity(index)" class="btn-quantity">-</button>
                <span class="quantity">{{ item.quantity }}</span>
                <button @click="increaseQuantity(index)" class="btn-quantity">+</button>
              </div>
            </div>
            <div class="detail">
              <span class="label">Total:</span>
              <span class="value total">₱{{ (item.price * item.quantity).toFixed(2) }}</span>
            </div>
          </div>
        </div>
      </div>

      <div class="checkout-section">
        <div class="checkout-summary">
          <h3>Order Summary</h3>
          <div class="summary-line">
            <span>Subtotal:</span>
            <span>₱{{ totalPrice.toFixed(2) }}</span>
          </div>
          <div class="summary-line">
            <span>Tax (10%):</span>
            <span>₱{{ (totalPrice * 0.1).toFixed(2) }}</span>
          </div>
          <div class="summary-line total">
            <span>Total:</span>
            <span>₱{{ (totalPrice * 1.1).toFixed(2) }}</span>
          </div>
        </div>
        
        <button @click="proceedToCheckout" class="btn-checkout" :disabled="checkoutLoading">
          {{ checkoutLoading ? 'Processing...' : 'Proceed to Checkout' }}
        </button>
        
        <button @click="clearCart" class="btn-clear">Clear Cart</button>
      </div>
    </div>
  </div>
</template>

<script>
import { ref, computed, onMounted } from 'vue'
import axios from 'axios'

export default {
  name: 'ShoppingCart',
  props: {
    user: {
      type: Object,
      default: null
    }
  },
  setup(props, { emit }) {
    const cartItems = ref([])
    const checkoutLoading = ref(false)

    // Load cart from localStorage on component mount
    onMounted(() => {
      const savedCart = localStorage.getItem('cocolumber_cart')
      if (savedCart) {
        try {
          cartItems.value = JSON.parse(savedCart)
          console.log('🛒 Cart loaded from localStorage:', cartItems.value)
        } catch (e) {
          console.error('Error loading cart from localStorage:', e)
          cartItems.value = []
        }
      }
    })

    // Save cart to localStorage whenever it changes
    const saveCart = () => {
      localStorage.setItem('cocolumber_cart', JSON.stringify(cartItems.value))
    }

    // Computed properties
    const totalItems = computed(() => {
      return cartItems.value.reduce((total, item) => total + item.quantity, 0)
    })

    const totalPrice = computed(() => {
      return cartItems.value.reduce((total, item) => total + (item.price * item.quantity), 0)
    })

    // Methods
    const removeFromCart = (index) => {
      cartItems.value.splice(index, 1)
      saveCart()
    }

    const increaseQuantity = (index) => {
      cartItems.value[index].quantity += 1
      saveCart()
    }

    const decreaseQuantity = (index) => {
      if (cartItems.value[index].quantity > 1) {
        cartItems.value[index].quantity -= 1
      } else {
        removeFromCart(index)
      }
      saveCart()
    }

    const clearCart = () => {
      if (confirm('Are you sure you want to clear your cart?')) {
        cartItems.value = []
        saveCart()
      }
    }

    const proceedToCheckout = async () => {
      if (!props.user) {
        alert('Please login to proceed with checkout')
        return
      }

      if (cartItems.value.length === 0) {
        alert('Your cart is empty')
        return
      }

      checkoutLoading.value = true

      try {
        const token = localStorage.getItem('token')
        if (!token) {
          throw new Error('No authentication token found. Please login again.')
        }

        console.log('🛒 Starting checkout process...', cartItems.value)

        // Process each item in cart
        const purchasePromises = cartItems.value.map(item => 
          axios.post('http://localhost:5000/api/sales/buy', {
            product_id: item.id,
            quantity: item.quantity
          }, {
            headers: {
              'Authorization': `Bearer ${token}`,
              'Content-Type': 'application/json'
            },
            timeout: 10000
          })
        )

        // Wait for all purchases to complete
        const results = await Promise.all(purchasePromises)
        
        console.log('✅ Checkout successful:', results)
        
        alert(`✅ Checkout Successful!\n\nTotal: ₱${(totalPrice.value * 1.1).toFixed(2)}\nItems: ${totalItems.value}\n\nThank you for your purchase!`)
        
        // Clear cart after successful checkout
        clearCart()
        
        // Emit event to refresh products
        window.dispatchEvent(new CustomEvent('refresh-products'))
        
      } catch (error) {
        console.error('❌ Checkout error:', error)
        if (error.response?.status === 401) {
          alert('Session expired. Please login again.')
          localStorage.removeItem('token')
          localStorage.removeItem('user')
          window.location.reload()
        } else if (error.response?.data?.message) {
          alert('Checkout failed: ' + error.response.data.message)
        } else if (error.code === 'NETWORK_ERROR') {
          alert('Cannot connect to server. Please check if backend is running.')
        } else {
          alert('Checkout failed: ' + (error.message || 'Please try again.'))
        }
      } finally {
        checkoutLoading.value = false
      }
    }

    const goToProducts = () => {
      console.log('🔄 Navigating to products...')
      window.dispatchEvent(new CustomEvent('navigate-to-products'))
    }

    return {
      cartItems,
      checkoutLoading,
      totalItems,
      totalPrice,
      removeFromCart,
      increaseQuantity,
      decreaseQuantity,
      clearCart,
      proceedToCheckout,
      goToProducts
    }
  }
}
</script>

<style scoped>
.shopping-cart {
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
  background: #E8F5E9;
  padding: 8px 16px;
  border-radius: 20px;
  display: inline-block;
  font-size: 0.9rem;
  color: #2E7D32;
}

.empty-cart {
  text-align: center;
  padding: 60px 20px;
  background: white;
  border-radius: 12px;
  box-shadow: 0 4px 15px rgba(139, 69, 19, 0.1);
  max-width: 500px;
  margin: 0 auto;
}

.empty-icon {
  font-size: 4rem;
  margin-bottom: 1.5rem;
}

.empty-cart h3 {
  color: #5D4037;
  margin-bottom: 1rem;
}

.empty-cart p {
  color: #8B4513;
  margin-bottom: 2rem;
}

.btn-browse {
  background: #4CAF50;
  color: white;
  border: none;
  padding: 12px 24px;
  border-radius: 6px;
  font-size: 16px;
  cursor: pointer;
  transition: all 0.3s;
}

.btn-browse:hover {
  background: #388E3C;
  transform: translateY(-2px);
}

.cart-summary {
  background: white;
  padding: 1.5rem;
  border-radius: 10px;
  box-shadow: 0 4px 15px rgba(139, 69, 19, 0.1);
  margin-bottom: 2rem;
  max-width: 400px;
  margin-left: auto;
}

.summary-item {
  display: flex;
  justify-content: space-between;
  padding: 10px 0;
  border-bottom: 1px solid #E8F5E9;
  color: #5D4037;
}

.summary-item.total {
  font-weight: bold;
  font-size: 1.2em;
  color: #2E7D32;
  border-bottom: none;
  padding-top: 15px;
}

.cart-items {
  margin-top: 20px;
}

.cart-item {
  margin-bottom: 20px;
  padding: 1.5rem;
  background: white;
  border-radius: 10px;
  box-shadow: 0 4px 15px rgba(139, 69, 19, 0.1);
  border-left: 5px solid #8B4513;
}

.item-header {
  display: flex;
  justify-content: space-between;
  align-items: center;
  margin-bottom: 1rem;
  padding-bottom: 1rem;
  border-bottom: 1px solid #E8F5E9;
}

.item-header h3 {
  margin: 0;
  color: #2E7D32;
  flex: 1;
}

.btn-remove {
  background: #FFEBEE;
  border: none;
  color: #D32F2F;
  width: 30px;
  height: 30px;
  border-radius: 50%;
  cursor: pointer;
  font-size: 1.2rem;
  display: flex;
  align-items: center;
  justify-content: center;
  transition: all 0.3s;
}

.btn-remove:hover {
  background: #D32F2F;
  color: white;
}

.item-details {
  display: grid;
  grid-template-columns: repeat(auto-fit, minmax(150px, 1fr));
  gap: 15px;
}

.detail {
  display: flex;
  flex-direction: column;
}

.label {
  color: #5D4037;
  font-weight: 500;
  margin-bottom: 5px;
}

.value {
  color: #2E7D32;
  font-weight: 600;
}

.value.total {
  color: #8B4513;
  font-size: 1.1em;
}

.quantity-controls {
  display: flex;
  align-items: center;
  gap: 10px;
}

.btn-quantity {
  background: #4CAF50;
  color: white;
  border: none;
  width: 30px;
  height: 30px;
  border-radius: 50%;
  cursor: pointer;
  display: flex;
  align-items: center;
  justify-content: center;
  font-weight: bold;
}

.btn-quantity:hover {
  background: #388E3C;
}

.quantity {
  font-weight: bold;
  min-width: 30px;
  text-align: center;
}

.checkout-section {
  margin-top: 2rem;
  text-align: center;
  background: white;
  padding: 2rem;
  border-radius: 10px;
  box-shadow: 0 4px 15px rgba(139, 69, 19, 0.1);
  max-width: 400px;
  margin: 2rem auto;
}

.checkout-summary {
  text-align: left;
  margin-bottom: 1.5rem;
}

.checkout-summary h3 {
  color: #2E7D32;
  margin-bottom: 1rem;
  text-align: center;
}

.summary-line {
  display: flex;
  justify-content: space-between;
  padding: 8px 0;
  border-bottom: 1px solid #E8F5E9;
}

.summary-line.total {
  font-weight: bold;
  font-size: 1.2em;
  color: #2E7D32;
  border-bottom: none;
  padding-top: 10px;
}

.btn-checkout {
  background: linear-gradient(135deg, #8B4513 0%, #5D4037 100%);
  color: white;
  padding: 15px 30px;
  border: none;
  border-radius: 8px;
  font-size: 1.1rem;
  font-weight: 600;
  cursor: pointer;
  transition: all 0.3s;
  box-shadow: 0 4px 15px rgba(139, 69, 19, 0.3);
  width: 100%;
  margin-bottom: 1rem;
}

.btn-checkout:hover:not(:disabled) {
  transform: translateY(-3px);
  box-shadow: 0 6px 20px rgba(139, 69, 19, 0.4);
}

.btn-checkout:disabled {
  background: #cccccc;
  cursor: not-allowed;
  transform: none;
  box-shadow: none;
}

.btn-clear {
  background: #f44336;
  color: white;
  border: none;
  padding: 10px 20px;
  border-radius: 6px;
  cursor: pointer;
  width: 100%;
}

.btn-clear:hover {
  background: #d32f2f;
}
</style>