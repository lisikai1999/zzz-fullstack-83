<template>
  <div class="view">
    <h2>拣货路径优化</h2>
    <div v-if="pageLoading" class="loading-state">
      <div class="spinner"></div>
      <span>加载数据中...</span>
    </div>
    <div v-else-if="pageError" class="error-state">
      <span>加载失败: {{ pageError }}</span>
      <button class="btn-retry" @click="loadData">重试</button>
    </div>
    <div v-else class="picking-layout">
      <div class="sidebar">
        <OrderList :orders="store.orders" @update:selected="onSelectOrders" />
        <div class="controls">
          <label>策略:
            <select v-model="strategy">
              <option value="optimized">智能优化 (NN+2-opt)</option>
              <option value="serpentine">S形遍历</option>
            </select>
          </label>
          <button class="btn" @click="optimize" :disabled="!selectedOrders.length || optimizing">
            {{ optimizing ? '计算中...' : '计算最优路径' }}
          </button>
          <button class="btn btn-anim" @click="toggleAnim" v-if="pathResult">
            {{ animating ? '停止动画' : '播放动画' }}
          </button>
        </div>
        <div v-if="optimizeError" class="error-msg">{{ optimizeError }}</div>
        <div class="result" v-if="pathResult">
          <p><strong>总距离:</strong> {{ pathResult.total_distance }} m</p>
          <p><strong>拣货顺序:</strong> {{ pathResult.ordered_slots.length }} 个货位</p>
        </div>
      </div>
      <div class="canvas-area">
        <WarehouseCanvas
          :config="store.config"
          :slots="store.slots"
          :heatmap="store.heatmap"
          :path="pathResult?.path"
          :showHeatmap="true"
          :animate="animating"
        />
      </div>
    </div>
  </div>
</template>

<script setup>
import { ref, onMounted } from 'vue'
import { useWarehouseStore } from '../stores/warehouse'
import { optimizePath } from '../api'
import WarehouseCanvas from '../components/WarehouseCanvas.vue'
import OrderList from '../components/OrderList.vue'

const store = useWarehouseStore()
const selectedOrders = ref([])
const strategy = ref('optimized')
const pathResult = ref(null)
const animating = ref(false)
const pageLoading = ref(true)
const pageError = ref(null)
const optimizing = ref(false)
const optimizeError = ref(null)

function onSelectOrders(ids) {
  selectedOrders.value = ids
}

async function optimize() {
  optimizing.value = true
  optimizeError.value = null
  try {
    const orders = store.orders.filter(o => selectedOrders.value.includes(o.id))
    const slotIds = []
    for (const order of orders) {
      for (const line of order.lines) {
        const slot = store.slots.find(s => s.sku_id === line.sku_id)
        if (slot && !slotIds.includes(slot.id)) slotIds.push(slot.id)
      }
    }
    if (!slotIds.length) return
    const { data } = await optimizePath(slotIds, strategy.value)
    pathResult.value = data
  } catch (e) {
    optimizeError.value = e.message || '路径计算失败'
  } finally {
    optimizing.value = false
  }
}

function toggleAnim() {
  animating.value = !animating.value
}

async function loadData() {
  pageLoading.value = true
  pageError.value = null
  try {
    await Promise.all([store.fetchConfig(), store.fetchSlots(), store.fetchHeatmap(), store.fetchOrders()])
  } catch (e) {
    pageError.value = e.message || '网络错误'
  } finally {
    pageLoading.value = false
  }
}

onMounted(loadData)
</script>

<style scoped>
.picking-layout { display: flex; gap: 20px; }
.sidebar { width: 280px; flex-shrink: 0; display: flex; flex-direction: column; gap: 12px; }
.canvas-area { flex: 1; overflow: auto; }
.controls { display: flex; flex-direction: column; gap: 8px; }
.controls label { font-size: 13px; }
.controls select { width: 100%; padding: 4px; margin-top: 4px; }
.btn { padding: 8px 16px; background: #2196F3; color: #fff; border: none; border-radius: 6px; cursor: pointer; font-size: 13px; }
.btn:hover { background: #1976D2; }
.btn:disabled { background: #ccc; cursor: not-allowed; }
.btn-anim { background: #FF5722; }
.btn-anim:hover { background: #E64A19; }
.result { background: #f5f5f5; border-radius: 8px; padding: 12px; font-size: 13px; }
.result p { margin: 4px 0; }
.error-msg { color: #d32f2f; font-size: 12px; background: #ffebee; padding: 6px 10px; border-radius: 4px; }
</style>
