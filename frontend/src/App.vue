<template>
  <div id="app">
    <Navbar v-if="authStore.isAuthenticated" />
    <main class="main-content">
      <router-view />
    </main>
    <Toast />
  </div>
</template>

<script setup>
import { onMounted } from 'vue'
import { useAuthStore } from '@/stores/auth'
import Navbar from '@/components/Navbar.vue'
import Toast from '@/components/Toast.vue'

const authStore = useAuthStore()

onMounted(() => {
  // Check for existing token
  authStore.checkAuth()
})
</script>

<style>
#app {
  min-height: 100vh;
  background-color: #f8f9fa;
}

.main-content {
  padding-top: 70px;
  min-height: calc(100vh - 70px);
}
</style>
