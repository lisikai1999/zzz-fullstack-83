import { defineStore } from 'pinia'
import { ref } from 'vue'
import { getWarehouse, getSlots, getHeatmap, getOrders } from '../api'

export const useWarehouseStore = defineStore('warehouse', () => {
  const config = ref(null)
  const slots = ref([])
  const heatmap = ref([])
  const orders = ref([])

  async function fetchConfig() {
    const { data } = await getWarehouse()
    config.value = data
  }

  async function fetchSlots() {
    const { data } = await getSlots()
    slots.value = data
  }

  async function fetchHeatmap() {
    const { data } = await getHeatmap()
    heatmap.value = data
  }

  async function fetchOrders() {
    const { data } = await getOrders(100)
    orders.value = data
  }

  return { config, slots, heatmap, orders, fetchConfig, fetchSlots, fetchHeatmap, fetchOrders }
})
