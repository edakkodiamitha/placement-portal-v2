<template>
  <div class="container py-4">
    <h1 class="mb-4"><i class="bi bi-megaphone me-2"></i> Placement Drives</h1>
    
    <div class="card mb-4">
      <div class="card-body">
        <div class="row g-3">
          <div class="col-md-4">
            <select class="form-select" v-model="statusFilter" @change="loadDrives">
              <option value="">All Status</option>
              <option value="pending">Pending</option>
              <option value="approved">Approved</option>
              <option value="rejected">Rejected</option>
              <option value="closed">Closed</option>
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
              <th>Job Title</th>
              <th>Company</th>
              <th>Package</th>
              <th>Deadline</th>
              <th>Applications</th>
              <th>Status</th>
              <th>Actions</th>
            </tr>
          </thead>
          <tbody>
            <tr v-for="drive in drives" :key="drive.id">
              <td>
                <strong>{{ drive.job_title }}</strong>
                <br><small class="text-muted">{{ drive.location }}</small>
              </td>
              <td>{{ drive.company?.name }}</td>
              <td>{{ drive.package || '-' }}</td>
              <td>{{ formatDate(drive.application_deadline) }}</td>
              <td>{{ drive.applications_count }}</td>
              <td>
                <span :class="`badge bg-${getStatusColor(drive.status)}`">{{ drive.status }}</span>
              </td>
              <td>
                <div class="btn-group btn-group-sm">
                  <button v-if="drive.status === 'pending'" class="btn btn-success" @click="approveDrive(drive.id)">
                    <i class="bi bi-check-lg"></i>
                  </button>
                  <button v-if="drive.status === 'pending'" class="btn btn-danger" @click="rejectDrive(drive.id)">
                    <i class="bi bi-x-lg"></i>
                  </button>
                  <router-link :to="`/admin/applications?drive_id=${drive.id}`" class="btn btn-outline-primary">
                    <i class="bi bi-eye"></i>
                  </router-link>
                </div>
              </td>
            </tr>
            <tr v-if="!drives.length">
              <td colspan="7" class="text-center text-muted py-4">No drives found</td>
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
import { useToastStore } from '@/stores/toast'

const route = useRoute()
const toast = useToastStore()
const drives = ref([])
const loading = ref(true)
const statusFilter = ref(route.query.status || '')

async function loadDrives() {
  loading.value = true
  try {
    const params = statusFilter.value ? `?status=${statusFilter.value}` : ''
    const response = await api.get(`/admin/drives${params}`)
    drives.value = response.data.drives
  } catch (error) {
    toast.error('Failed to load drives')
  } finally {
    loading.value = false
  }
}

async function approveDrive(id) {
  try {
    await api.post(`/admin/drives/${id}/approve`)
    toast.success('Drive approved')
    loadDrives()
  } catch (error) {
    toast.error('Failed to approve drive')
  }
}

async function rejectDrive(id) {
  if (!confirm('Reject this drive?')) return
  try {
    await api.post(`/admin/drives/${id}/reject`)
    toast.success('Drive rejected')
    loadDrives()
  } catch (error) {
    toast.error('Failed to reject drive')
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
