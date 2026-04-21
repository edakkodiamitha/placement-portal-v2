<template>
  <div class="toast-container position-fixed top-0 end-0 p-3" style="z-index: 1100">
    <div 
      v-for="toast in toasts" 
      :key="toast.id"
      class="toast show"
      :class="`bg-${toast.type}`"
      role="alert"
    >
      <div class="toast-header">
        <i :class="`bi bi-${getIcon(toast.type)} me-2 text-${toast.type}`"></i>
        <strong class="me-auto">{{ toast.title || getTitle(toast.type) }}</strong>
        <button type="button" class="btn-close" @click="removeToast(toast.id)"></button>
      </div>
      <div class="toast-body" :class="{ 'text-white': ['success', 'danger', 'warning'].includes(toast.type) }">
        {{ toast.message }}
      </div>
    </div>
  </div>
</template>

<script setup>
import { useToastStore } from '@/stores/toast'
import { storeToRefs } from 'pinia'

const toastStore = useToastStore()
const { toasts } = storeToRefs(toastStore)
const { removeToast } = toastStore

function getIcon(type) {
  const icons = {
    success: 'check-circle-fill',
    danger: 'exclamation-circle-fill',
    warning: 'exclamation-triangle-fill',
    info: 'info-circle-fill'
  }
  return icons[type] || 'info-circle-fill'
}

function getTitle(type) {
  const titles = {
    success: 'Success',
    danger: 'Error',
    warning: 'Warning',
    info: 'Info'
  }
  return titles[type] || 'Notification'
}
</script>

<style scoped>
.toast {
  min-width: 300px;
}
</style>
