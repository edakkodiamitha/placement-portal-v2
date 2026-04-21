<template>
  <div class="container py-4">
    <h1 class="mb-4"><i class="bi bi-plus-circle me-2"></i> Create Placement Drive</h1>
    
    <div class="card">
      <div class="card-body">
        <form @submit.prevent="createDrive">
          <div class="row">
            <div class="col-md-6 mb-3">
              <label class="form-label">Job Title *</label>
              <input type="text" class="form-control" v-model="form.job_title" required>
            </div>
            <div class="col-md-6 mb-3">
              <label class="form-label">Job Type</label>
              <select class="form-select" v-model="form.job_type">
                <option value="Full-time">Full-time</option>
                <option value="Internship">Internship</option>
                <option value="Part-time">Part-time</option>
              </select>
            </div>
          </div>
          
          <div class="mb-3">
            <label class="form-label">Job Description *</label>
            <textarea class="form-control" v-model="form.job_description" rows="4" required></textarea>
          </div>
          
          <div class="mb-3">
            <label class="form-label">Eligibility Criteria</label>
            <textarea class="form-control" v-model="form.eligibility_criteria" rows="2"></textarea>
          </div>
          
          <div class="row">
            <div class="col-md-6 mb-3">
              <label class="form-label">Eligible Branches</label>
              <input type="text" class="form-control" v-model="form.eligible_branches" placeholder="e.g., Computer Science, IT, Electronics">
            </div>
            <div class="col-md-3 mb-3">
              <label class="form-label">Min CGPA</label>
              <input type="number" step="0.1" min="0" max="10" class="form-control" v-model="form.min_cgpa">
            </div>
            <div class="col-md-3 mb-3">
              <label class="form-label">Graduation Year</label>
              <input type="number" min="2024" max="2030" class="form-control" v-model="form.graduation_year">
            </div>
          </div>
          
          <div class="row">
            <div class="col-md-4 mb-3">
              <label class="form-label">Package</label>
              <input type="text" class="form-control" v-model="form.package" placeholder="e.g., 6-8 LPA">
            </div>
            <div class="col-md-4 mb-3">
              <label class="form-label">Location</label>
              <input type="text" class="form-control" v-model="form.location">
            </div>
            <div class="col-md-4 mb-3">
              <label class="form-label">Application Deadline *</label>
              <input type="datetime-local" class="form-control" v-model="form.application_deadline" required>
            </div>
          </div>
          
          <div class="mb-4">
            <label class="form-label">Drive Date (optional)</label>
            <input type="datetime-local" class="form-control" v-model="form.drive_date">
          </div>
          
          <div class="alert alert-info">
            <i class="bi bi-info-circle me-2"></i>
            Your drive will be submitted for admin approval. You'll be notified once it's approved.
          </div>
          
          <button type="submit" class="btn btn-primary" :disabled="loading">
            <span v-if="loading" class="spinner-border spinner-border-sm me-2"></span>
            {{ loading ? 'Creating...' : 'Create Drive' }}
          </button>
          <router-link to="/company/drives" class="btn btn-outline-secondary ms-2">Cancel</router-link>
        </form>
      </div>
    </div>
  </div>
</template>

<script setup>
import { ref, reactive } from 'vue'
import { useRouter } from 'vue-router'
import api from '@/services/api'
import { useToastStore } from '@/stores/toast'

const router = useRouter()
const toast = useToastStore()
const loading = ref(false)

const form = reactive({
  job_title: '',
  job_type: 'Full-time',
  job_description: '',
  eligibility_criteria: '',
  eligible_branches: '',
  min_cgpa: 0,
  graduation_year: null,
  package: '',
  location: '',
  application_deadline: '',
  drive_date: ''
})

async function createDrive() {
  loading.value = true
  try {
    await api.post('/company/drives', form)
    toast.success('Drive created! Awaiting admin approval.')
    router.push('/company/drives')
  } catch (error) {
    toast.error(error.response?.data?.error || 'Failed to create drive')
  } finally {
    loading.value = false
  }
}
</script>
