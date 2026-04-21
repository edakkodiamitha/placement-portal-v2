<template>
  <div class="container py-4">
    <div class="d-flex justify-content-between align-items-center mb-4">
      <h1><i class="bi bi-megaphone me-2"></i> My Drives</h1>
      <router-link to="/company/drives/create" class="btn btn-primary">
        <i class="bi bi-plus-circle me-2"></i> Create Drive
      </router-link>
    </div>
    
    <div v-if="loading" class="text-center py-5">
      <div class="spinner-border text-primary"></div>
    </div>
    
    <div v-else class="row">
      <div v-for="drive in drives" :key="drive.id" class="col-md-6 mb-4">
        <div class="card h-100">
          <div class="card-header bg-white d-flex justify-content-between align-items-center">
            <h5 class="mb-0">{{ drive.job_title }}</h5>
            <span :class="`badge bg-${getStatusColor(drive.status)}`">{{ drive.status }}</span>
          </div>
          <div class="card-body">
            <p class="text-muted small">{{ drive.job_description?.substring(0, 150) }}...</p>
            <div class="row">
              <div class="col-6">
                <small class="text-muted">Package:</small>
                <br><strong>{{ drive.package || '-' }}</strong>
              </div>
              <div class="col-6">
                <small class="text-muted">Location:</small>
                <br><strong>{{ drive.location || '-' }}</strong>
              </div>
            </div>
            <hr>
            <div class="row">
              <div class="col-6">
                <small class="text-muted">Applications:</small>
                <br><strong>{{ drive.applications_count }}</strong>
              </div>
              <div class="col-6">
                <small class="text-muted">Deadline:</small>
                <br><strong>{{ formatDate(drive.application_deadline) }}</strong>
              </div>
            </div>
          </div>
          <div class="card-footer bg-white">
            <router-link :to="`/company/applications?drive_id=${drive.id}`" class="btn btn-outline-primary btn-sm me-2">
              <i class="bi bi-eye me-1"></i> View Applications
            </router-link>
            <button v-if="drive.status === 'approved'" class="btn btn-outline-danger btn-sm" @click="closeDrive(drive.id)">
              <i class="bi bi-x-circle me-1"></i> Close
            </button>
          </div>
        </div>
      </div>
      
      <div v-if="!drives.length" class="col-12 text-center py-5 text-muted">
        <i class="bi bi-megaphone display-1"></i>
        <p class="mt-3">No drives yet. Create your first placement drive!</p>
        <router-link to="/company/drives/create" class="btn btn-primary">Create Drive</router-link>
      </div>
    </div>
  </div>
</template>

<script setup>
import { ref, onMounted } from 'vue'
import api from '@/services/api'
import { useToastStore } from '@/stores/toast'

const toast = useToastStore()
const drives = ref([])
const loading = ref(true)

async function loadDrives() {
  try {
    const response = await api.get('/company/drives')
    drives.value = response.data.drives
  } catch (error) {
    toast.error('Failed to load drives')
  } finally {
    loading.value = false
  }
}

async function closeDrive(id) {
  if (!confirm('Close this drive? Students will no longer be able to apply.')) return
  try {
    await api.post(`/company/drives/${id}/close`)
    toast.success('Drive closed')
    loadDrives()
  } catch (error) {
    toast.error('Failed to close drive')
  }
}

function formatDate(dateStr) {
  return dateStr ? new Date(dateStr).toLocaleDateString('en-IN', { day: 'numeric', month: 'short', year: 'numeric' }) : '-'
}

function getStatusColor(status) {
  return { pending: 'warning', approved: 'success', rejected: 'danger', closed: 'secondary' }[status] || 'secondary'
}

onMounted(loadDrives)
</script>
