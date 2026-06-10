<template>
  <div class="wave-panel">
    <div v-for="wave in waves" :key="wave.id || wave.wave_code" class="wave-card" :class="{ active: selectedWave === wave }" @click="$emit('select', wave)">
      <div class="wave-header">
        <strong>{{ wave.wave_code }}</strong>
        <span class="badge">{{ wave.total_orders }} 单</span>
      </div>
      <div class="wave-meta">
        <span>SKU: {{ wave.total_skus }}</span>
        <span v-if="wave.estimated_distance">路径: {{ wave.estimated_distance }}m</span>
      </div>
      <div class="wave-orders">
        <span v-for="code in (wave.order_codes || []).slice(0, 5)" :key="code" class="order-tag">{{ code }}</span>
        <span v-if="(wave.order_codes || []).length > 5" class="more">+{{ wave.order_codes.length - 5 }}</span>
      </div>
    </div>
    <div v-if="!waves.length" class="empty">暂无波次数据，请先生成波次计划</div>
  </div>
</template>

<script setup>
defineProps({
  waves: { type: Array, default: () => [] },
  selectedWave: { type: Object, default: null },
})
defineEmits(['select'])
</script>

<style scoped>
.wave-panel { display: flex; flex-wrap: wrap; gap: 12px; }
.wave-card {
  border: 1px solid #e0e0e0; border-radius: 8px; padding: 12px;
  width: 220px; cursor: pointer; transition: all 0.2s;
}
.wave-card:hover { border-color: #2196F3; box-shadow: 0 2px 8px rgba(33,150,243,0.15); }
.wave-card.active { border-color: #2196F3; background: #E3F2FD; }
.wave-header { display: flex; justify-content: space-between; align-items: center; margin-bottom: 6px; }
.badge { background: #2196F3; color: #fff; border-radius: 10px; padding: 2px 8px; font-size: 12px; }
.wave-meta { font-size: 12px; color: #666; margin-bottom: 6px; display: flex; gap: 12px; }
.wave-orders { display: flex; flex-wrap: wrap; gap: 4px; }
.order-tag { background: #f0f0f0; border-radius: 4px; padding: 1px 6px; font-size: 11px; }
.more { font-size: 11px; color: #999; }
.empty { color: #999; padding: 20px; }
</style>
