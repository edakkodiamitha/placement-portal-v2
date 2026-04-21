<template>
  <nav class="navbar navbar-expand-lg navbar-dark bg-primary fixed-top">
    <div class="container">
      <router-link class="navbar-brand" to="/">
        <i class="bi bi-briefcase-fill me-2"></i>
        Placement Portal
      </router-link>
      
      <button class="navbar-toggler" type="button" data-bs-toggle="collapse" data-bs-target="#navbarNav">
        <span class="navbar-toggler-icon"></span>
      </button>
      
      <div class="collapse navbar-collapse" id="navbarNav">
        <!-- Admin Navigation -->
        <ul class="navbar-nav me-auto" v-if="authStore.user?.role === 'admin'">
          <li class="nav-item">
            <router-link class="nav-link" :to="{ name: 'admin-dashboard' }">
              <i class="bi bi-speedometer2 me-1"></i> Dashboard
            </router-link>
          </li>
          <li class="nav-item">
            <router-link class="nav-link" :to="{ name: 'admin-companies' }">
              <i class="bi bi-building me-1"></i> Companies
            </router-link>
          </li>
          <li class="nav-item">
            <router-link class="nav-link" :to="{ name: 'admin-students' }">
              <i class="bi bi-people me-1"></i> Students
            </router-link>
          </li>
          <li class="nav-item">
            <router-link class="nav-link" :to="{ name: 'admin-drives' }">
              <i class="bi bi-megaphone me-1"></i> Drives
            </router-link>
          </li>
          <li class="nav-item">
            <router-link class="nav-link" :to="{ name: 'admin-applications' }">
              <i class="bi bi-file-earmark-text me-1"></i> Applications
            </router-link>
          </li>
        </ul>
        
        <!-- Company Navigation -->
        <ul class="navbar-nav me-auto" v-else-if="authStore.user?.role === 'company'">
          <li class="nav-item">
            <router-link class="nav-link" :to="{ name: 'company-dashboard' }">
              <i class="bi bi-speedometer2 me-1"></i> Dashboard
            </router-link>
          </li>
          <li class="nav-item">
            <router-link class="nav-link" :to="{ name: 'company-drives' }">
              <i class="bi bi-megaphone me-1"></i> My Drives
            </router-link>
          </li>
          <li class="nav-item">
            <router-link class="nav-link" :to="{ name: 'company-create-drive' }">
              <i class="bi bi-plus-circle me-1"></i> Create Drive
            </router-link>
          </li>
          <li class="nav-item">
            <router-link class="nav-link" :to="{ name: 'company-applications' }">
              <i class="bi bi-file-earmark-text me-1"></i> Applications
            </router-link>
          </li>
        </ul>
        
        <!-- Student Navigation -->
        <ul class="navbar-nav me-auto" v-else-if="authStore.user?.role === 'student'">
          <li class="nav-item">
            <router-link class="nav-link" :to="{ name: 'student-dashboard' }">
              <i class="bi bi-speedometer2 me-1"></i> Dashboard
            </router-link>
          </li>
          <li class="nav-item">
            <router-link class="nav-link" :to="{ name: 'student-drives' }">
              <i class="bi bi-search me-1"></i> Browse Drives
            </router-link>
          </li>
          <li class="nav-item">
            <router-link class="nav-link" :to="{ name: 'student-applications' }">
              <i class="bi bi-file-earmark-text me-1"></i> My Applications
            </router-link>
          </li>
          <li class="nav-item">
            <router-link class="nav-link" :to="{ name: 'student-history' }">
              <i class="bi bi-clock-history me-1"></i> History
            </router-link>
          </li>
        </ul>
        
        <!-- User Menu -->
        <ul class="navbar-nav">
          <li class="nav-item dropdown" :class="{ show: dropdownOpen }">
            <a 
              class="nav-link dropdown-toggle" 
              href="#" 
              @click.prevent="toggleDropdown"
            >
              <i class="bi bi-person-circle me-1"></i>
              {{ authStore.user?.username || 'User' }}
            </a>
            <ul class="dropdown-menu dropdown-menu-end" :class="{ show: dropdownOpen }">
              <li v-if="authStore.user?.role !== 'admin'">
                <router-link 
                  class="dropdown-item" 
                  :to="{ name: `${authStore.user?.role}-profile` }"
                  @click="dropdownOpen = false"
                >
                  <i class="bi bi-person me-2"></i> Profile
                </router-link>
              </li>
              <li v-if="authStore.user?.role !== 'admin'"><hr class="dropdown-divider"></li>
              <li>
                <a class="dropdown-item text-danger" href="#" @click.prevent="handleLogout">
                  <i class="bi bi-box-arrow-right me-2"></i> Logout
                </a>
              </li>
            </ul>
          </li>
        </ul>
      </div>
    </div>
  </nav>
</template>

<script setup>
import { ref, onMounted, onUnmounted } from 'vue'
import { useAuthStore } from '@/stores/auth'

const authStore = useAuthStore()
const dropdownOpen = ref(false)

function toggleDropdown() {
  dropdownOpen.value = !dropdownOpen.value
}

function handleLogout() {
  dropdownOpen.value = false
  authStore.logout()
}

function closeDropdown(e) {
  if (!e.target.closest('.dropdown')) {
    dropdownOpen.value = false
  }
}

onMounted(() => {
  document.addEventListener('click', closeDropdown)
})

onUnmounted(() => {
  document.removeEventListener('click', closeDropdown)
})
</script>

<style scoped>
.navbar {
  box-shadow: 0 2px 4px rgba(0, 0, 0, 0.1);
}

.nav-link.router-link-active {
  font-weight: 600;
  background: rgba(255, 255, 255, 0.1);
  border-radius: 4px;
}

.dropdown-menu.show {
  display: block;
}
</style>
