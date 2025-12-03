import { createApp } from 'vue'
import App from './App.vue'
import axios from 'axios'

axios.defaults.baseURL = import.meta.env.VITE_API_BASE || 'http://localhost:5000/api'

createApp(App).mount('#app')