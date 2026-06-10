<template>
  <div class="view">
    <h2>储位优化建议</h2>
    <div v-if="pageLoading" class="loading-state">
      <div class="spinner"></div>
      <span>加载数据中...</span>
    </div>
    <div v-else-if="pageError" class="error-state">
      <span>加载失败: {{ pageError }}</span>
      <button class="btn-retry" @click="loadData">重试</button>
    </div>
    <template v-else>
      <div class="slot-layout">
        <div class="controls">
          <label>最小共现次数: <input type="number" v-model.number="minSupport" min="2" max="20" /></label>
          <label>最大建议数: <input type="number" v-model.number="maxSuggestions" min="5" max="50" /></label>
          <button class="btn" @click="loadCooccurrence" :disabled="coLoading">
            {{ coLoading ? '加载中...' : '查看共现分析' }}
          </button>
          <button class="btn btn-green" @click="generateSuggestions" :disabled="loading">
            {{ loading ? '分析中...' : '生成调整建议' }}
          </button>
          <div v-if="actionError" class="error-msg">{{ actionError }}</div>
        </div>
        <div class="chart-area">
          <StatsCharts :cooccurrence="cooccurrence" />
        </div>
      </div>
      <div class="suggestions-section" v-if="suggestions.length">
        <h3>储位调整建议 ({{ suggestions.length }} 条)</h3>
        <SlotSuggestions :suggestions="suggestions" />
      </div>
      <div class="canvas-section">
        <h3>仓库布局 — 搬迁建议示意</h3>
        <div class="legend" v-if="suggestions.length">
          <span class="legend-item"><span class="dot red"></span>当前位置</span>
          <span class="legend-item"><span class="dot green"></span>建议位置</span>
          <span class="legend-item"><span class="line-dash"></span>搬迁方向</span>
        </div>
        <WarehouseCanvas :config="whStore.config" :slots="whStore.slots" :heatmap="whStore.heatmap" :showHeatmap="true" :arrows="suggestions" />
      </div>
    </template>
  </div>
</template>

<script setup>
import { ref, onMounted } from 'vue'
import { useWarehouseStore } from '../stores/warehouse'
import { getCooccurrence, optimizeSlots } from '../api'
import StatsCharts from '../components/StatsCharts.vue'
import SlotSuggestions from '../components/SlotSuggestions.vue'
import WarehouseCanvas from '../components/WarehouseCanvas.vue'

const whStore = useWarehouseStore()
const minSupport = ref(3)
const maxSuggestions = ref(20)
const loading = ref(false)
const coLoading = ref(false)
const pageLoading = ref(true)
const pageError = ref(null)
const actionError = ref(null)
const cooccurrence = ref([])
const suggestions = ref([])

async function loadCooccurrence() {
  coLoading.value = true
  actionError.value = null
  try {
    const { data } = await getCooccurrence(minSupport.value, 50)
    cooccurrence.value = data
  } catch (e) {
    actionError.value = e.message || '共现分析失败'
  } finally {
    coLoading.value = false
  }
}

async function generateSuggestions() {
  loading.value = true
  actionError.value = null
  try {
    const { data } = await optimizeSlots(minSupport.value, maxSuggestions.value)
    suggestions.value = data
  } catch (e) {
    actionError.value = e.message || '生成建议失败'
  } finally {
    loading.value = false
  }
}

async function loadData() {
  pageLoading.value = true
  pageError.value = null
  try {
    await Promise.all([whStore.fetchConfig(), whStore.fetchSlots(), whStore.fetchHeatmap()])
    await loadCooccurrence()
  } catch (e) {
    pageError.value = e.message || '网络错误'
  } finally {
    pageLoading.value = false
  }
}

onMounted(loadData)
</script>

<style scoped>
.slot-layout { display: flex; gap: 20px; margin-bottom: 20px; }
.controls { width: 200px; display: flex; flex-direction: column; gap: 10px; }
.controls label { font-size: 13px; display: block; }
.controls input { width: 60px; padding: 3px; margin-left: 8px; }
.btn { padding: 8px 16px; background: #2196F3; color: #fff; border: none; border-radius: 6px; cursor: pointer; }
.btn:hover { background: #1976D2; }
.btn-green { background: #4CAF50; }
.btn-green:hover { background: #388E3C; }
.btn:disabled { background: #ccc; }
.chart-area { flex: 1; }
.suggestions-section { margin: 20px 0; }
.canvas-section { margin-top: 20px; }
.legend { display: flex; gap: 16px; margin-bottom: 8px; font-size: 12px; color: #555; align-items: center; }
.legend-item { display: flex; align-items: center; gap: 4px; }
.dot { width: 10px; height: 10px; border-radius: 50%; display: inline-block; }
.dot.red { background: #F44336; }
.dot.green { background: #4CAF50; }
.line-dash { width: 20px; height: 0; border-top: 2px dashed #666; display: inline-block; }
.error-msg { color: #d32f2f; font-size: 12px; background: #ffebee; padding: 6px 10px; border-radius: 4px; }
</style>
