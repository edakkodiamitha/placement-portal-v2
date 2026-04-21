<template>
  <div class="container py-4">
    <h1 class="mb-4"><i class="bi bi-megaphone me-2"></i> Placement Drives</h1>
    
    <!-- Filters -->
    <div class="card mb-4">
      <div class="card-body">
        <div class="row g-3">
          <div class="col-md-4">
            <input 
              v-model="filters.search" 
              type="text" 
              class="form-control" 
              placeholder="Search by title or description..."
              @input="debounceSearch"
            >
          </div>
          <div class="col-md-3">
            <select v-model="filters.branch" class="form-select" @change="loadDrives">
              <option value="">All Branches</option>
              <option value="CSE">Computer Science</option>
              <option value="ECE">Electronics</option>
              <option value="ME">Mechanical</option>
              <option value="CE">Civil</option>
              <option value="EE">Electrical</option>
            </select>
          </div>
          <div class="col-md-3">
            <div class="form-check form-switch mt-2">
              <input 
                class="form-check-input" 
                type="checkbox" 
                id="eligibleOnly"
                v-model="filters.eligible_only"
                @change="loadDrives"
              >
              <label class="form-check-label" for="eligibleOnly">
                Show only eligible drives
              </label>
            </div>
          </div>
          <div class="col-md-2">
            <button @click="resetFilters" class="btn btn-outline-secondary w-100">
              <i class="bi bi-x-circle me-1"></i> Clear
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
    
    <!-- Drives List -->
    <div v-else>
      <div class="row">
        <div v-for="drive in drives" :key="drive.id" class="col-md-6 mb-4">
          <div class="card h-100" :class="{ 'border-success': drive.is_eligible, 'border-danger': !drive.is_eligible }">
            <div class="card-header bg-white d-flex justify-content-between align-items-start">
              <div>
                <h5 class="mb-1">{{ drive.job_title }}</h5>
                <small class="text-muted">{{ drive.company?.company_name }}</small>
              </div>
              <span v-if="drive.has_applied" class="badge bg-info">Applied</span>
            </div>
            <div class="card-body">
              <p class="text-muted small mb-2">{{ truncate(drive.job_description, 150) }}</p>
              
              <div class="row mb-3">
                <div class="col-6">
                  <small class="text-muted d-block">Min CGPA</small>
                  <strong :class="drive.is_eligible ? 'text-success' : 'text-danger'">
                    {{ drive.min_cgpa }}
                  </strong>
                </div>
                <div class="col-6">
                  <small class="text-muted d-block">Deadline</small>
                  <strong :class="isUrgent(drive.application_deadline) ? 'text-danger' : ''">
                    {{ formatDate(drive.application_deadline) }}
                  </strong>
                </div>
              </div>
              
              <div class="mb-3">
                <small class="text-muted d-block">Eligible Branches</small>
                <span v-for="branch in drive.eligible_branches?.split(',')" :key="branch" class="badge bg-secondary me-1">
                  {{ branch.trim() }}
                </span>
              </div>
            </div>
            <div class="card-footer bg-white">
              <div class="d-flex gap-2">
                <button 
                  @click="viewDetails(drive)" 
                  class="btn btn-outline-primary flex-grow-1"
                >
                  <i class="bi bi-eye me-1"></i> Details
                </button>
                <button 
                  v-if="!drive.has_applied && drive.is_eligible"
                  @click="applyToDrive(drive)"
                  class="btn btn-success flex-grow-1"
                  :disabled="applying === drive.id"
                >
                  <i class="bi bi-send me-1"></i>
                  {{ applying === drive.id ? 'Applying...' : 'Apply' }}
                </button>
                <span v-else-if="drive.has_applied" class="btn btn-secondary flex-grow-1 disabled">
                  <i class="bi bi-check me-1"></i> Applied
                </span>
                <span v-else class="btn btn-outline-danger flex-grow-1 disabled">
                  <i class="bi bi-x me-1"></i> Not Eligible
                </span>
              </div>
            </div>
          </div>
        </div>
      </div>
      
      <!-- Empty State -->
      <div v-if="!drives.length" class="text-center py-5">
        <i class="bi bi-inbox display-1 text-muted"></i>
        <p class="text-muted mt-3">No placement drives found</p>
      </div>
      
      <!-- Pagination -->
      <nav v-if="totalPages > 1" aria-label="Page navigation">
        <ul class="pagination justify-content-center">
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
    
    <!-- Drive Details Modal -->
    <div class="modal fade" id="driveModal" tabindex="-1" ref="driveModal">
      <div class="modal-dialog modal-lg">
        <div class="modal-content" v-if="selectedDrive">
          <div class="modal-header">
            <h5 class="modal-title">{{ selectedDrive.job_title }}</h5>
            <button type="button" class="btn-close" data-bs-dismiss="modal"></button>
          </div>
          <div class="modal-body">
            <div class="mb-3">
              <h6>Company</h6>
              <p>{{ selectedDrive.company?.company_name }}</p>
            </div>
            <div class="mb-3">
              <h6>Job Description</h6>
              <p style="white-space: pre-wrap;">{{ selectedDrive.job_description }}</p>
            </div>
            <div class="row">
              <div class="col-md-6 mb-3">
                <h6>Minimum CGPA</h6>
                <p :class="selectedDrive.is_eligible ? 'text-success' : 'text-danger'">
                  {{ selectedDrive.min_cgpa }}
                </p>
              </div>
              <div class="col-md-6 mb-3">
                <h6>Application Deadline</h6>
                <p>{{ formatDate(selectedDrive.application_deadline) }}</p>
              </div>
            </div>
            <div class="mb-3">
              <h6>Eligible Branches</h6>
              <p>{{ selectedDrive.eligible_branches }}</p>
            </div>
            <div v-if="selectedDrive.package" class="mb-3">
              <h6>Package</h6>
              <p>{{ selectedDrive.package }} LPA</p>
            </div>
          </div>
          <div class="modal-footer">
            <button type="button" class="btn btn-secondary" data-bs-dismiss="modal">Close</button>
            <button 
              v-if="!selectedDrive.has_applied && selectedDrive.is_eligible"
              @click="applyToDrive(selectedDrive)"
              class="btn btn-success"
              :disabled="applying === selectedDrive.id"
            >
              {{ applying === selectedDrive.id ? 'Applying...' : 'Apply Now' }}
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
const drives = ref([])
const loading = ref(true)
const applying = ref(null)
const selectedDrive = ref(null)
const driveModal = ref(null)
let modalInstance = null

