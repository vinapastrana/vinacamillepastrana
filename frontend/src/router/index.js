import { createRouter, createWebHistory } from 'vue-router'
import { authStore } from '../authStore'

const routes = [
  {
    path: '/',
    redirect: '/products'
  },
  {
    path: '/login',
    name: 'Login',
    component: () => import('../components/Login.vue')
  },
  {
    path: '/register',
    name: 'Register',
    component: () => import('../components/Register.vue')
  },
  {
    path: '/products',
    name: 'Products',
    component: () => import('../components/ProductList.vue')
  },
  {
    path: '/cart',
    name: 'Cart',
    component: () => import('../components/ShoppingCart.vue')
  },
  {
    path: '/sales',
    name: 'Sales',
    component: () => import('../components/SalesHistory.vue')
  },
  {
    path: '/admin',
    name: 'Admin',
    component: () => import('../components/AdminDashboard.vue')
  }
]

const router = createRouter({
  history: createWebHistory(),
  routes
})

router.beforeEach((to, from, next) => {
  const publicPages = ['/login', '/register']
  const authRequired = !publicPages.includes(to.path)
  const adminRequired = to.path === '/admin'

  if (authRequired && !authStore.isAuthenticated) {
    next('/login')
  } else if (adminRequired && !authStore.isAdmin) {
    next('/products')
  } else {
    next()
  }
})

export default router