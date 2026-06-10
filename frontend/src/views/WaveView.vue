<template>
  <div class="view">
    <h2>波次分配</h2>
    <div v-if="pageLoading" class="loading-state">
      <div class="spinner"></div>
      <span>加载数据中...</span>
    </div>
    <div v-else-if="pageError" class="error-state">
      <span>加载失败: {{ pageError }}</span>
      <button class="btn-retry" @click="loadData">重试</button>
    </div>
    <template v-else>
      <div class="wave-layout">
        <div class="config-panel">
          <h4>波次参数</h4>
          <label>每波最大订单数: <input type="number" v-model.number="maxOrders" min="2" max="20" /></label>
          <label>每波最大SKU数: <input type="number" v-model.number="maxSkus" min="5" max="50" /></label>
          <button class="btn" @click="generateWaves" :disabled="loading">
            {{ loading ? '计算中...' : '生成波次计划' }}
          </button>
          <div v-if="waveError" class="error-msg">{{ waveError }}</div>
          <div class="summary" v-if="waves.length">
            <p>共 {{ waves.length }} 个波次</p>
            <p>平均 {{ avgOrders }} 单/波</p>
            <p>平均 {{ avgSkus }} SKU/波</p>
            <p>平均距离 {{ avgDist }} m</p>
          </div>
        </div>
        <div class="wave-area">
          <WavePanel :waves="waves" :selectedWave="selectedWave" @select="onSelectWave" />
        </div>
      </div>
      <div class="canvas-section" v-if="selectedWave">
        <h3>波次 {{ selectedWave.wave_code }} 拣货路径 <span v-if="pathLoading" class="inline-spinner"></span></h3>
        <WarehouseCanvas
          v-if="wavePath"
          :config="whStore.config"
          :slots="whStore.slots"
          :path="wavePath?.path"
          :showHeatmap="false"
        />
      </div>
    </template>
  </div>
</template>

<script setup>
import { ref, computed, onMounted } from 'vue'
import { useWarehouseStore } from '../stores/warehouse'
import { planWaves, optimizePath } from '../api'
import WavePanel from '../components/WavePanel.vue'
import WarehouseCanvas from '../components/WarehouseCanvas.vue'

const whStore = useWarehouseStore()
const maxOrders = ref(5)
const maxSkus = ref(20)
const loading = ref(false)
const pageLoading = ref(true)
const pageError = ref(null)
const waveError = ref(null)
const pathLoading = ref(false)
const waves = ref([])
const selectedWave = ref(null)
const wavePath = ref(null)

const avgOrders = computed(() => {
  if (!waves.value.length) return 0
  return (waves.value.reduce((s, w) => s + w.total_orders, 0) / waves.value.length).toFixed(1)
})
const avgSkus = computed(() => {
  if (!waves.value.length) return 0
  return (waves.value.reduce((s, w) => s + w.total_skus, 0) / waves.value.length).toFixed(1)
})
const avgDist = computed(() => {
  if (!waves.value.length) return 0
  const dists = waves.value.filter(w => w.estimated_distance != null)
  if (!dists.length) return '—'
  return (dists.reduce((s, w) => s + w.estimated_distance, 0) / dists.length).toFixed(1)
})

async function generateWaves() {
  loading.value = true
  waveError.value = null
  try {
    const orderIds = whStore.orders.map(o => o.id)
    const { data } = await planWaves(orderIds, maxOrders.value, maxSkus.value)
    waves.value = data
  } catch (e) {
    waveError.value = e.message || '波次计算失败'
  } finally {
    loading.value = false
  }
}

async function onSelectWave(wave) {
  selectedWave.value = wave
  pathLoading.value = true
  wavePath.value = null
  try {
    const slotIds = []
    for (const skuId of (wave.sku_ids || [])) {
      const slot = whStore.slots.find(s => s.sku_id === skuId)
      if (slot) slotIds.push(slot.id)
    }
    if (slotIds.length) {
      const { data } = await optimizePath(slotIds)
      wavePath.value = data
    }
  } catch (e) {
    waveError.value = '路径计算失败'
  } finally {
    pathLoading.value = false
  }
}

async function loadData() {
  pageLoading.value = true
  pageError.value = null
  try {
    await Promise.all([whStore.fetchConfig(), whStore.fetchSlots(), whStore.fetchOrders()])
  } catch (e) {
    pageError.value = e.message || '网络错误'
  } finally {
    pageLoading.value = false
  }
}

onMounted(loadData)
</script>

<style scoped>
.wave-layout { display: flex; gap: 20px; margin-bottom: 20px; }
.config-panel { width: 200px; display: flex; flex-direction: column; gap: 10px; }
.config-panel label { font-size: 13px; display: block; }
.config-panel input { width: 60px; padding: 3px; margin-left: 8px; }
.btn { padding: 8px 16px; background: #2196F3; color: #fff; border: none; border-radius: 6px; cursor: pointer; }
.btn:hover { background: #1976D2; }
.btn:disabled { background: #ccc; }
.wave-area { flex: 1; }
.summary { background: #f5f5f5; border-radius: 6px; padding: 10px; font-size: 13px; }
.summary p { margin: 3px 0; }
.canvas-section { margin-top: 20px; }
.error-msg { color: #d32f2f; font-size: 12px; background: #ffebee; padding: 6px 10px; border-radius: 4px; }
.inline-spinner { display: inline-block; width: 14px; height: 14px; border: 2px solid #ccc; border-top-color: #2196F3; border-radius: 50%; animation: spin 0.6s linear infinite; vertical-align: middle; margin-left: 6px; }
</style>
