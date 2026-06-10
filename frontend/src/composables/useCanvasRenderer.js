import { ref, onMounted, onUnmounted, watch } from 'vue'

export function useCanvasRenderer(canvasRef, options = {}) {
  const scale = ref(options.scale || 20)
  const offsetX = ref(options.offsetX || 40)
  const offsetY = ref(options.offsetY || 40)

  function toScreen(x, y) {
    return [x * scale.value + offsetX.value, y * scale.value + offsetY.value]
  }

  function drawWarehouse(ctx, config, slots, heatmap = null) {
    const w = ctx.canvas.width
    const h = ctx.canvas.height
    ctx.clearRect(0, 0, w, h)

    ctx.fillStyle = '#f5f5f5'
    ctx.fillRect(0, 0, w, h)

    const numAisles = config.num_aisles
    const aisleLen = config.aisle_length
    const aisleWidth = 3.0

    // Draw cross-aisles
    ctx.fillStyle = '#e8e8e8'
    const crossPositions = [0, Math.floor(aisleLen / 2), aisleLen - 1]
    for (const cy of crossPositions) {
      const [x1, y1] = toScreen(0, cy - 0.3)
      const [x2, y2] = toScreen(numAisles * aisleWidth, cy + 0.3)
      ctx.fillRect(x1, y1, x2 - x1, y2 - y1)
    }

    // Draw aisles
    for (let a = 0; a < numAisles; a++) {
      const ax = a * aisleWidth + aisleWidth / 2
      const [sx, sy] = toScreen(ax - 0.4, 0)
      const [ex, ey] = toScreen(ax + 0.4, aisleLen - 1)
      ctx.fillStyle = '#fff'
      ctx.fillRect(sx, sy, ex - sx, ey - sy)
      ctx.strokeStyle = '#ddd'
      ctx.strokeRect(sx, sy, ex - sx, ey - sy)

      // Aisle label
      ctx.fillStyle = '#666'
      ctx.font = '10px sans-serif'
      ctx.textAlign = 'center'
      const [lx, ly] = toScreen(ax, -1.2)
      ctx.fillText(`A${String(a).padStart(2, '0')}`, lx, ly)
    }

    // Build heatmap lookup
    const heatLookup = {}
    let maxCount = 1
    if (heatmap) {
      for (const item of heatmap) {
        heatLookup[item.slot_id] = item.count
        if (item.count > maxCount) maxCount = item.count
      }
    }

    // Draw slots
    for (const slot of slots) {
      const [sx, sy] = toScreen(slot.x, slot.y)
      const size = scale.value * 0.35

      if (heatmap && heatLookup[slot.id] !== undefined) {
        const intensity = heatLookup[slot.id] / maxCount
        ctx.fillStyle = heatColor(intensity)
      } else if (slot.sku_id) {
        ctx.fillStyle = '#4CAF50'
      } else {
        ctx.fillStyle = '#ccc'
      }

      ctx.fillRect(sx - size / 2, sy - size / 2, size, size)
    }
  }

  function drawPath(ctx, path, color = '#2196F3') {
    if (!path || path.length < 2) return

    ctx.beginPath()
    ctx.strokeStyle = color
    ctx.lineWidth = 2.5
    ctx.setLineDash([])

    const [sx, sy] = toScreen(path[0].x, path[0].y)
    ctx.moveTo(sx, sy)

    for (let i = 1; i < path.length; i++) {
      const [px, py] = toScreen(path[i].x, path[i].y)
      ctx.lineTo(px, py)
    }
    ctx.stroke()

    // Draw pick points
    for (const wp of path) {
      if (wp.type === 'pick') {
        const [px, py] = toScreen(wp.x, wp.y)
        ctx.beginPath()
        ctx.arc(px, py, 5, 0, Math.PI * 2)
        ctx.fillStyle = '#FF5722'
        ctx.fill()
        ctx.strokeStyle = '#fff'
        ctx.lineWidth = 1.5
        ctx.stroke()
      }
    }

    // Start point
    const [startX, startY] = toScreen(path[0].x, path[0].y)
    ctx.beginPath()
    ctx.arc(startX, startY, 6, 0, Math.PI * 2)
    ctx.fillStyle = '#4CAF50'
    ctx.fill()
  }

  function heatColor(t) {
    const r = Math.round(255 * Math.min(1, t * 2))
    const g = Math.round(255 * Math.min(1, (1 - t) * 2))
    return `rgba(${r}, ${g}, 0, 0.7)`
  }

  function drawArrows(ctx, suggestions) {
    if (!suggestions || !suggestions.length) return

    for (let i = 0; i < suggestions.length; i++) {
      const s = suggestions[i]
      if (s.from_x == null || s.to_x == null) continue

      const [x1, y1] = toScreen(s.from_x, s.from_y)
      const [x2, y2] = toScreen(s.to_x, s.to_y)

      // Draw line
      ctx.beginPath()
      ctx.strokeStyle = `hsla(${(i * 40) % 360}, 80%, 45%, 0.8)`
      ctx.lineWidth = 2
      ctx.setLineDash([4, 3])
      ctx.moveTo(x1, y1)
      ctx.lineTo(x2, y2)
      ctx.stroke()
      ctx.setLineDash([])

      // Draw arrowhead
      const angle = Math.atan2(y2 - y1, x2 - x1)
      const headLen = 8
      ctx.beginPath()
      ctx.fillStyle = ctx.strokeStyle
      ctx.moveTo(x2, y2)
      ctx.lineTo(x2 - headLen * Math.cos(angle - 0.4), y2 - headLen * Math.sin(angle - 0.4))
      ctx.lineTo(x2 - headLen * Math.cos(angle + 0.4), y2 - headLen * Math.sin(angle + 0.4))
      ctx.closePath()
      ctx.fill()

      // Draw from-dot (red)
      ctx.beginPath()
      ctx.arc(x1, y1, 4, 0, Math.PI * 2)
      ctx.fillStyle = '#F44336'
      ctx.fill()

      // Draw to-dot (green)
      ctx.beginPath()
      ctx.arc(x2, y2, 4, 0, Math.PI * 2)
      ctx.fillStyle = '#4CAF50'
      ctx.fill()
    }
  }

  return { toScreen, drawWarehouse, drawPath, drawArrows, scale, offsetX, offsetY }
}
