<template>
  <div class="home">
    <!-- Hero Section -->
    <section class="hero bg-primary text-white py-5">
      <div class="container">
        <div class="row align-items-center">
          <div class="col-lg-6">
            <h1 class="display-4 fw-bold mb-4">
              Find Your Dream Career
            </h1>
            <p class="lead mb-4">
              Connect with top companies, apply for placement drives, and kickstart your career journey with our campus placement portal.
            </p>
            <div class="d-flex gap-3">
              <router-link v-if="!authStore.isAuthenticated" to="/register/student" class="btn btn-light btn-lg">
                <i class="bi bi-person-plus me-2"></i> Register as Student
              </router-link>
              <router-link v-if="!authStore.isAuthenticated" to="/login" class="btn btn-outline-light btn-lg">
                <i class="bi bi-box-arrow-in-right me-2"></i> Login
              </router-link>
              <router-link v-else :to="{ name: `${authStore.user.role}-dashboard` }" class="btn btn-light btn-lg">
                <i class="bi bi-speedometer2 me-2"></i> Go to Dashboard
              </router-link>
            </div>
          </div>
          <div class="col-lg-6 text-center d-none d-lg-block">
            <i class="bi bi-briefcase-fill display-1" style="font-size: 200px; opacity: 0.2;"></i>
          </div>
        </div>
      </div>
    </section>
    
    <!-- Stats Section -->
    <section class="py-5 bg-light">
      <div class="container">
        <div class="row text-center">
          <div class="col-md-4 mb-4">
            <div class="stat-card p-4 bg-white rounded shadow-sm">
              <i class="bi bi-building text-primary display-4"></i>
              <h2 class="mt-3">{{ stats.companies_hiring || 0 }}+</h2>
              <p class="text-muted">Companies Hiring</p>
            </div>
          </div>
          <div class="col-md-4 mb-4">
            <div class="stat-card p-4 bg-white rounded shadow-sm">
              <i class="bi bi-megaphone text-success display-4"></i>
              <h2 class="mt-3">{{ stats.active_drives || 0 }}+</h2>
              <p class="text-muted">Active Drives</p>
            </div>
          </div>
          <div class="col-md-4 mb-4">
            <div class="stat-card p-4 bg-white rounded shadow-sm">
              <i class="bi bi-briefcase text-warning display-4"></i>
              <h2 class="mt-3">{{ stats.total_drives || 0 }}+</h2>
              <p class="text-muted">Total Placements</p>
            </div>
          </div>
        </div>
      </div>
    </section>
    
    <!-- Recent Drives -->
    <section class="py-5">
      <div class="container">
        <h2 class="text-center mb-5">Latest Placement Drives</h2>
        
        <div v-if="loading" class="text-center">
          <div class="spinner-border text-primary" role="status">
            <span class="visually-hidden">Loading...</span>
          </div>
        </div>
        
        <div v-else class="row">
          <div v-for="drive in recentDrives" :key="drive.id" class="col-md-6 col-lg-4 mb-4">
            <div class="card h-100 shadow-sm">
              <div class="card-body">
                <h5 class="card-title">{{ drive.job_title }}</h5>
                <h6 class="card-subtitle mb-2 text-muted">
                  <i class="bi bi-building me-1"></i>
                  {{ drive.company?.name || 'Company' }}
                </h6>
                <p class="card-text small">
                  <i class="bi bi-geo-alt me-1"></i> {{ drive.location || 'Remote' }}
                  <br>
                  <i class="bi bi-currency-rupee me-1"></i> {{ drive.package || 'Competitive' }}
                </p>
                <div class="d-flex justify-content-between align-items-center">
                  <span class="badge bg-success">{{ drive.job_type || 'Full-time' }}</span>
                  <small class="text-muted">
                    Deadline: {{ formatDate(drive.application_deadline) }}
                  </small>
                </div>
              </div>
              <div class="card-footer bg-white">
                <router-link to="/login" class="btn btn-primary btn-sm w-100" v-if="!authStore.isAuthenticated">
                  Login to Apply
                </router-link>
                <router-link :to="{ name: 'student-drives' }" class="btn btn-primary btn-sm w-100" v-else-if="authStore.user?.role === 'student'">
                  View Details
                </router-link>
              </div>
            </div>
          </div>
        </div>
        
        <div class="text-center mt-4">
          <router-link to="/drives" class="btn btn-outline-primary btn-lg">
            View All Drives <i class="bi bi-arrow-right ms-2"></i>
          </router-link>
        </div>
      </div>
    </section>
    
    <!-- For Companies -->
    <section class="py-5 bg-dark text-white">
      <div class="container">
        <div class="row align-items-center">
          <div class="col-lg-6">
            <h2 class="mb-4">For Companies</h2>
            <p class="lead">
              Looking to hire fresh talent? Register your company and post placement drives to reach thousands of qualified students.
            </p>
            <ul class="list-unstyled">
              <li class="mb-2"><i class="bi bi-check-circle-fill text-success me-2"></i> Post unlimited placement drives</li>
              <li class="mb-2"><i class="bi bi-check-circle-fill text-success me-2"></i> Access student profiles and resumes</li>
              <li class="mb-2"><i class="bi bi-check-circle-fill text-success me-2"></i> Track applications in real-time</li>
              <li class="mb-2"><i class="bi bi-check-circle-fill text-success me-2"></i> Shortlist and select candidates</li>
            </ul>
            <router-link v-if="!authStore.isAuthenticated" to="/register/company" class="btn btn-light btn-lg mt-3">
              <i class="bi bi-building me-2"></i> Register as Company
            </router-link>
          </div>
          <div class="col-lg-6 text-center d-none d-lg-block">
            <i class="bi bi-building-fill display-1" style="font-size: 150px; opacity: 0.3;"></i>
          </div>
        </div>
      </div>
    </section>
  </div>
</template>

<script setup>
import { ref, onMounted } from 'vue'
import { useAuthStore } from '@/stores/auth'
import api from '@/services/api'

const authStore = useAuthStore()
const stats = ref({})
const recentDrives = ref([])
const loading = ref(true)

onMounted(async () => {
  try {
    const [statsRes, drivesRes] = await Promise.all([
      api.get('/drives/stats'),
      api.get('/drives/?per_page=6')
    ])
    stats.value = statsRes.data
    recentDrives.value = drivesRes.data.drives
  } catch (error) {
    console.error('Failed to load data:', error)
  } finally {
    loading.value = false
  }
})

function formatDate(dateStr) {
  if (!dateStr) return 'N/A'
  return new Date(dateStr).toLocaleDateString('en-IN', {
    day: 'numeric',
    month: 'short',
    year: 'numeric'
  })
}
</script>

<style scoped>
.hero {
  padding-top: 100px;
  min-height: 500px;
}

.stat-card {
  transition: transform 0.2s;
}

.stat-card:hover {
  transform: translateY(-5px);
}
</style>
