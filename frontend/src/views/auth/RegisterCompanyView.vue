<template>
  <div class="register-page min-vh-100 d-flex align-items-center py-5">
    <div class="container">
      <div class="row justify-content-center">
        <div class="col-md-8 col-lg-6">
          <div class="card shadow">
            <div class="card-body p-5">
              <div class="text-center mb-4">
                <i class="bi bi-building-fill text-success display-4"></i>
                <h2 class="mt-3">Company Registration</h2>
                <p class="text-muted">Register to post placement drives</p>
              </div>
              
              <div v-if="error" class="alert alert-danger">{{ error }}</div>
              <div v-if="success" class="alert alert-success">
                Registration successful! Your account is pending admin approval. 
                You will be notified once approved.
              </div>
              
              <form @submit.prevent="handleRegister" v-if="!success">
                <div class="row">
                  <div class="col-md-6 mb-3">
                    <label class="form-label">Company Name *</label>
                    <input type="text" class="form-control" v-model="form.company_name" required>
                  </div>
                  <div class="col-md-6 mb-3">
                    <label class="form-label">Username *</label>
                    <input type="text" class="form-control" v-model="form.username" required>
                  </div>
                </div>
                
                <div class="row">
                  <div class="col-md-6 mb-3">
                    <label class="form-label">Email *</label>
                    <input type="email" class="form-control" v-model="form.email" required>
                  </div>
                  <div class="col-md-6 mb-3">
                    <label class="form-label">Password *</label>
                    <input type="password" class="form-control" v-model="form.password" required minlength="6">
                  </div>
                </div>
                
                <div class="row">
                  <div class="col-md-6 mb-3">
                    <label class="form-label">HR Contact Name</label>
                    <input type="text" class="form-control" v-model="form.hr_name">
                  </div>
                  <div class="col-md-6 mb-3">
                    <label class="form-label">HR Email</label>
                    <input type="email" class="form-control" v-model="form.hr_email">
                  </div>
                </div>
                
                <div class="row">
                  <div class="col-md-6 mb-3">
                    <label class="form-label">HR Phone</label>
                    <input type="tel" class="form-control" v-model="form.hr_phone">
                  </div>
                  <div class="col-md-6 mb-3">
                    <label class="form-label">Website</label>
                    <input type="url" class="form-control" v-model="form.website" placeholder="https://">
                  </div>
                </div>
                
                <div class="mb-3">
                  <label class="form-label">Industry</label>
                  <select class="form-select" v-model="form.industry">
                    <option value="">Select Industry</option>
                    <option value="IT/Software">IT/Software</option>
                    <option value="Finance">Finance/Banking</option>
                    <option value="Consulting">Consulting</option>
                    <option value="Manufacturing">Manufacturing</option>
                    <option value="Healthcare">Healthcare</option>
                    <option value="E-commerce">E-commerce</option>
                    <option value="Other">Other</option>
                  </select>
                </div>
                
                <div class="mb-3">
                  <label class="form-label">Company Description</label>
                  <textarea class="form-control" v-model="form.description" rows="3"></textarea>
                </div>
                
                <button type="submit" class="btn btn-success w-100 py-2" :disabled="loading">
                  <span v-if="loading" class="spinner-border spinner-border-sm me-2"></span>
                  {{ loading ? 'Registering...' : 'Register Company' }}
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
  company_name: '',
  username: '',
  email: '',
  password: '',
  hr_name: '',
  hr_email: '',
  hr_phone: '',
  website: '',
  industry: '',
  description: ''
})

async function handleRegister() {
  loading.value = true
  error.value = ''
  
  const result = await authStore.registerCompany(form)
  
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
  background: linear-gradient(135deg, #11998e 0%, #38ef7d 100%);
}
</style>
