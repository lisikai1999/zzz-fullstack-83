<template>
  <div ref="chartEl" class="stats-chart"></div>
</template>

<script setup>
import { ref, onMounted, watch } from 'vue'
import * as echarts from 'echarts'

const props = defineProps({
  heatmap: { type: Array, default: () => [] },
  cooccurrence: { type: Array, default: () => [] },
})

const chartEl = ref(null)
let chart = null

function renderChart() {
  if (!chartEl.value) return
  if (!chart) {
    chart = echarts.init(chartEl.value)
  }

  if (props.cooccurrence.length) {
    renderCooccurrenceChart()
  } else if (props.heatmap.length) {
    renderHeatmapChart()
  }
}

function renderHeatmapChart() {
  const sorted = [...props.heatmap].sort((a, b) => b.count - a.count).slice(0, 20)
  chart.setOption({
    title: { text: '货位访问频次 TOP20', left: 'center', textStyle: { fontSize: 14 } },
    tooltip: {},
    xAxis: { type: 'category', data: sorted.map(s => s.slot_code), axisLabel: { rotate: 45, fontSize: 10 } },
    yAxis: { type: 'value', name: '访问次数' },
    series: [{
      type: 'bar',
      data: sorted.map(s => s.count),
      itemStyle: {
        color: (params) => {
          const t = params.dataIndex / sorted.length
          return `rgb(${Math.round(255 * t)}, ${Math.round(255 * (1 - t))}, 0)`
        }
      }
    }]
  })
}

function renderCooccurrenceChart() {
  const data = props.cooccurrence.slice(0, 15)
  chart.setOption({
    title: { text: 'SKU共现频次 (Lift值)', left: 'center', textStyle: { fontSize: 14 } },
    tooltip: { formatter: (p) => `${p.name}: 共现${p.value[1]}次, Lift=${p.value[2]}` },
    xAxis: { type: 'category', data: data.map(d => `${d.sku_a_code}-${d.sku_b_code}`), axisLabel: { rotate: 45, fontSize: 9 } },
    yAxis: [
      { type: 'value', name: '共现次数' },
      { type: 'value', name: 'Lift', splitLine: { show: false } }
    ],
    series: [
      { type: 'bar', data: data.map(d => d.count), name: '共现次数' },
      { type: 'line', yAxisIndex: 1, data: data.map(d => d.lift), name: 'Lift', lineStyle: { color: '#FF5722' }, itemStyle: { color: '#FF5722' } }
    ]
  })
}

onMounted(renderChart)
watch(() => [props.heatmap, props.cooccurrence], renderChart, { deep: true })
</script>

<style scoped>
.stats-chart { width: 100%; height: 300px; }
</style>
