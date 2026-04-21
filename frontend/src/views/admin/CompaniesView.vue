<template>
  <div class="container py-4">
    <div class="d-flex justify-content-between align-items-center mb-4">
      <h1><i class="bi bi-building me-2"></i> Companies</h1>
    </div>
    
    <!-- Filters -->
    <div class="card mb-4">
      <div class="card-body">
        <div class="row g-3">
          <div class="col-md-4">
            <input type="text" class="form-control" v-model="search" placeholder="Search companies..." @input="debouncedSearch">
          </div>
          <div class="col-md-3">
            <select class="form-select" v-model="statusFilter" @change="loadCompanies">
              <option value="">All Status</option>
              <option value="pending">Pending</option>
              <option value="approved">Approved</option>
            </select>
          </div>
        </div>
      </div>
    </div>
    
    <!-- Loading -->
    <div v-if="loading" class="text-center py-5">
      <div class="spinner-border text-primary"></div>
    </div>
    
    <!-- Companies Table -->
    <div v-else class="card">
      <div class="table-responsive">
        <table class="table table-hover mb-0">
          <thead class="table-light">
            <tr>
              <th>Company</th>
              <th>HR Contact</th>
              <th>Industry</th>
              <th>Drives</th>
              <th>Status</th>
              <th>Actions</th>
            </tr>
          </thead>
          <tbody>
            <tr v-for="company in companies" :key="company.id">
              <td>
                <strong>{{ company.profile?.company_name }}</strong>
                <br><small class="text-muted">{{ company.email }}</small>
              </td>
              <td>
                {{ company.profile?.hr_name || '-' }}
                <br><small class="text-muted">{{ company.profile?.hr_email }}</small>
              </td>
              <td>{{ company.profile?.industry || '-' }}</td>
              <td>{{ company.profile?.drives_count || 0 }}</td>
              <td>
                <span :class="`badge bg-${company.is_approved ? 'success' : 'warning'}`">
                  {{ company.is_approved ? 'Approved' : 'Pending' }}
                </span>
                <span v-if="company.is_blacklisted" class="badge bg-danger ms-1">Blacklisted</span>
              </td>
              <td>
                <div class="btn-group btn-group-sm">
                  <button v-if="!company.is_approved" class="btn btn-success" @click="approveCompany(company.id)" title="Approve">
                    <i class="bi bi-check-lg"></i>
                  </button>
                  <button v-if="!company.is_approved" class="btn btn-danger" @click="rejectCompany(company.id)" title="Reject">
                    <i class="bi bi-x-lg"></i>
                  </button>
                  <button class="btn btn-outline-secondary" @click="toggleBlacklist(company)" :title="company.is_blacklisted ? 'Unblacklist' : 'Blacklist'">
                    <i :class="`bi bi-${company.is_blacklisted ? 'unlock' : 'lock'}`"></i>
                  </button>
                </div>
              </td>
            </tr>
            <tr v-if="!companies.length">
              <td colspan="6" class="text-center text-muted py-4">No companies found</td>
            </tr>
          </tbody>
        </table>
      </div>
    </div>
    
    <!-- Pagination -->
    <nav v-if="totalPages > 1" class="d-flex justify-content-center mt-4">
      <ul class="pagination">
        <li class="page-item" :class="{ disabled: currentPage === 1 }">
          <a class="page-link" href="#" @click.prevent="currentPage--; loadCompanies()">Previous</a>
        </li>
        <li class="page-item" :class="{ active: currentPage === page }" v-for="page in totalPages" :key="page">
          <a class="page-link" href="#" @click.prevent="currentPage = page; loadCompanies()">{{ page }}</a>
        </li>
        <li class="page-item" :class="{ disabled: currentPage === totalPages }">
          <a class="page-link" href="#" @click.prevent="currentPage++; loadCompanies()">Next</a>
        </li>
      </ul>
    </nav>
  </div>
</template>

<script setup>
import { ref, onMounted } from 'vue'
import { useRoute } from 'vue-router'
import api from '@/services/api'
import { useToastStore } from '@/stores/toast'

const route = useRoute()
const toast = useToastStore()

const companies = ref([])
const loading = ref(true)
const search = ref('')
const statusFilter = ref(route.query.status || '')
const currentPage = ref(1)
const totalPages = ref(1)

let searchTimeout = null

function debouncedSearch() {
  clearTimeout(searchTimeout)
  searchTimeout = setTimeout(loadCompanies, 300)
}

async function loadCompanies() {
  loading.value = true
  try {
    const params = new URLSearchParams()
    params.append('page', currentPage.value)
    if (search.value) params.append('search', search.value)
    if (statusFilter.value) params.append('status', statusFilter.value)
    
    const response = await api.get(`/admin/companies?${params}`)
    companies.value = response.data.companies
    totalPages.value = response.data.pages
  } catch (error) {
    toast.error('Failed to load companies')
  } finally {
    loading.value = false
  }
}

async function approveCompany(id) {
  try {
    await api.post(`/admin/companies/${id}/approve`)
    toast.success('Company approved')
    loadCompanies()
  } catch (error) {
    toast.error('Failed to approve company')
  }
}

async function rejectCompany(id) {
  if (!confirm('Are you sure you want to reject this company?')) return
  try {
    await api.post(`/admin/companies/${id}/reject`)
    toast.success('Company rejected')
    loadCompanies()
  } catch (error) {
    toast.error('Failed to reject company')
  }
}

async function toggleBlacklist(company) {
  try {
    await api.post(`/admin/companies/${company.id}/blacklist`)
    toast.success(company.is_blacklisted ? 'Company unblacklisted' : 'Company blacklisted')
    loadCompanies()
  } catch (error) {
    toast.error('Failed to update blacklist status')
  }
}

onMounted(loadCompanies)
</script>
