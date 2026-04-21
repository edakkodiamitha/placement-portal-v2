<template>
  <div class="login-page min-vh-100 d-flex align-items-center py-5">
    <div class="container">
      <div class="row justify-content-center">
        <div class="col-md-6 col-lg-5">
          <div class="card shadow">
            <div class="card-body p-5">
              <div class="text-center mb-4">
                <i class="bi bi-briefcase-fill text-primary display-4"></i>
                <h2 class="mt-3">Welcome Back</h2>
                <p class="text-muted">Sign in to your account</p>
              </div>
              
              <div v-if="authStore.error" class="alert alert-danger">
                {{ authStore.error }}
              </div>
              
              <form @submit.prevent="handleLogin">
                <div class="mb-3">
                  <label for="email" class="form-label">Email address</label>
                  <div class="input-group">
                    <span class="input-group-text"><i class="bi bi-envelope"></i></span>
                    <input 
                      type="email" 
                      class="form-control" 
                      id="email" 
                      v-model="email"
                      placeholder="Enter your email"
                      required
                    >
                  </div>
                </div>
                
                <div class="mb-4">
                  <label for="password" class="form-label">Password</label>
                  <div class="input-group">
                    <span class="input-group-text"><i class="bi bi-lock"></i></span>
                    <input 
                      :type="showPassword ? 'text' : 'password'" 
                      class="form-control" 
                      id="password" 
                      v-model="password"
                      placeholder="Enter your password"
                      required
                    >
                    <button 
                      class="btn btn-outline-secondary" 
                      type="button"
                      @click="showPassword = !showPassword"
                    >
                      <i :class="`bi bi-eye${showPassword ? '-slash' : ''}`"></i>
                    </button>
                  </div>
                </div>
                
                <button 
                  type="submit" 
                  class="btn btn-primary w-100 py-2"
                  :disabled="authStore.loading"
                >
                  <span v-if="authStore.loading" class="spinner-border spinner-border-sm me-2"></span>
                  {{ authStore.loading ? 'Signing in...' : 'Sign In' }}
                </button>
              </form>
              
              <hr class="my-4">
              
              <div class="text-center">
                <p class="mb-2">Don't have an account?</p>
                <div class="d-flex gap-2 justify-content-center">
                  <router-link to="/register/student" class="btn btn-outline-primary">
                    <i class="bi bi-person-plus me-1"></i> Student
                  </router-link>
                  <router-link to="/register/company" class="btn btn-outline-success">
                    <i class="bi bi-building me-1"></i> Company
                  </router-link>
                </div>
              </div>
            </div>
          </div>
          
          <div class="text-center mt-4">
            <router-link to="/" class="text-muted">
              <i class="bi bi-arrow-left me-1"></i> Back to Home
            </router-link>
          </div>
        </div>
      </div>
    </div>
  </div>
</template>

<script setup>
import { ref } from 'vue'
import { useAuthStore } from '@/stores/auth'

const authStore = useAuthStore()
const email = ref('')
const password = ref('')
const showPassword = ref(false)

async function handleLogin() {
  await authStore.login(email.value, password.value)
}
</script>

<style scoped>
.login-page {
  background: linear-gradient(135deg, #667eea 0%, #764ba2 100%);
}

.card {
  border: none;
  border-radius: 15px;
}
</style>
