<template>
  <canvas ref="canvas" :width="canvasWidth" :height="canvasHeight" class="warehouse-canvas"></canvas>
</template>

<script setup>
import { ref, onMounted, watch, computed } from 'vue'
import { useCanvasRenderer } from '../composables/useCanvasRenderer'
import { usePathAnimation } from '../composables/usePathAnimation'

const props = defineProps({
  config: Object,
  slots: Array,
  heatmap: Array,
  path: Array,
  arrows: Array,
  showHeatmap: { type: Boolean, default: false },
  animate: { type: Boolean, default: false },
})

const canvas = ref(null)
const scale = 20
const canvasWidth = computed(() => {
  if (!props.config) return 800
  return props.config.num_aisles * 3 * scale + 100
})
const canvasHeight = computed(() => {
  if (!props.config) return 600
  return props.config.aisle_length * scale + 100
})

const { toScreen, drawWarehouse, drawPath, drawArrows } = useCanvasRenderer(canvas, { scale })
const { isPlaying, startAnimation, stopAnimation, drawAnimationFrame } = usePathAnimation(canvas, toScreen)

function render() {
  if (!canvas.value || !props.config || !props.slots) return
  const ctx = canvas.value.getContext('2d')
  drawWarehouse(ctx, props.config, props.slots, props.showHeatmap ? props.heatmap : null)
  if (props.path && !props.animate) {
    drawPath(ctx, props.path)
  }
  if (props.arrows && props.arrows.length) {
    drawArrows(ctx, props.arrows)
  }
}

let animLoop = null
function startAnim() {
  if (!props.path || props.path.length < 2) return
  stopAnimation()
  startAnimation(props.path)
  animLoop = setInterval(() => {
    if (!canvas.value) return
    const ctx = canvas.value.getContext('2d')
    drawWarehouse(ctx, props.config, props.slots, props.showHeatmap ? props.heatmap : null)
    drawPath(ctx, props.path, 'rgba(33,150,243,0.2)')
    drawAnimationFrame()
  }, 16)
}

watch(() => [props.config, props.slots, props.heatmap, props.path, props.showHeatmap, props.arrows], render, { deep: true })
watch(() => props.animate, (val) => {
  if (val) startAnim()
  else {
    stopAnimation()
    if (animLoop) clearInterval(animLoop)
    render()
  }
})

onMounted(render)

defineExpose({ render })
</script>

<style scoped>
.warehouse-canvas {
  border: 1px solid #e0e0e0;
  border-radius: 8px;
  background: #fafafa;
}
</style>
