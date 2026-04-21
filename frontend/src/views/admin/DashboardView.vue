<template>
  <div class="container py-4">
    <h1 class="mb-4">
      <i class="bi bi-speedometer2 me-2"></i> Admin Dashboard
    </h1>
    
    <!-- Stats Cards -->
    <div class="row mb-4">
      <div class="col-md-3 mb-3">
        <div class="card bg-primary text-white h-100">
          <div class="card-body">
            <div class="d-flex justify-content-between">
              <div>
                <h6 class="card-subtitle mb-2 opacity-75">Total Students</h6>
                <h2 class="mb-0">{{ stats.total_students || 0 }}</h2>
              </div>
              <i class="bi bi-people-fill display-4 opacity-50"></i>
            </div>
          </div>
        </div>
      </div>
      <div class="col-md-3 mb-3">
        <div class="card bg-success text-white h-100">
          <div class="card-body">
            <div class="d-flex justify-content-between">
              <div>
                <h6 class="card-subtitle mb-2 opacity-75">Total Companies</h6>
                <h2 class="mb-0">{{ stats.total_companies || 0 }}</h2>
              </div>
              <i class="bi bi-building-fill display-4 opacity-50"></i>
            </div>
          </div>
          <div class="card-footer bg-transparent border-0">
            <small>{{ stats.pending_companies || 0 }} pending approval</small>
          </div>
        </div>
      </div>
      <div class="col-md-3 mb-3">
        <div class="card bg-warning text-dark h-100">
          <div class="card-body">
            <div class="d-flex justify-content-between">
              <div>
                <h6 class="card-subtitle mb-2 opacity-75">Placement Drives</h6>
                <h2 class="mb-0">{{ stats.total_drives || 0 }}</h2>
              </div>
              <i class="bi bi-megaphone-fill display-4 opacity-50"></i>
            </div>
          </div>
          <div class="card-footer bg-transparent border-0">
            <small>{{ stats.pending_drives || 0 }} pending approval</small>
          </div>
        </div>
      </div>
      <div class="col-md-3 mb-3">
        <div class="card bg-info text-white h-100">
          <div class="card-body">
            <div class="d-flex justify-content-between">
              <div>
                <h6 class="card-subtitle mb-2 opacity-75">Applications</h6>
                <h2 class="mb-0">{{ stats.total_applications || 0 }}</h2>
              </div>
              <i class="bi bi-file-earmark-text-fill display-4 opacity-50"></i>
            </div>
          </div>
          <div class="card-footer bg-transparent border-0">
            <small>{{ stats.selected_students || 0 }} selected</small>
          </div>
        </div>
      </div>
    </div>
    
    <!-- Recent Activities -->
    <div class="row">
      <div class="col-md-4 mb-4">
        <div class="card h-100">
          <div class="card-header bg-white">
            <h5 class="mb-0"><i class="bi bi-building me-2"></i> Recent Companies</h5>
          </div>
          <div class="list-group list-group-flush">
            <div v-for="company in recentCompanies" :key="company.id" class="list-group-item">
              <div class="d-flex justify-content-between align-items-center">
                <div>
                  <strong>{{ company.profile?.company_name || company.username }}</strong>
                  <br><small class="text-muted">{{ company.email }}</small>
                </div>
                <span :class="`badge bg-${company.is_approved ? 'success' : 'warning'}`">
                  {{ company.is_approved ? 'Approved' : 'Pending' }}
                </span>
              </div>
            </div>
            <div v-if="!recentCompanies.length" class="list-group-item text-muted">
              No recent companies
            </div>
          </div>
        </div>
      </div>
      
      <div class="col-md-4 mb-4">
        <div class="card h-100">
          <div class="card-header bg-white">
            <h5 class="mb-0"><i class="bi bi-people me-2"></i> Recent Students</h5>
          </div>
          <div class="list-group list-group-flush">
            <div v-for="student in recentStudents" :key="student.id" class="list-group-item">
              <div class="d-flex justify-content-between align-items-center">
                <div>
                  <strong>{{ student.profile?.name || student.username }}</strong>
                  <br><small class="text-muted">{{ student.profile?.branch }} | CGPA: {{ student.profile?.cgpa }}</small>
                </div>
              </div>
            </div>
            <div v-if="!recentStudents.length" class="list-group-item text-muted">
              No recent students
            </div>
          </div>
        </div>
      </div>
      
      <div class="col-md-4 mb-4">
        <div class="card h-100">
          <div class="card-header bg-white">
            <h5 class="mb-0"><i class="bi bi-megaphone me-2"></i> Recent Drives</h5>
          </div>
          <div class="list-group list-group-flush">
            <div v-for="drive in recentDrives" :key="drive.id" class="list-group-item">
              <div class="d-flex justify-content-between align-items-center">
                <div>
                  <strong>{{ drive.job_title }}</strong>
                  <br><small class="text-muted">{{ drive.company?.name }}</small>
                </div>
                <span :class="`badge bg-${getStatusColor(drive.status)}`">
                  {{ drive.status }}
                </span>
              </div>
            </div>
            <div v-if="!recentDrives.length" class="list-group-item text-muted">
              No recent drives
            </div>
          </div>
        </div>
      </div>
    </div>
    
    <!-- Quick Actions -->
    <div class="card">
      <div class="card-header bg-white">
        <h5 class="mb-0">Quick Actions</h5>
      </div>
      <div class="card-body">
        <div class="row">
          <div class="col-md-3 mb-2">
            <router-link to="/admin/companies?status=pending" class="btn btn-outline-warning w-100">
              <i class="bi bi-clock me-2"></i> Pending Companies ({{ stats.pending_companies }})
            </router-link>
          </div>
          <div class="col-md-3 mb-2">
            <router-link to="/admin/drives?status=pending" class="btn btn-outline-warning w-100">
              <i class="bi bi-clock me-2"></i> Pending Drives ({{ stats.pending_drives }})
            </router-link>
          </div>
          <div class="col-md-3 mb-2">
            <router-link to="/admin/students" class="btn btn-outline-primary w-100">
              <i class="bi bi-people me-2"></i> View All Students
            </router-link>
          </div>
          <div class="col-md-3 mb-2">
            <router-link to="/admin/applications" class="btn btn-outline-info w-100">
              <i class="bi bi-file-earmark-text me-2"></i> All Applications
            </router-link>
          </div>
        </div>
      </div>
    </div>
  </div>
</template>

<script setup>
import { ref, onMounted } from 'vue'
import api from '@/services/api'

const stats = ref({})
const recentCompanies = ref([])
const recentStudents = ref([])
const recentDrives = ref([])

async function loadDashboard() {
  try {
    const response = await api.get('/admin/dashboard')
    stats.value = response.data.stats
    recentCompanies.value = response.data.recent_companies
    recentStudents.value = response.data.recent_students
    recentDrives.value = response.data.recent_drives
  } catch (error) {
    console.error('Failed to load dashboard:', error)
  }
}

function getStatusColor(status) {
  const colors = {
    pending: 'warning',
    approved: 'success',
    rejected: 'danger',
    closed: 'secondary'
  }
  return colors[status] || 'secondary'
}

onMounted(loadDashboard)
</script>
