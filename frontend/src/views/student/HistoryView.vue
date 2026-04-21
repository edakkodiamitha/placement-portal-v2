<template>
  <div class="container py-4">
    <h1 class="mb-4"><i class="bi bi-clock-history me-2"></i> Placement History</h1>
    
    <!-- Summary Stats -->
    <div class="row mb-4">
      <div class="col-md-3 col-6 mb-3">
        <div class="card text-center">
          <div class="card-body">
            <h3 class="text-primary">{{ history.total || 0 }}</h3>
            <small class="text-muted">Total Applications</small>
          </div>
        </div>
      </div>
      <div class="col-md-3 col-6 mb-3">
        <div class="card text-center">
          <div class="card-body">
            <h3 class="text-success">{{ history.selected?.length || 0 }}</h3>
            <small class="text-muted">Selected</small>
          </div>
        </div>
      </div>
      <div class="col-md-3 col-6 mb-3">
        <div class="card text-center">
          <div class="card-body">
            <h3 class="text-warning">{{ history.shortlisted?.length || 0 }}</h3>
            <small class="text-muted">Shortlisted</small>
          </div>
        </div>
      </div>
      <div class="col-md-3 col-6 mb-3">
        <div class="card text-center">
          <div class="card-body">
            <h3 class="text-info">{{ history.pending?.length || 0 }}</h3>
            <small class="text-muted">Pending</small>
          </div>
        </div>
      </div>
    </div>
    
    <!-- Loading -->
    <div v-if="loading" class="text-center py-5">
      <div class="spinner-border text-primary" role="status">
        <span class="visually-hidden">Loading...</span>
      </div>
    </div>
    
    <div v-else>
      <!-- Selected (Offers) -->
      <div v-if="history.selected?.length" class="card mb-4 border-success">
        <div class="card-header bg-success text-white">
          <h5 class="mb-0"><i class="bi bi-trophy me-2"></i> Offers Received ({{ history.selected.length }})</h5>
        </div>
        <div class="list-group list-group-flush">
          <div v-for="app in history.selected" :key="app.id" class="list-group-item">
            <div class="d-flex justify-content-between align-items-start">
              <div>
                <h6 class="mb-1">{{ app.drive?.job_title }}</h6>
                <p class="mb-1 text-muted">{{ app.drive?.company?.company_name }}</p>
                <small>
                  <i class="bi bi-currency-rupee"></i> {{ app.drive?.package || '-' }} LPA
                  <span class="ms-3">
                    <i class="bi bi-calendar me-1"></i> Applied: {{ formatDate(app.application_date) }}
                  </span>
                </small>
              </div>
              <span class="badge bg-success"><i class="bi bi-check-circle me-1"></i> Selected</span>
            </div>
          </div>
        </div>
      </div>
      
      <!-- Shortlisted -->
      <div v-if="history.shortlisted?.length" class="card mb-4 border-warning">
        <div class="card-header bg-warning text-dark">
          <h5 class="mb-0"><i class="bi bi-bookmark-star me-2"></i> Shortlisted ({{ history.shortlisted.length }})</h5>
        </div>
        <div class="list-group list-group-flush">
          <div v-for="app in history.shortlisted" :key="app.id" class="list-group-item">
            <div class="d-flex justify-content-between align-items-start">
              <div>
                <h6 class="mb-1">{{ app.drive?.job_title }}</h6>
                <p class="mb-1 text-muted">{{ app.drive?.company?.company_name }}</p>
                <small>
                  <i class="bi bi-currency-rupee"></i> {{ app.drive?.package || '-' }} LPA
                  <span class="ms-3">
                    <i class="bi bi-calendar me-1"></i> Applied: {{ formatDate(app.application_date) }}
                  </span>
                </small>
              </div>
              <span class="badge bg-warning text-dark"><i class="bi bi-hourglass me-1"></i> Interview Stage</span>
            </div>
          </div>
        </div>
      </div>
      
      <!-- Pending -->
      <div v-if="history.pending?.length" class="card mb-4">
        <div class="card-header bg-info text-white">
          <h5 class="mb-0"><i class="bi bi-clock me-2"></i> Pending ({{ history.pending.length }})</h5>
        </div>
        <div class="list-group list-group-flush">
          <div v-for="app in history.pending" :key="app.id" class="list-group-item">
            <div class="d-flex justify-content-between align-items-start">
              <div>
                <h6 class="mb-1">{{ app.drive?.job_title }}</h6>
                <p class="mb-1 text-muted">{{ app.drive?.company?.company_name }}</p>
                <small>
                  <i class="bi bi-calendar me-1"></i> Applied: {{ formatDate(app.application_date) }}
                  <span class="ms-3">
                    <i class="bi bi-clock-history me-1"></i> Deadline: {{ formatDate(app.drive?.application_deadline) }}
                  </span>
                </small>
              </div>
              <span class="badge bg-info"><i class="bi bi-send me-1"></i> Applied</span>
            </div>
          </div>
        </div>
      </div>
      
      <!-- Rejected -->
      <div v-if="history.rejected?.length" class="card mb-4 border-danger">
        <div class="card-header bg-light">
          <h5 class="mb-0 text-danger">
            <i class="bi bi-x-circle me-2"></i> Not Selected ({{ history.rejected.length }})
            <button 
              class="btn btn-sm btn-link float-end" 
              type="button" 
              data-bs-toggle="collapse" 
              data-bs-target="#rejectedList"
            >
              {{ showRejected ? 'Hide' : 'Show' }}
            </button>
          </h5>
        </div>
        <div class="collapse" id="rejectedList">
          <div class="list-group list-group-flush">
            <div v-for="app in history.rejected" :key="app.id" class="list-group-item">
              <div class="d-flex justify-content-between align-items-start">
                <div>
                  <h6 class="mb-1">{{ app.drive?.job_title }}</h6>
                  <p class="mb-1 text-muted">{{ app.drive?.company?.company_name }}</p>
                  <small>
                    <i class="bi bi-calendar me-1"></i> Applied: {{ formatDate(app.application_date) }}
                  </small>
                </div>
                <span class="badge bg-secondary">Rejected</span>
              </div>
            </div>
          </div>
        </div>
      </div>
      
      <!-- Empty State -->
      <div v-if="!history.total" class="text-center py-5">
        <i class="bi bi-inbox display-1 text-muted"></i>
        <p class="text-muted mt-3">No placement history yet</p>
        <router-link to="/student/drives" class="btn btn-primary">
          <i class="bi bi-search me-2"></i> Browse Placement Drives
        </router-link>
      </div>
      
      <!-- Export Button -->
      <div v-if="history.total" class="text-center mt-4">
        <button @click="exportHistory" class="btn btn-outline-primary" :disabled="exporting">
          <i class="bi bi-download me-2"></i>
          {{ exporting ? 'Exporting...' : 'Export History as CSV' }}
        </button>
      </div>
    </div>
  </div>
</template>

<script setup>
import { ref, onMounted } from 'vue'
import api from '@/services/api'
import { useToastStore } from '@/stores/toast'

const toast = useToastStore()
const history = ref({
  total: 0,
  selected: [],
  shortlisted: [],
  pending: [],
  rejected: []
})
const loading = ref(true)
const exporting = ref(false)
const showRejected = ref(false)

async function loadHistory() {
  loading.value = true
  try {
    const response = await api.get('/student/history')
    history.value = response.data.history
  } catch (error) {
    toast.error('Failed to load placement history')
  } finally {
    loading.value = false
  }
}

async function exportHistory() {
  exporting.value = true
  try {
    const response = await api.post('/student/export-applications')
    toast.success(response.data.message)
  } catch (error) {
    toast.error('Failed to start export')
  } finally {
    exporting.value = false
  }
}

function formatDate(date) {
  if (!date) return '-'
  return new Date(date).toLocaleDateString('en-IN', { 
    day: 'numeric', 
    month: 'short', 
    year: 'numeric' 
  })
}

onMounted(loadHistory)
</script>
