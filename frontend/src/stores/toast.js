import { defineStore } from 'pinia'
import { ref } from 'vue'

export const useToastStore = defineStore('toast', () => {
  const toasts = ref([])
  let nextId = 1
  
  function addToast(message, type = 'info', duration = 5000, title = null) {
    const id = nextId++
    
    toasts.value.push({
      id,
      message,
      type,
      title
    })
    
    // Auto remove after duration
    setTimeout(() => {
      removeToast(id)
    }, duration)
    
    return id
  }
  
  function removeToast(id) {
    const index = toasts.value.findIndex(t => t.id === id)
    if (index !== -1) {
      toasts.value.splice(index, 1)
    }
  }
  
  function success(message, title = null) {
    return addToast(message, 'success', 5000, title)
  }
  
  function error(message, title = null) {
    return addToast(message, 'danger', 7000, title)
  }
  
  function warning(message, title = null) {
    return addToast(message, 'warning', 5000, title)
  }
  
  function info(message, title = null) {
    return addToast(message, 'info', 5000, title)
  }
  
  return {
    toasts,
    addToast,
    removeToast,
    success,
    error,
    warning,
    info
  }
})
