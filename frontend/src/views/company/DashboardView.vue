<template>
  <div class="container py-4">
    <h1 class="mb-4"><i class="bi bi-speedometer2 me-2"></i> Company Dashboard</h1>
    
    <!-- Stats -->
    <div class="row mb-4">
      <div class="col-md-3 mb-3">
        <div class="card bg-primary text-white">
          <div class="card-body">
            <h6>Total Drives</h6>
            <h2>{{ stats.total_drives || 0 }}</h2>
          </div>
        </div>
      </div>
      <div class="col-md-3 mb-3">
        <div class="card bg-success text-white">
          <div class="card-body">
            <h6>Approved Drives</h6>
            <h2>{{ stats.approved_drives || 0 }}</h2>
          </div>
        </div>
      </div>
      <div class="col-md-3 mb-3">
        <div class="card bg-warning text-dark">
          <div class="card-body">
            <h6>Pending Applications</h6>
            <h2>{{ stats.pending_applications || 0 }}</h2>
          </div>
        </div>
      </div>
      <div class="col-md-3 mb-3">
        <div class="card bg-info text-white">
          <div class="card-body">
            <h6>Selected Candidates</h6>
            <h2>{{ stats.selected_candidates || 0 }}</h2>
          </div>
        </div>
      </div>
    </div>
    
    <!-- Quick Actions -->
    <div class="card mb-4">
      <div class="card-body">
        <h5>Quick Actions</h5>
        <div class="row">
          <div class="col-md-4 mb-2">
            <router-link to="/company/drives/create" class="btn btn-primary w-100">
              <i class="bi bi-plus-circle me-2"></i> Create New Drive
            </router-link>
          </div>
          <div class="col-md-4 mb-2">
            <router-link to="/company/drives" class="btn btn-outline-primary w-100">
              <i class="bi bi-megaphone me-2"></i> View All Drives
            </router-link>
          </div>
          <div class="col-md-4 mb-2">
            <router-link to="/company/applications" class="btn btn-outline-info w-100">
              <i class="bi bi-file-earmark-text me-2"></i> View Applications
            </router-link>
          </div>
        </div>
      </div>
    </div>
    
    <!-- Recent Applications -->
    <div class="card">
      <div class="card-header bg-white">
        <h5 class="mb-0">Recent Applications</h5>
      </div>
      <div class="list-group list-group-flush">
        <div v-for="app in recentApplications" :key="app.id" class="list-group-item">
          <div class="d-flex justify-content-between align-items-center">
            <div>
              <strong>{{ app.student?.name }}</strong> applied for <strong>{{ app.drive?.job_title }}</strong>
              <br><small class="text-muted">{{ app.student?.branch }} | CGPA: {{ app.student?.cgpa }}</small>
            </div>
            <span :class="`badge bg-${getStatusColor(app.status)}`">{{ app.status }}</span>
          </div>
        </div>
        <div v-if="!recentApplications.length" class="list-group-item text-muted">
          No recent applications
        </div>
      </div>
    </div>
  </div>
</template>

<script setup>
import { ref, onMounted } from 'vue'
import api from '@/services/api'

const stats = ref({})
const recentApplications = ref([])

async function loadDashboard() {
  try {
    const response = await api.get('/company/dashboard')
    stats.value = response.data.stats
    recentApplications.value = response.data.recent_applications
  } catch (error) {
    console.error('Failed to load dashboard')
  }
}

function getStatusColor(status) {
  return { applied: 'primary', shortlisted: 'warning', selected: 'success', rejected: 'danger' }[status] || 'secondary'
}

onMounted(loadDashboard)
</script>
