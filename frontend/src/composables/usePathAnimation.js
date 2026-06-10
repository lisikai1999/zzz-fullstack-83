import { ref, onUnmounted } from 'vue'

export function usePathAnimation(canvasRef, rendererToScreen) {
  const isPlaying = ref(false)
  const progress = ref(0)
  let animFrame = null
  let pathData = null
  let startTime = 0
  const duration = 5000

  function startAnimation(path) {
    pathData = path
    isPlaying.value = true
    progress.value = 0
    startTime = performance.now()
    animate()
  }

  function stopAnimation() {
    isPlaying.value = false
    if (animFrame) {
      cancelAnimationFrame(animFrame)
      animFrame = null
    }
  }

  function animate() {
    if (!isPlaying.value || !pathData) return

    const elapsed = performance.now() - startTime
    progress.value = Math.min(elapsed / duration, 1)

    drawAnimationFrame()

    if (progress.value < 1) {
      animFrame = requestAnimationFrame(animate)
    } else {
      isPlaying.value = false
    }
  }

  function drawAnimationFrame() {
    const canvas = canvasRef.value
    if (!canvas || !pathData || pathData.length < 2) return
    const ctx = canvas.getContext('2d')

    const totalSegments = pathData.length - 1
    const currentSegment = Math.min(
      Math.floor(progress.value * totalSegments),
      totalSegments - 1
    )
    const segProgress = (progress.value * totalSegments) - currentSegment

    const from = pathData[currentSegment]
    const to = pathData[Math.min(currentSegment + 1, pathData.length - 1)]
    const x = from.x + (to.x - from.x) * segProgress
    const y = from.y + (to.y - from.y) * segProgress

    const [sx, sy] = rendererToScreen(x, y)

    // Draw trail
    ctx.beginPath()
    ctx.strokeStyle = 'rgba(33, 150, 243, 0.3)'
    ctx.lineWidth = 8
    const [startSx, startSy] = rendererToScreen(pathData[0].x, pathData[0].y)
    ctx.moveTo(startSx, startSy)
    for (let i = 1; i <= currentSegment; i++) {
      const [px, py] = rendererToScreen(pathData[i].x, pathData[i].y)
      ctx.lineTo(px, py)
    }
    ctx.lineTo(sx, sy)
    ctx.stroke()

    // Draw moving dot
    ctx.beginPath()
    ctx.arc(sx, sy, 8, 0, Math.PI * 2)
    ctx.fillStyle = '#2196F3'
    ctx.fill()
    ctx.strokeStyle = '#fff'
    ctx.lineWidth = 2
    ctx.stroke()
  }

  onUnmounted(stopAnimation)

  return { isPlaying, progress, startAnimation, stopAnimation, drawAnimationFrame }
}
