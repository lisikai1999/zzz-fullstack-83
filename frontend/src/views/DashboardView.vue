<template>
  <div class="view">
    <h2>仓库总览</h2>
    <div v-if="loading" class="loading-state">
      <div class="spinner"></div>
      <span>加载仓库数据中...</span>
    </div>
    <div v-else-if="error" class="error-state">
      <span>加载失败: {{ error }}</span>
      <button class="btn-retry" @click="loadData">重试</button>
    </div>
    <template v-else>
      <div class="stats-grid" v-if="store.config">
        <div class="stat-card">
          <div class="stat-value">{{ store.config.num_aisles }}</div>
          <div class="stat-label">通道数</div>
        </div>
        <div class="stat-card">
          <div class="stat-value">{{ store.slots.length }}</div>
          <div class="stat-label">总货位</div>
        </div>
        <div class="stat-card">
          <div class="stat-value">{{ store.orders.length }}</div>
          <div class="stat-label">待拣订单</div>
        </div>
        <div class="stat-card">
          <div class="stat-value">{{ occupiedSlots }}</div>
          <div class="stat-label">已用货位</div>
        </div>
      </div>
      <div class="section">
        <h3>货位热力图</h3>
        <WarehouseCanvas :config="store.config" :slots="store.slots" :heatmap="store.heatmap" :showHeatmap="true" />
      </div>
      <div class="section">
        <StatsCharts :heatmap="store.heatmap" />
      </div>
    </template>
  </div>
</template>

<script setup>
import { ref, computed, onMounted } from 'vue'
import { useWarehouseStore } from '../stores/warehouse'
import WarehouseCanvas from '../components/WarehouseCanvas.vue'
import StatsCharts from '../components/StatsCharts.vue'

const store = useWarehouseStore()
const loading = ref(true)
const error = ref(null)

const occupiedSlots = computed(() => store.slots.filter(s => s.sku_id).length)

async function loadData() {
  loading.value = true
  error.value = null
  try {
    await Promise.all([store.fetchConfig(), store.fetchSlots(), store.fetchHeatmap(), store.fetchOrders()])
  } catch (e) {
    error.value = e.message || '网络错误'
  } finally {
    loading.value = false
  }
}

onMounted(loadData)
</script>
