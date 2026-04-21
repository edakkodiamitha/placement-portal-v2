<template>
  <div class="container py-4">
    <h1 class="mb-4"><i class="bi bi-building me-2"></i> Company Profile</h1>
    
    <div class="card">
      <div class="card-body">
        <form @submit.prevent="updateProfile">
          <div class="row">
            <div class="col-md-6 mb-3">
              <label class="form-label">Company Name</label>
              <input type="text" class="form-control" v-model="form.company_name" required>
            </div>
            <div class="col-md-6 mb-3">
              <label class="form-label">Industry</label>
              <select class="form-select" v-model="form.industry">
                <option value="IT/Software">IT/Software</option>
                <option value="Finance">Finance/Banking</option>
                <option value="Consulting">Consulting</option>
                <option value="Manufacturing">Manufacturing</option>
                <option value="Other">Other</option>
              </select>
            </div>
          </div>
          
          <div class="mb-3">
            <label class="form-label">Description</label>
            <textarea class="form-control" v-model="form.description" rows="3"></textarea>
          </div>
          
          <div class="row">
            <div class="col-md-6 mb-3">
              <label class="form-label">Website</label>
              <input type="url" class="form-control" v-model="form.website">
            </div>
            <div class="col-md-6 mb-3">
              <label class="form-label">Logo URL</label>
              <input type="url" class="form-control" v-model="form.logo_url">
            </div>
          </div>
          
          <h5 class="mt-4 mb-3">HR Contact</h5>
          <div class="row">
            <div class="col-md-4 mb-3">
              <label class="form-label">HR Name</label>
              <input type="text" class="form-control" v-model="form.hr_name">
            </div>
            <div class="col-md-4 mb-3">
              <label class="form-label">HR Email</label>
              <input type="email" class="form-control" v-model="form.hr_email">
            </div>
            <div class="col-md-4 mb-3">
              <label class="form-label">HR Phone</label>
              <input type="tel" class="form-control" v-model="form.hr_phone">
            </div>
          </div>
          
          <div class="row">
            <div class="col-md-8 mb-3">
              <label class="form-label">Address</label>
              <input type="text" class="form-control" v-model="form.address">
            </div>
            <div class="col-md-4 mb-3">
              <label class="form-label">City</label>
              <input type="text" class="form-control" v-model="form.city">
            </div>
          </div>
          
          <button type="submit" class="btn btn-primary" :disabled="loading">
            <span v-if="loading" class="spinner-border spinner-border-sm me-2"></span>
            {{ loading ? 'Saving...' : 'Save Changes' }}
          </button>
        </form>
      </div>
    </div>
  </div>
</template>

<script setup>
import { ref, reactive, onMounted } from 'vue'
import api from '@/services/api'
import { useToastStore } from '@/stores/toast'

const toast = useToastStore()
const loading = ref(false)
const form = reactive({
  company_name: '',
  industry: '',
  description: '',
  website: '',
  logo_url: '',
  hr_name: '',
  hr_email: '',
  hr_phone: '',
  address: '',
  city: ''
})

async function loadProfile() {
  try {
    const response = await api.get('/company/profile')
    const profile = response.data.profile?.profile || {}
    Object.assign(form, profile)
  } catch (error) {
    toast.error('Failed to load profile')
  }
}

async function updateProfile() {
  loading.value = true
  try {
    await api.put('/company/profile', form)
    toast.success('Profile updated')
  } catch (error) {
    toast.error('Failed to update profile')
  } finally {
    loading.value = false
  }
}

onMounted(loadProfile)
</script>
