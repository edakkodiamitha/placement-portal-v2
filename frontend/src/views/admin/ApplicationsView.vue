<template>
  <div class="container py-4">
    <h1 class="mb-4"><i class="bi bi-file-earmark-text me-2"></i> Applications</h1>
    
    <div class="card mb-4">
      <div class="card-body">
        <div class="row g-3">
          <div class="col-md-3">
            <select class="form-select" v-model="statusFilter" @change="loadApplications">
              <option value="">All Status</option>
              <option value="applied">Applied</option>
              <option value="shortlisted">Shortlisted</option>
              <option value="selected">Selected</option>
              <option value="rejected">Rejected</option>
            </select>
          </div>
        </div>
      </div>
    </div>
    
    <div v-if="loading" class="text-center py-5">
      <div class="spinner-border text-primary"></div>
    </div>
    
    <div v-else class="card">
      <div class="table-responsive">
        <table class="table table-hover mb-0">
          <thead class="table-light">
            <tr>
              <th>Student</th>
              <th>Job Title</th>
              <th>Company</th>
              <th>Applied On</th>
              <th>Status</th>
            </tr>
          </thead>
          <tbody>
            <tr v-for="app in applications" :key="app.id">
              <td>
                <strong>{{ app.student?.name }}</strong>
                <br><small class="text-muted">{{ app.student?.roll_number }} | {{ app.student?.branch }}</small>
              </td>
              <td>{{ app.drive?.job_title }}</td>
              <td>{{ app.drive?.company?.name }}</td>
              <td>{{ formatDate(app.application_date) }}</td>
              <td>
                <span :class="`badge bg-${getStatusColor(app.status)}`">{{ app.status }}</span>
              </td>
            </tr>
            <tr v-if="!applications.length">
              <td colspan="5" class="text-center text-muted py-4">No applications found</td>
            </tr>
          </tbody>
        </table>
      </div>
    </div>
  </div>
</template>

<script setup>
import { ref, onMounted } from 'vue'
import { useRoute } from 'vue-router'
import api from '@/services/api'

const route = useRoute()
const applications = ref([])
const loading = ref(true)
const statusFilter = ref('')

async function loadApplications() {
  loading.value = true
  try {
    const params = new URLSearchParams()
    if (statusFilter.value) params.append('status', statusFilter.value)
    if (route.query.drive_id) params.append('drive_id', route.query.drive_id)
    
    const response = await api.get(`/admin/applications?${params}`)
    applications.value = response.data.applications
  } catch (error) {
    console.error('Failed to load applications')
  } finally {
    loading.value = false
  }
}

function formatDate(dateStr) {
  return dateStr ? new Date(dateStr).toLocaleDateString('en-IN') : '-'
}

function getStatusColor(status) {
  return { applied: 'primary', shortlisted: 'warning', selected: 'success', rejected: 'danger' }[status] || 'secondary'
}

onMounted(loadApplications)
</script>
