<template>
  <nav class="navbar">
    <div class="nav-brand">
      <div class="brand-content">
        <div class="logo">🌴</div>
        <h2>CocoLumber System</h2>
      </div>
    </div>
    <div class="nav-links">
      <button @click="showProducts" class="nav-link">Products</button>
      <button @click="showCart" class="nav-link">Cart</button>
      <button @click="logout" class="btn btn-danger">Logout</button>
    </div>
  </nav>
</template>

<script>
export default {
  name: 'NavBar',
  emits: ['show-products', 'show-cart', 'logout'],
  methods: {
    showProducts() {
      this.$emit('show-products')
    },
    showCart() {
      this.$emit('show-cart')
    },
    logout() {
      this.$emit('logout')
    }
  }
}
</script>

<style scoped>
.navbar {
  display: flex;
  justify-content: space-between;
  align-items: center;
  padding: 1rem 2rem;
  background: linear-gradient(135deg, #5D4037 0%, #8B4513 100%);
  color: white;
  box-shadow: 0 2px 10px rgba(139, 69, 19, 0.3);
  position: relative;
  z-index: 1000;
}

.navbar::after {
  content: '';
  position: absolute;
  bottom: 0;
  left: 0;
  right: 0;
  height: 3px;
  background: linear-gradient(90deg, #4CAF50, #8B4513);
}

.brand-content {
  display: flex;
  align-items: center;
  gap: 10px;
}

.logo {
  font-size: 2rem;
}

.nav-brand h2 {
  margin: 0;
  color: white;
  font-weight: 600;
}

.nav-links {
  display: flex;
  gap: 1rem;
  align-items: center;
}

.nav-link {
  background: rgba(255, 255, 255, 0.1);
  border: 1px solid rgba(255, 255, 255, 0.2);
  color: white;
  padding: 0.5rem 1.2rem;
  border-radius: 6px;
  cursor: pointer;
  font-size: 16px;
  transition: all 0.3s;
}

.nav-link:hover {
  background: rgba(76, 175, 80, 0.8);
  transform: translateY(-2px);
  box-shadow: 0 4px 8px rgba(0, 0, 0, 0.2);
}

.btn {
  padding: 0.5rem 1.2rem;
  border: none;
  border-radius: 6px;
  font-size: 16px;
  font-weight: 500;
  cursor: pointer;
  transition: all 0.3s;
}

.btn-danger {
  background-color: #D32F2F;
  color: white;
}

.btn-danger:hover {
  background-color: #B71C1C;
  transform: translateY(-2px);
  box-shadow: 0 4px 8px rgba(211, 47, 47, 0.3);
}
</style>