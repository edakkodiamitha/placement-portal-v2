<template>
  <div class="container py-4 company-applications">
    <h1 class="mb-4"><i class="bi bi-file-earmark-text me-2"></i> Applications</h1>
    
    <!-- Filters -->
    <div class="card mb-4">
      <div class="card-body">
        <div class="row g-3">
          <div class="col-md-4">
            <select v-model="filters.drive_id" class="form-select" @change="loadApplications">
              <option value="">All Drives</option>
              <option v-for="drive in drives" :key="drive.id" :value="drive.id">
                {{ drive.job_title }}
              </option>
            </select>
          </div>
          <div class="col-md-3">
            <select v-model="filters.status" class="form-select" @change="loadApplications">
              <option value="">All Status</option>
              <option value="applied">Applied</option>
              <option value="shortlisted">Shortlisted</option>
              <option value="selected">Selected</option>
              <option value="rejected">Rejected</option>
            </select>
          </div>
          <div class="col-md-3">
            <input 
              v-model="filters.search" 
              type="text" 
              class="form-control" 
              placeholder="Search by name..."
              @input="debounceSearch"
            >
          </div>
          <div class="col-md-2">
            <button @click="resetFilters" class="btn btn-outline-secondary w-100">
              Clear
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
              <th>Student</th>
              <th>Drive</th>
              <th>Branch</th>
              <th>CGPA</th>
              <th>Applied On</th>
              <th>Status</th>
              <th>Actions</th>
            </tr>
          </thead>
          <tbody>
            <tr v-for="app in applications" :key="app.id">
              <td>
                <strong>{{ app.student?.name }}</strong>
                <br><small class="text-muted">{{ app.student?.roll_number }}</small>
              </td>
              <td>{{ app.drive?.job_title }}</td>
              <td>{{ app.student?.branch }}</td>
              <td>
                <span :class="app.student?.cgpa >= (app.drive?.min_cgpa || 0) ? 'text-success' : 'text-danger'">
                  {{ app.student?.cgpa }}
                </span>
              </td>
              <td>{{ formatDate(app.application_date) }}</td>
              <td>
                <span :class="`badge bg-${getStatusColor(app.status)}`">
                  {{ app.status }}
                </span>
              </td>
              <td>
                <div class="dropdown" :class="{ show: openDropdown === app.id }">
                  <button 
                    class="btn btn-sm btn-outline-secondary dropdown-toggle" 
                    type="button"
                    @click.stop="toggleDropdown(app.id)"
                  >
                    Update Status
                  </button>
                  <ul class="dropdown-menu" :class="{ show: openDropdown === app.id }">
                    <li>
                      <button 
                        class="dropdown-item" 
                        @click="updateStatus(app, 'shortlisted')"
                        :disabled="app.status === 'shortlisted'"
                      >
                        <i class="bi bi-bookmark text-warning me-2"></i> Shortlist
                      </button>
                    </li>
                    <li>
                      <button 
                        class="dropdown-item" 
                        @click="updateStatus(app, 'selected')"
                        :disabled="app.status === 'selected'"
                      >
                        <i class="bi bi-check-circle text-success me-2"></i> Select
                      </button>
                    </li>
                    <li>
                      <button 
                        class="dropdown-item" 
                        @click="updateStatus(app, 'rejected')"
                        :disabled="app.status === 'rejected'"
                      >
                        <i class="bi bi-x-circle text-danger me-2"></i> Reject
                      </button>
                    </li>
                    <li><hr class="dropdown-divider"></li>
                    <li>
                      <button class="dropdown-item" @click="viewStudent(app)">
                        <i class="bi bi-eye me-2"></i> View Profile
                      </button>
                    </li>
                  </ul>
                </div>
              </td>
            </tr>
            <tr v-if="!applications.length">
              <td colspan="7" class="text-center py-4 text-muted">
                No applications found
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
    
    <!-- Student Profile Modal -->
    <div class="modal fade" :class="{ show: showModal }" :style="{ display: showModal ? 'block' : 'none' }" tabindex="-1">
      <div class="modal-dialog">
        <div class="modal-content" v-if="selectedStudent">
          <div class="modal-header">
            <h5 class="modal-title">Student Profile</h5>
            <button type="button" class="btn-close" @click="showModal = false"></button>
          </div>
          <div class="modal-body">
            <div class="text-center mb-3">
              <div class="avatar bg-primary text-white rounded-circle mx-auto mb-2" 
                   style="width: 80px; height: 80px; line-height: 80px; font-size: 2rem;">
                {{ selectedStudent.name?.charAt(0) }}
              </div>
              <h5>{{ selectedStudent.name }}</h5>
              <p class="text-muted">{{ selectedStudent.roll_number }}</p>
            </div>
            
            <table class="table table-sm">
              <tbody>
                <tr>
                  <th>Branch</th>
                  <td>{{ selectedStudent.branch }}</td>
                </tr>
                <tr>
                  <th>CGPA</th>
                  <td>{{ selectedStudent.cgpa }}</td>
                </tr>
                <tr>
                  <th>Graduation Year</th>
                  <td>{{ selectedStudent.graduation_year }}</td>
                </tr>
                <tr>
                  <th>Phone</th>
                  <td>{{ selectedStudent.phone || '-' }}</td>
                </tr>
                <tr>
                  <th>Skills</th>
                  <td>{{ selectedStudent.skills || '-' }}</td>
                </tr>
                <tr>
                  <th>Resume</th>
                  <td>
                    <span v-if="selectedStudent.resume_path" class="text-success">
                      <i class="bi bi-check-circle me-1"></i> Uploaded
                    </span>
                    <span v-else class="text-muted">Not uploaded</span>
                  </td>
                </tr>
              </tbody>
            </table>
          </div>
          <div class="modal-footer">
            <button type="button" class="btn btn-secondary" @click="showModal = false">Close</button>
          </div>
        </div>
      </div>
    </div>
    <div class="modal-backdrop fade show" v-if="showModal" @click="showModal = false"></div>
  </div>
