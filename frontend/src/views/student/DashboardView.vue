<template>
  <div class="container py-4">
    <h1 class="mb-4"><i class="bi bi-speedometer2 me-2"></i> Student Dashboard</h1>
    
    <!-- Stats -->
    <div class="row mb-4">
      <div class="col-md-2 col-6 mb-3">
        <div class="card bg-primary text-white h-100">
          <div class="card-body text-center">
            <h6>Applications</h6>
            <h2>{{ stats.total_applications || 0 }}</h2>
          </div>
        </div>
      </div>
      <div class="col-md-2 col-6 mb-3">
        <div class="card bg-info text-white h-100">
          <div class="card-body text-center">
            <h6>Pending</h6>
            <h2>{{ stats.pending || 0 }}</h2>
          </div>
        </div>
      </div>
      <div class="col-md-2 col-6 mb-3">
        <div class="card bg-warning text-dark h-100">
          <div class="card-body text-center">
            <h6>Shortlisted</h6>
            <h2>{{ stats.shortlisted || 0 }}</h2>
          </div>
        </div>
      </div>
      <div class="col-md-2 col-6 mb-3">
        <div class="card bg-success text-white h-100">
          <div class="card-body text-center">
            <h6>Selected</h6>
            <h2>{{ stats.selected || 0 }}</h2>
          </div>
        </div>
      </div>
      <div class="col-md-2 col-6 mb-3">
        <div class="card bg-secondary text-white h-100">
          <div class="card-body text-center">
            <h6>Open Drives</h6>
            <h2>{{ stats.open_drives || 0 }}</h2>
          </div>
        </div>
      </div>
      <div class="col-md-2 col-6 mb-3">
        <div class="card bg-dark text-white h-100">
          <div class="card-body text-center">
            <h6>Eligible</h6>
            <h2>{{ stats.eligible_drives || 0 }}</h2>
          </div>
        </div>
      </div>
    </div>
    
    <!-- Profile Summary -->
    <div class="row mb-4">
      <div class="col-md-6 mb-3">
        <div class="card h-100">
          <div class="card-header bg-white">
            <h5 class="mb-0"><i class="bi bi-person me-2"></i> Profile Summary</h5>
          </div>
          <div class="card-body">
            <div v-if="profile">
              <p><strong>Name:</strong> {{ profile.name }}</p>
              <p><strong>Roll No:</strong> {{ profile.roll_number }}</p>
              <p><strong>Branch:</strong> {{ profile.branch }}</p>
              <p><strong>CGPA:</strong> {{ profile.cgpa }}</p>
              <p><strong>Graduation Year:</strong> {{ profile.graduation_year }}</p>
              <p>
                <strong>Resume:</strong>
                <span v-if="profile.resume_path" class="text-success">
                  <i class="bi bi-check-circle me-1"></i> Uploaded
                </span>
                <span v-else class="text-danger">
                  <i class="bi bi-x-circle me-1"></i> Not uploaded
                </span>
              </p>
            </div>
            <router-link to="/student/profile" class="btn btn-outline-primary mt-2">
              <i class="bi bi-pencil me-2"></i> Edit Profile
            </router-link>
          </div>
        </div>
      </div>
      
      <div class="col-md-6 mb-3">
        <div class="card h-100">
          <div class="card-header bg-white">
            <h5 class="mb-0"><i class="bi bi-lightning me-2"></i> Quick Actions</h5>
          </div>
          <div class="card-body">
            <div class="d-grid gap-2">
              <router-link to="/student/drives" class="btn btn-primary">
                <i class="bi bi-search me-2"></i> Browse Placement Drives
              </router-link>
              <router-link to="/student/applications" class="btn btn-outline-primary">
                <i class="bi bi-file-earmark-text me-2"></i> My Applications
              </router-link>
              <router-link to="/student/history" class="btn btn-outline-secondary">
                <i class="bi bi-clock-history me-2"></i> Placement History
              </router-link>
              <button @click="exportApplications" class="btn btn-outline-info" :disabled="exporting">
                <i class="bi bi-download me-2"></i>
                {{ exporting ? 'Exporting...' : 'Export Applications (CSV)' }}
              </button>
            </div>
          </div>
        </div>
      </div>
    </div>
    
    <!-- Recent Applications -->
    <div class="card">
      <div class="card-header bg-white d-flex justify-content-between align-items-center">
        <h5 class="mb-0"><i class="bi bi-clock-history me-2"></i> Recent Applications</h5>
        <router-link to="/student/applications" class="btn btn-sm btn-outline-primary">View All</router-link>
      </div>
      <div class="table-responsive">
        <table class="table table-hover mb-0">
          <thead class="table-light">
            <tr>
              <th>Company</th>
              <th>Position</th>
              <th>Applied</th>
              <th>Status</th>
            </tr>
          </thead>
          <tbody>
            <tr v-for="app in recentApplications" :key="app.id">
              <td>{{ app.drive?.company?.company_name }}</td>
              <td>{{ app.drive?.job_title }}</td>
              <td>{{ formatDate(app.application_date) }}</td>
              <td>
                <span :class="`badge bg-${getStatusColor(app.status)}`">
                  {{ app.status }}
                </span>
              </td>
            </tr>
            <tr v-if="!recentApplications.length">
              <td colspan="4" class="text-muted text-center py-4">
                No applications yet. <router-link to="/student/drives">Browse drives</router-link> to get started!
              </td>
            </tr>
          </tbody>
        </table>
      </div>
    </div>
  </div>
</template>

<script setup>
import { ref, onMounted } from 'vue'
import api from '@/services/api'
import { useToastStore } from '@/stores/toast'

const toast = useToastStore()
const stats = ref({})
const profile = ref(null)
const recentApplications = ref([])
const exporting = ref(false)

async function loadDashboard() {
  try {
    const response = await api.get('/student/dashboard')
    stats.value = response.data.stats
    profile.value = response.data.profile
    recentApplications.value = response.data.recent_applications
  } catch (error) {
    toast.error('Failed to load dashboard')
  }
}

async function exportApplications() {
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
  return new Date(date).toLocaleDateString('en-IN', { day: 'numeric', month: 'short', year: 'numeric' })
}

function getStatusColor(status) {
  return { applied: 'primary', shortlisted: 'warning', selected: 'success', rejected: 'danger' }[status] || 'secondary'
}

onMounted(loadDashboard)
</script>
