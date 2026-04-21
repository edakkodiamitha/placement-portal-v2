<template>
  <div class="container py-4">
    <h1 class="mb-4"><i class="bi bi-file-earmark-text me-2"></i> My Applications</h1>
    
    <!-- Filters -->
    <div class="card mb-4">
      <div class="card-body">
        <div class="row g-3 align-items-center">
          <div class="col-md-4">
            <select v-model="statusFilter" class="form-select" @change="loadApplications">
              <option value="">All Status</option>
              <option value="applied">Applied</option>
              <option value="shortlisted">Shortlisted</option>
              <option value="selected">Selected</option>
              <option value="rejected">Rejected</option>
            </select>
          </div>
          <div class="col-md-4">
            <span class="text-muted">Total: {{ total }} applications</span>
          </div>
          <div class="col-md-4 text-end">
            <button @click="exportApplications" class="btn btn-outline-primary" :disabled="exporting">
              <i class="bi bi-download me-2"></i>
              {{ exporting ? 'Exporting...' : 'Export CSV' }}
            </button>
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
    
    <!-- Applications Table -->
    <div v-else class="card">
      <div class="table-responsive">
        <table class="table table-hover mb-0">
          <thead class="table-light">
            <tr>
              <th>Company</th>
              <th>Position</th>
              <th>Applied On</th>
              <th>Deadline</th>
              <th>Status</th>
              <th>Actions</th>
            </tr>
          </thead>
          <tbody>
            <tr v-for="app in applications" :key="app.id">
              <td>
                <strong>{{ app.drive?.company?.company_name }}</strong>
              </td>
              <td>{{ app.drive?.job_title }}</td>
              <td>{{ formatDate(app.application_date) }}</td>
              <td>
                <span :class="isPastDeadline(app.drive?.application_deadline) ? 'text-muted' : ''">
                  {{ formatDate(app.drive?.application_deadline) }}
                </span>
              </td>
              <td>
                <span :class="`badge bg-${getStatusColor(app.status)}`">
                  {{ app.status }}
                </span>
              </td>
              <td>
                <div class="btn-group btn-group-sm">
                  <button @click="viewDetails(app)" class="btn btn-outline-primary">
                    <i class="bi bi-eye"></i>
                  </button>
                  <button 
                    v-if="app.status === 'applied'"
                    @click="withdrawApplication(app)"
                    class="btn btn-outline-danger"
                    :disabled="withdrawing === app.id"
                  >
                    <i class="bi bi-x-circle"></i>
                  </button>
                </div>
              </td>
            </tr>
            <tr v-if="!applications.length">
              <td colspan="6" class="text-center py-4 text-muted">
                No applications found.
                <router-link to="/student/drives">Browse drives</router-link> to apply!
              </td>
            </tr>
          </tbody>
        </table>
      </div>
      
      <!-- Pagination -->
      <div v-if="totalPages > 1" class="card-footer">
        <nav aria-label="Page navigation">
          <ul class="pagination justify-content-center mb-0">
            <li class="page-item" :class="{ disabled: currentPage === 1 }">
              <button class="page-link" @click="goToPage(currentPage - 1)">Previous</button>
            </li>
            <li 
              v-for="page in totalPages" 
              :key="page" 
              class="page-item" 
              :class="{ active: page === currentPage }"
            >
              <button class="page-link" @click="goToPage(page)">{{ page }}</button>
            </li>
            <li class="page-item" :class="{ disabled: currentPage === totalPages }">
              <button class="page-link" @click="goToPage(currentPage + 1)">Next</button>
            </li>
          </ul>
        </nav>
      </div>
    </div>
    
    <!-- Application Details Modal -->
    <div class="modal fade" id="appModal" tabindex="-1" ref="appModal">
      <div class="modal-dialog modal-lg">
        <div class="modal-content" v-if="selectedApp">
          <div class="modal-header">
            <h5 class="modal-title">Application Details</h5>
            <button type="button" class="btn-close" data-bs-dismiss="modal"></button>
          </div>
          <div class="modal-body">
            <div class="row">
              <div class="col-md-6 mb-3">
                <h6 class="text-muted">Company</h6>
                <p>{{ selectedApp.drive?.company?.company_name }}</p>
              </div>
              <div class="col-md-6 mb-3">
                <h6 class="text-muted">Position</h6>
                <p>{{ selectedApp.drive?.job_title }}</p>
              </div>
            </div>
            
            <div class="row">
              <div class="col-md-6 mb-3">
                <h6 class="text-muted">Applied On</h6>
                <p>{{ formatDate(selectedApp.application_date) }}</p>
              </div>
              <div class="col-md-6 mb-3">
                <h6 class="text-muted">Status</h6>
                <span :class="`badge bg-${getStatusColor(selectedApp.status)}`">
                  {{ selectedApp.status }}
                </span>
              </div>
            </div>
            
            <div class="mb-3">
              <h6 class="text-muted">Job Description</h6>
              <p style="white-space: pre-wrap;">{{ selectedApp.drive?.job_description }}</p>
            </div>
            
            <div class="row">
              <div class="col-md-4 mb-3">
                <h6 class="text-muted">Min CGPA</h6>
                <p>{{ selectedApp.drive?.min_cgpa }}</p>
              </div>
              <div class="col-md-4 mb-3">
                <h6 class="text-muted">Package</h6>
                <p>{{ selectedApp.drive?.package }} LPA</p>
              </div>
              <div class="col-md-4 mb-3">
                <h6 class="text-muted">Deadline</h6>
                <p>{{ formatDate(selectedApp.drive?.application_deadline) }}</p>
              </div>
            </div>
            
            <!-- Status Timeline -->
            <div class="mt-4">
              <h6 class="text-muted mb-3">Application Timeline</h6>
              <div class="d-flex align-items-center">
                <div class="text-center flex-fill">
                  <div :class="`rounded-circle mx-auto mb-2 ${getTimelineClass('applied', selectedApp.status)}`" 
                       style="width: 40px; height: 40px; line-height: 40px;">
                    <i class="bi bi-send"></i>
                  </div>
                  <small>Applied</small>
                </div>
                <div class="flex-fill border-top"></div>
                <div class="text-center flex-fill">
                  <div :class="`rounded-circle mx-auto mb-2 ${getTimelineClass('shortlisted', selectedApp.status)}`"
                       style="width: 40px; height: 40px; line-height: 40px;">
                    <i class="bi bi-bookmark"></i>
                  </div>
                  <small>Shortlisted</small>
                </div>
                <div class="flex-fill border-top"></div>
                <div class="text-center flex-fill">
                  <div :class="`rounded-circle mx-auto mb-2 ${getTimelineClass('selected', selectedApp.status)}`"
                       style="width: 40px; height: 40px; line-height: 40px;">
                    <i class="bi bi-trophy"></i>
                  </div>
                  <small>Selected</small>
                </div>
              </div>
            </div>
          </div>
          <div class="modal-footer">
            <button type="button" class="btn btn-secondary" data-bs-dismiss="modal">Close</button>
            <button 
              v-if="selectedApp.status === 'applied'"
              @click="withdrawApplication(selectedApp)"
              class="btn btn-danger"
              :disabled="withdrawing === selectedApp.id"
            >
              {{ withdrawing === selectedApp.id ? 'Withdrawing...' : 'Withdraw Application' }}
            </button>
          </div>
        </div>
      </div>
    </div>
  </div>
