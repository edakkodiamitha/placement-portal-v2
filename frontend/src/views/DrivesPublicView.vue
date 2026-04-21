<template>
  <div class="container py-5">
    <h1 class="mb-4">Placement Drives</h1>
    
    <!-- Filters -->
    <div class="card mb-4">
      <div class="card-body">
        <div class="row g-3">
          <div class="col-md-4">
            <input type="text" class="form-control" v-model="search" placeholder="Search drives...">
          </div>
          <div class="col-md-3">
            <select class="form-select" v-model="filters.location">
              <option value="">All Locations</option>
              <option value="Bangalore">Bangalore</option>
              <option value="Mumbai">Mumbai</option>
              <option value="Delhi">Delhi</option>
              <option value="Hyderabad">Hyderabad</option>
              <option value="Remote">Remote</option>
            </select>
          </div>
          <div class="col-md-3">
            <select class="form-select" v-model="filters.job_type">
              <option value="">All Types</option>
              <option value="Full-time">Full-time</option>
              <option value="Internship">Internship</option>
            </select>
          </div>
          <div class="col-md-2">
            <button class="btn btn-primary w-100" @click="loadDrives">
              <i class="bi bi-search"></i> Search
            </button>
          </div>
        </div>
      </div>
    </div>
    
    <!-- Loading -->
    <div v-if="loading" class="text-center py-5">
      <div class="spinner-border text-primary"></div>
    </div>
    
    <!-- Drives List -->
    <div v-else class="row">
      <div v-for="drive in drives" :key="drive.id" class="col-md-6 col-lg-4 mb-4">
        <div class="card h-100">
          <div class="card-body">
            <h5 class="card-title">{{ drive.job_title }}</h5>
            <h6 class="card-subtitle mb-2 text-muted">
              {{ drive.company?.name }}
            </h6>
            <p class="card-text small text-muted">
              <i class="bi bi-geo-alt me-1"></i> {{ drive.location || 'Remote' }}<br>
              <i class="bi bi-currency-rupee me-1"></i> {{ drive.package || 'Competitive' }}<br>
              <i class="bi bi-mortarboard me-1"></i> Min CGPA: {{ drive.min_cgpa }}
            </p>
            <span class="badge bg-success">{{ drive.job_type }}</span>
          </div>
          <div class="card-footer bg-white">
            <small class="text-muted">
              Deadline: {{ formatDate(drive.application_deadline) }}
            </small>
          </div>
        </div>
      </div>
    </div>
    
    <!-- Pagination -->
    <nav v-if="totalPages > 1" class="d-flex justify-content-center">
      <ul class="pagination">
        <li class="page-item" :class="{ disabled: currentPage === 1 }">
          <a class="page-link" href="#" @click.prevent="currentPage--">Previous</a>
        </li>
        <li class="page-item" :class="{ active: currentPage === page }" v-for="page in totalPages" :key="page">
          <a class="page-link" href="#" @click.prevent="currentPage = page">{{ page }}</a>
        </li>
        <li class="page-item" :class="{ disabled: currentPage === totalPages }">
          <a class="page-link" href="#" @click.prevent="currentPage++">Next</a>
        </li>
      </ul>
    </nav>
  </div>
</template>

<script setup>
import { ref, reactive, onMounted, watch } from 'vue'
import api from '@/services/api'

const drives = ref([])
const loading = ref(true)
const search = ref('')
const currentPage = ref(1)
const totalPages = ref(1)
const filters = reactive({
  location: '',
  job_type: ''
})

async function loadDrives() {
  loading.value = true
  try {
    const params = new URLSearchParams()
    params.append('page', currentPage.value)
    if (search.value) params.append('search', search.value)
    if (filters.location) params.append('location', filters.location)
    if (filters.job_type) params.append('job_type', filters.job_type)
    
    const response = await api.get(`/drives/?${params}`)
    drives.value = response.data.drives
    totalPages.value = response.data.pages
  } catch (error) {
    console.error('Failed to load drives:', error)
  } finally {
    loading.value = false
  }
}

function formatDate(dateStr) {
  if (!dateStr) return 'N/A'
  return new Date(dateStr).toLocaleDateString('en-IN', {
    day: 'numeric', month: 'short', year: 'numeric'
  })
}

watch(currentPage, loadDrives)
onMounted(loadDrives)
</script>
