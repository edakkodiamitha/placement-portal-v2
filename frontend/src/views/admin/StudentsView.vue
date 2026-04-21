<template>
  <div class="container py-4">
    <h1 class="mb-4"><i class="bi bi-people me-2"></i> Students</h1>
    
    <!-- Filters -->
    <div class="card mb-4">
      <div class="card-body">
        <div class="row g-3">
          <div class="col-md-4">
            <input type="text" class="form-control" v-model="search" placeholder="Search by name or roll number..." @input="debouncedSearch">
          </div>
          <div class="col-md-3">
            <select class="form-select" v-model="branchFilter" @change="loadStudents">
              <option value="">All Branches</option>
              <option value="Computer Science">Computer Science</option>
              <option value="Information Technology">Information Technology</option>
              <option value="Electronics">Electronics</option>
              <option value="Mechanical">Mechanical</option>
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
              <th>Roll Number</th>
              <th>Branch</th>
              <th>CGPA</th>
              <th>Year</th>
              <th>Applications</th>
              <th>Status</th>
              <th>Actions</th>
            </tr>
          </thead>
          <tbody>
            <tr v-for="student in students" :key="student.id">
              <td>
                <strong>{{ student.profile?.name }}</strong>
                <br><small class="text-muted">{{ student.email }}</small>
              </td>
              <td>{{ student.profile?.roll_number }}</td>
              <td>{{ student.profile?.branch || '-' }}</td>
              <td>{{ student.profile?.cgpa || '-' }}</td>
              <td>{{ student.profile?.graduation_year || '-' }}</td>
              <td>{{ student.profile?.applications_count || 0 }}</td>
              <td>
                <span v-if="student.is_blacklisted" class="badge bg-danger">Blacklisted</span>
                <span v-else class="badge bg-success">Active</span>
              </td>
              <td>
                <button class="btn btn-sm" :class="student.is_blacklisted ? 'btn-success' : 'btn-outline-danger'" @click="toggleBlacklist(student)">
                  <i :class="`bi bi-${student.is_blacklisted ? 'unlock' : 'lock'}`"></i>
                </button>
              </td>
            </tr>
            <tr v-if="!students.length">
              <td colspan="8" class="text-center text-muted py-4">No students found</td>
            </tr>
          </tbody>
        </table>
      </div>
    </div>
    
    <nav v-if="totalPages > 1" class="d-flex justify-content-center mt-4">
      <ul class="pagination">
        <li class="page-item" :class="{ disabled: currentPage === 1 }">
          <a class="page-link" href="#" @click.prevent="currentPage--; loadStudents()">Previous</a>
        </li>
        <li class="page-item" :class="{ active: currentPage === page }" v-for="page in totalPages" :key="page">
          <a class="page-link" href="#" @click.prevent="currentPage = page; loadStudents()">{{ page }}</a>
        </li>
        <li class="page-item" :class="{ disabled: currentPage === totalPages }">
          <a class="page-link" href="#" @click.prevent="currentPage++; loadStudents()">Next</a>
        </li>
      </ul>
    </nav>
  </div>
</template>

<script setup>
import { ref, onMounted } from 'vue'
import api from '@/services/api'
import { useToastStore } from '@/stores/toast'

const toast = useToastStore()
const students = ref([])
const loading = ref(true)
const search = ref('')
const branchFilter = ref('')
const currentPage = ref(1)
const totalPages = ref(1)

let searchTimeout = null
function debouncedSearch() {
  clearTimeout(searchTimeout)
  searchTimeout = setTimeout(loadStudents, 300)
}

async function loadStudents() {
  loading.value = true
  try {
    const params = new URLSearchParams()
    params.append('page', currentPage.value)
    if (search.value) params.append('search', search.value)
    if (branchFilter.value) params.append('branch', branchFilter.value)
    
    const response = await api.get(`/admin/students?${params}`)
    students.value = response.data.students
    totalPages.value = response.data.pages
  } catch (error) {
    toast.error('Failed to load students')
  } finally {
    loading.value = false
  }
}

async function toggleBlacklist(student) {
  try {
    await api.post(`/admin/students/${student.id}/blacklist`)
    toast.success(student.is_blacklisted ? 'Student unblacklisted' : 'Student blacklisted')
    loadStudents()
  } catch (error) {
    toast.error('Failed to update status')
  }
}

onMounted(loadStudents)
</script>