</template>

<script setup>
import { ref, onMounted } from 'vue'
import api from '@/services/api'
import { useToastStore } from '@/stores/toast'
import { Modal } from 'bootstrap'

const toast = useToastStore()
const applications = ref([])
const loading = ref(true)
const exporting = ref(false)
const withdrawing = ref(null)
const selectedApp = ref(null)
const appModal = ref(null)
let modalInstance = null

const statusFilter = ref('')
const currentPage = ref(1)
const totalPages = ref(1)
const total = ref(0)

async function loadApplications() {
  loading.value = true
  try {
    const params = new URLSearchParams({
      page: currentPage.value,
      per_page: 20
    })
    
    if (statusFilter.value) params.append('status', statusFilter.value)
    
    const response = await api.get(`/student/applications?${params}`)
    applications.value = response.data.applications
    totalPages.value = response.data.pages
    total.value = response.data.total
  } catch (error) {
    toast.error('Failed to load applications')
  } finally {
    loading.value = false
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

async function withdrawApplication(app) {
  if (!confirm('Are you sure you want to withdraw this application?')) return
  
  withdrawing.value = app.id
  try {
    await api.post(`/student/drives/${app.drive_id}/withdraw`)
    toast.success('Application withdrawn')
    loadApplications()
    if (modalInstance) modalInstance.hide()
  } catch (error) {
    toast.error(error.response?.data?.error || 'Failed to withdraw')
  } finally {
    withdrawing.value = null
  }
}

function viewDetails(app) {
  selectedApp.value = app
  if (!modalInstance) {
    modalInstance = new Modal(appModal.value)
  }
  modalInstance.show()
}

function goToPage(page) {
  if (page >= 1 && page <= totalPages.value) {
    currentPage.value = page
    loadApplications()
  }
}

function formatDate(date) {
  if (!date) return '-'
  return new Date(date).toLocaleDateString('en-IN', { day: 'numeric', month: 'short', year: 'numeric' })
}

function isPastDeadline(deadline) {
  return new Date(deadline) < new Date()
}

function getStatusColor(status) {
  return { applied: 'primary', shortlisted: 'warning', selected: 'success', rejected: 'danger' }[status] || 'secondary'
}

function getTimelineClass(step, currentStatus) {
  const order = ['applied', 'shortlisted', 'selected']
  const currentIndex = order.indexOf(currentStatus)
  const stepIndex = order.indexOf(step)
  
  if (currentStatus === 'rejected') {
    return stepIndex === 0 ? 'bg-primary text-white' : 'bg-light text-muted'
  }
  
  if (stepIndex <= currentIndex) {
    return 'bg-success text-white'
  }
  return 'bg-light text-muted'
}

onMounted(loadApplications)
</script>