</template>

<script setup>
import { ref, onMounted, onUnmounted } from 'vue'
import api from '@/services/api'
import { useToastStore } from '@/stores/toast'

const toast = useToastStore()
const applications = ref([])
const drives = ref([])
const loading = ref(true)
const selectedStudent = ref(null)
const showModal = ref(false)
const openDropdown = ref(null)

const filters = ref({
  drive_id: '',
  status: '',
  search: ''
})

const currentPage = ref(1)
const totalPages = ref(1)
let searchTimeout = null

function toggleDropdown(appId) {
  openDropdown.value = openDropdown.value === appId ? null : appId
}

function closeDropdowns(e) {
  if (!e.target.closest('.dropdown')) {
    openDropdown.value = null
  }
}

async function loadDrives() {
  try {
    const response = await api.get('/company/drives')
    drives.value = response.data.drives
  } catch (error) {
    console.error('Failed to load drives')
  }
}

async function loadApplications() {
  loading.value = true
  try {
    const params = new URLSearchParams({
      page: currentPage.value,
      per_page: 20
    })
    
    if (filters.value.drive_id) params.append('drive_id', filters.value.drive_id)
    if (filters.value.status) params.append('status', filters.value.status)
    if (filters.value.search) params.append('search', filters.value.search)
    
    const response = await api.get(`/company/applications?${params}`)
    applications.value = response.data.applications
    totalPages.value = response.data.pages
  } catch (error) {
    toast.error('Failed to load applications')
  } finally {
    loading.value = false
  }
}

function debounceSearch() {
  clearTimeout(searchTimeout)
  searchTimeout = setTimeout(() => {
    currentPage.value = 1
    loadApplications()
  }, 300)
}

function resetFilters() {
  filters.value = { drive_id: '', status: '', search: '' }
  currentPage.value = 1
  loadApplications()
}

function goToPage(page) {
  if (page >= 1 && page <= totalPages.value) {
    currentPage.value = page
    loadApplications()
  }
}

async function updateStatus(app, newStatus) {
  openDropdown.value = null
  try {
    await api.put(`/company/applications/${app.id}/status`, { status: newStatus })
    app.status = newStatus
    toast.success(`Status updated to ${newStatus}`)
  } catch (error) {
    toast.error(error.response?.data?.error || 'Failed to update status')
  }
}

function viewStudent(app) {
  openDropdown.value = null
  selectedStudent.value = app.student
  showModal.value = true
}

function formatDate(date) {
  return new Date(date).toLocaleDateString('en-IN', { day: 'numeric', month: 'short', year: 'numeric' })
}

function getStatusColor(status) {
  return { applied: 'primary', shortlisted: 'warning', selected: 'success', rejected: 'danger' }[status] || 'secondary'
}

onMounted(() => {
  document.addEventListener('click', closeDropdowns)
  loadDrives()
  loadApplications()
})

onUnmounted(() => {
  document.removeEventListener('click', closeDropdowns)
})
</script>

<style>
.company-applications .dropdown-menu.show {
  display: block;
  position: absolute;
  z-index: 1050;
  right: 0;
  left: auto;
}

.company-applications .table-responsive {
  overflow: visible !important;
}

.company-applications .card {
  overflow: visible !important;
}
</style>

<style scoped>
.modal.show {
  display: block;
}

.avatar {
  display: flex;
  align-items: center;
  justify-content: center;
}
</style>