const filters = ref({
  search: '',
  branch: '',
  eligible_only: false
})

const currentPage = ref(1)
const totalPages = ref(1)
let searchTimeout = null

async function loadDrives() {
  loading.value = true
  try {
    const params = new URLSearchParams({
      page: currentPage.value,
      per_page: 10
    })
    
    if (filters.value.search) params.append('search', filters.value.search)
    if (filters.value.branch) params.append('branch', filters.value.branch)
    if (filters.value.eligible_only) params.append('eligible_only', 'true')
    
    const response = await api.get(`/student/drives?${params}`)
    drives.value = response.data.drives
    totalPages.value = response.data.pages
  } catch (error) {
    toast.error('Failed to load drives')
  } finally {
    loading.value = false
  }
}

function debounceSearch() {
  clearTimeout(searchTimeout)
  searchTimeout = setTimeout(() => {
    currentPage.value = 1
    loadDrives()
  }, 300)
}

function resetFilters() {
  filters.value = { search: '', branch: '', eligible_only: false }
  currentPage.value = 1
  loadDrives()
}

function goToPage(page) {
  if (page >= 1 && page <= totalPages.value) {
    currentPage.value = page
    loadDrives()
  }
}

function viewDetails(drive) {
  selectedDrive.value = drive
  if (!modalInstance) {
    modalInstance = new Modal(driveModal.value)
  }
  modalInstance.show()
}

async function applyToDrive(drive) {
  applying.value = drive.id
  try {
    await api.post(`/student/drives/${drive.id}/apply`)
    toast.success('Application submitted successfully!')
    drive.has_applied = true
    if (modalInstance) modalInstance.hide()
  } catch (error) {
    toast.error(error.response?.data?.error || 'Failed to apply')
  } finally {
    applying.value = null
  }
}

function formatDate(date) {
  return new Date(date).toLocaleDateString('en-IN', { day: 'numeric', month: 'short', year: 'numeric' })
}

function isUrgent(deadline) {
  const diff = new Date(deadline) - new Date()
  return diff < 3 * 24 * 60 * 60 * 1000 // Less than 3 days
}

function truncate(text, length) {
  if (!text) return ''
  return text.length > length ? text.substring(0, length) + '...' : text
}

onMounted(() => {
  loadDrives()
})
</script>
