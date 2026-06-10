import { defineStore } from 'pinia'
import { ref } from 'vue'

export const usePickingStore = defineStore('picking', () => {
  const path = ref(null)
  const waves = ref([])
  const currentWave = ref(null)

  function setPath(p) {
    path.value = p
  }

  function setWaves(w) {
    waves.value = w
  }

  function setCurrentWave(w) {
    currentWave.value = w
  }

  return { path, waves, currentWave, setPath, setWaves, setCurrentWave }
})
