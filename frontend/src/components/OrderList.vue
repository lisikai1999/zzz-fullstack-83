<template>
  <div class="order-list">
    <div class="list-header">
      <h4>待拣订单 ({{ orders.length }})</h4>
      <button class="btn-sm" @click="selectAll">全选</button>
      <button class="btn-sm" @click="clearAll">清除</button>
    </div>
    <div class="list-body">
      <label v-for="order in orders" :key="order.id" class="order-item" :class="{ selected: selected.has(order.id) }">
        <input type="checkbox" :checked="selected.has(order.id)" @change="toggle(order.id)" />
        <span class="order-code">{{ order.order_code }}</span>
        <span class="sku-count">{{ order.lines.length }} SKU</span>
      </label>
    </div>
  </div>
</template>

<script setup>
import { ref, computed } from 'vue'

const props = defineProps({
  orders: { type: Array, default: () => [] },
})
const emit = defineEmits(['update:selected'])

const selected = ref(new Set())

function toggle(id) {
  const s = new Set(selected.value)
  if (s.has(id)) s.delete(id)
  else s.add(id)
  selected.value = s
  emit('update:selected', Array.from(s))
}

function selectAll() {
  selected.value = new Set(props.orders.map(o => o.id))
  emit('update:selected', Array.from(selected.value))
}

function clearAll() {
  selected.value = new Set()
  emit('update:selected', [])
}

defineExpose({ selected })
</script>

<style scoped>
.order-list { border: 1px solid #e0e0e0; border-radius: 8px; overflow: hidden; }
.list-header { display: flex; align-items: center; gap: 8px; padding: 8px 12px; background: #f5f5f5; }
.list-header h4 { margin: 0; flex: 1; font-size: 14px; }
.btn-sm { padding: 2px 8px; font-size: 11px; border: 1px solid #ccc; border-radius: 4px; cursor: pointer; background: #fff; }
.btn-sm:hover { background: #e3f2fd; }
.list-body { max-height: 400px; overflow-y: auto; }
.order-item {
  display: flex; align-items: center; gap: 8px; padding: 6px 12px;
  border-bottom: 1px solid #f0f0f0; cursor: pointer;
}
.order-item:hover { background: #f9f9f9; }
.order-item.selected { background: #e3f2fd; }
.order-code { font-family: monospace; font-size: 12px; flex: 1; }
.sku-count { font-size: 11px; color: #999; }
</style>
