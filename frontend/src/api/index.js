import axios from 'axios'

const api = axios.create({
  baseURL: '/api',
})

export function getWarehouse() {
  return api.get('/warehouse')
}

export function getSlots() {
  return api.get('/warehouse/slots')
}

export function getHeatmap() {
  return api.get('/warehouse/heatmap')
}

export function getOrders(limit = 50, offset = 0) {
  return api.get('/warehouse/orders', { params: { limit, offset } })
}

export function optimizePath(slotIds, strategy = 'optimized') {
  return api.post('/picking/optimize', { slot_ids: slotIds, strategy })
}

export function planWaves(orderIds, maxOrders = 5, maxSkus = 20) {
  return api.post('/waves/plan', {
    order_ids: orderIds,
    max_orders_per_wave: maxOrders,
    max_skus_per_wave: maxSkus,
  })
}

export function getWaves() {
  return api.get('/waves')
}

export function getWaveDetail(id) {
  return api.get(`/waves/${id}`)
}

export function getCooccurrence(minSupport = 3, limit = 50) {
  return api.get('/slots/cooccurrence', { params: { min_support: minSupport, limit } })
}

export function optimizeSlots(minSupport = 3, maxSuggestions = 20) {
  return api.post('/slots/optimize', { min_support: minSupport, max_suggestions: maxSuggestions })
}

export function seedData() {
  return api.post('/warehouse/seed')
}
