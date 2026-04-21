<template>
  <div class="register-page min-vh-100 d-flex align-items-center py-5">
    <div class="container">
      <div class="row justify-content-center">
        <div class="col-md-8 col-lg-6">
          <div class="card shadow">
            <div class="card-body p-5">
              <div class="text-center mb-4">
                <i class="bi bi-person-plus-fill text-primary display-4"></i>
                <h2 class="mt-3">Student Registration</h2>
                <p class="text-muted">Create your account to start applying</p>
              </div>
              
              <div v-if="error" class="alert alert-danger">{{ error }}</div>
              <div v-if="success" class="alert alert-success">
                Registration successful! <router-link to="/login">Login now</router-link>
              </div>
              
              <form @submit.prevent="handleRegister" v-if="!success">
                <div class="row">
                  <div class="col-md-6 mb-3">
                    <label class="form-label">Full Name *</label>
                    <input type="text" class="form-control" v-model="form.name" required>
                  </div>
                  <div class="col-md-6 mb-3">
                    <label class="form-label">Roll Number *</label>
                    <input type="text" class="form-control" v-model="form.roll_number" required>
                  </div>
                </div>
                
                <div class="row">
                  <div class="col-md-6 mb-3">
                    <label class="form-label">Email *</label>
                    <input type="email" class="form-control" v-model="form.email" required>
                  </div>
                  <div class="col-md-6 mb-3">
                    <label class="form-label">Username *</label>
                    <input type="text" class="form-control" v-model="form.username" required>
                  </div>
                </div>
                
                <div class="row">
                  <div class="col-md-6 mb-3">
                    <label class="form-label">Password *</label>
                    <input type="password" class="form-control" v-model="form.password" required minlength="6">
                  </div>
                  <div class="col-md-6 mb-3">
                    <label class="form-label">Phone</label>
                    <input type="tel" class="form-control" v-model="form.phone">
                  </div>
                </div>
                
                <div class="row">
                  <div class="col-md-4 mb-3">
                    <label class="form-label">Branch</label>
                    <select class="form-select" v-model="form.branch">
                      <option value="">Select Branch</option>
                      <option value="Computer Science">Computer Science</option>
                      <option value="Information Technology">Information Technology</option>
                      <option value="Electronics">Electronics</option>
                      <option value="Mechanical">Mechanical</option>
                      <option value="Civil">Civil</option>
                      <option value="Other">Other</option>
                    </select>
                  </div>
                  <div class="col-md-4 mb-3">
                    <label class="form-label">CGPA</label>
                    <input type="number" step="0.01" min="0" max="10" class="form-control" v-model="form.cgpa">
                  </div>
                  <div class="col-md-4 mb-3">
                    <label class="form-label">Graduation Year</label>
                    <input type="number" min="2024" max="2030" class="form-control" v-model="form.graduation_year">
                  </div>
                </div>
                
                <button type="submit" class="btn btn-primary w-100 py-2" :disabled="loading">
                  <span v-if="loading" class="spinner-border spinner-border-sm me-2"></span>
                  {{ loading ? 'Registering...' : 'Register' }}
                </button>
              </form>
              
              <div class="text-center mt-4">
                Already have an account? <router-link to="/login">Login</router-link>
              </div>
            </div>
          </div>
        </div>
      </div>
    </div>
  </div>
</template>

<script setup>
import { ref, reactive } from 'vue'
import { useAuthStore } from '@/stores/auth'

const authStore = useAuthStore()
const loading = ref(false)
const error = ref('')
const success = ref(false)

const form = reactive({
  name: '',
  roll_number: '',
  email: '',
  username: '',
  password: '',
  phone: '',
  branch: '',
  cgpa: null,
  graduation_year: null
})

async function handleRegister() {
  loading.value = true
  error.value = ''
  
  const result = await authStore.registerStudent(form)
  
  if (result) {
    success.value = true
  } else {
    error.value = authStore.error
  }
  
  loading.value = false
}
</script>

<style scoped>
.register-page {
  background: linear-gradient(135deg, #667eea 0%, #764ba2 100%);
}
</style>
