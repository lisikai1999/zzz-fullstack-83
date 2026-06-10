<template>
  <div class="slot-suggestions">
    <table v-if="suggestions.length">
      <thead>
        <tr>
          <th>商品</th>
          <th>当前货位</th>
          <th>建议货位</th>
          <th>节省距离</th>
          <th>原因</th>
        </tr>
      </thead>
      <tbody>
        <tr v-for="(s, i) in suggestions" :key="i">
          <td><strong>{{ s.sku_code }}</strong><br><small>{{ s.sku_name }}</small></td>
          <td class="code">{{ s.from_slot_code }}</td>
          <td class="code highlight">{{ s.to_slot_code || '—' }}</td>
          <td class="num">{{ s.distance_saved }}m</td>
          <td class="reason">{{ s.reason }}</td>
        </tr>
      </tbody>
    </table>
    <div v-else class="empty">暂无优化建议，请点击"生成建议"</div>
  </div>
</template>

<script setup>
defineProps({
  suggestions: { type: Array, default: () => [] },
})
</script>

<style scoped>
.slot-suggestions { overflow-x: auto; }
table { width: 100%; border-collapse: collapse; font-size: 13px; }
th { background: #f5f5f5; padding: 8px 12px; text-align: left; font-weight: 600; }
td { padding: 8px 12px; border-bottom: 1px solid #eee; }
.code { font-family: monospace; font-size: 12px; }
.highlight { color: #2196F3; font-weight: 600; }
.num { font-weight: 600; color: #4CAF50; }
.reason { font-size: 11px; color: #666; max-width: 200px; }
.empty { color: #999; padding: 20px; text-align: center; }
</style>
