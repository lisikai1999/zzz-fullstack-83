import { createApp } from 'vue'
import { createPinia } from 'pinia'
import { createRouter, createWebHistory } from 'vue-router'
import App from './App.vue'

import DashboardView from './views/DashboardView.vue'
import PickingView from './views/PickingView.vue'
import WaveView from './views/WaveView.vue'
import SlotView from './views/SlotView.vue'

const routes = [
  { path: '/', component: DashboardView, name: 'dashboard' },
  { path: '/picking', component: PickingView, name: 'picking' },
  { path: '/waves', component: WaveView, name: 'waves' },
  { path: '/slots', component: SlotView, name: 'slots' },
]

const router = createRouter({
  history: createWebHistory(),
  routes,
})

const app = createApp(App)
app.use(createPinia())
app.use(router)
app.mount('#app')
