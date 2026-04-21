<template>
  <div class="container py-4">
    <h1 class="mb-4"><i class="bi bi-person me-2"></i> My Profile</h1>
    
    <div class="row">
      <!-- Profile Form -->
      <div class="col-md-8 mb-4">
        <div class="card">
          <div class="card-header bg-white">
            <h5 class="mb-0">Profile Information</h5>
          </div>
          <div class="card-body">
            <form @submit.prevent="updateProfile">
              <div class="row">
                <div class="col-md-6 mb-3">
                  <label class="form-label">Full Name</label>
                  <input 
                    v-model="profile.name" 
                    type="text" 
                    class="form-control"
                    required
                  >
                </div>
                <div class="col-md-6 mb-3">
                  <label class="form-label">Email</label>
                  <input 
                    :value="user?.email" 
                    type="email" 
                    class="form-control"
                    disabled
                  >
                  <small class="text-muted">Email cannot be changed</small>
                </div>
              </div>
              
              <div class="row">
                <div class="col-md-6 mb-3">
                  <label class="form-label">Roll Number</label>
                  <input 
                    :value="profile.roll_number" 
                    type="text" 
                    class="form-control"
                    disabled
                  >
                  <small class="text-muted">Roll number cannot be changed</small>
                </div>
                <div class="col-md-6 mb-3">
                  <label class="form-label">Phone Number</label>
                  <input 
                    v-model="profile.phone" 
                    type="tel" 
                    class="form-control"
                    placeholder="+91 XXXXX XXXXX"
                  >
                </div>
              </div>
              
              <div class="row">
                <div class="col-md-4 mb-3">
                  <label class="form-label">Branch</label>
                  <select v-model="profile.branch" class="form-select" required>
                    <option value="">Select Branch</option>
                    <option value="CSE">Computer Science (CSE)</option>
                    <option value="ECE">Electronics (ECE)</option>
                    <option value="ME">Mechanical (ME)</option>
                    <option value="CE">Civil (CE)</option>
                    <option value="EE">Electrical (EE)</option>
                    <option value="IT">Information Technology (IT)</option>
                  </select>
                </div>
                <div class="col-md-4 mb-3">
                  <label class="form-label">CGPA</label>
                  <input 
                    v-model.number="profile.cgpa" 
                    type="number" 
                    step="0.01" 
                    min="0" 
                    max="10"
                    class="form-control"
                    required
                  >
                </div>
                <div class="col-md-4 mb-3">
                  <label class="form-label">Graduation Year</label>
                  <select v-model.number="profile.graduation_year" class="form-select" required>
                    <option value="">Select Year</option>
                    <option v-for="year in graduationYears" :key="year" :value="year">
                      {{ year }}
                    </option>
                  </select>
                </div>
              </div>
              
              <div class="mb-3">
                <label class="form-label">Skills</label>
                <textarea 
                  v-model="profile.skills" 
                  class="form-control" 
                  rows="3"
                  placeholder="Python, JavaScript, Machine Learning, Data Analysis..."
                ></textarea>
                <small class="text-muted">Comma-separated list of your skills</small>
              </div>
              
              <button type="submit" class="btn btn-primary" :disabled="saving">
                <i class="bi bi-check-circle me-2"></i>
                {{ saving ? 'Saving...' : 'Save Changes' }}
              </button>
            </form>
          </div>
        </div>
      </div>
      
      <!-- Resume Upload -->
      <div class="col-md-4 mb-4">
        <div class="card">
          <div class="card-header bg-white">
            <h5 class="mb-0"><i class="bi bi-file-earmark-pdf me-2"></i> Resume</h5>
          </div>
          <div class="card-body">
            <div v-if="profile.resume_path" class="alert alert-success">
              <i class="bi bi-check-circle me-2"></i>
              Resume uploaded
              <br>
              <small class="text-muted">{{ profile.resume_path.split('/').pop() }}</small>
            </div>
            <div v-else class="alert alert-warning">
              <i class="bi bi-exclamation-triangle me-2"></i>
              No resume uploaded
              <br>
              <small>You need to upload a resume before applying to drives</small>
            </div>
            
            <div class="mb-3">
              <label class="form-label">Upload New Resume</label>
              <input 
                type="file" 
                class="form-control"
                accept=".pdf,.doc,.docx"
                @change="handleFileSelect"
                ref="fileInput"
              >
              <small class="text-muted">Accepted formats: PDF, DOC, DOCX</small>
            </div>
            
            <button 
              @click="uploadResume" 
              class="btn btn-primary w-100"
              :disabled="!selectedFile || uploading"
            >
              <i class="bi bi-upload me-2"></i>
              {{ uploading ? 'Uploading...' : 'Upload Resume' }}
            </button>
          </div>
        </div>
        
        <!-- Change Password -->
        <div class="card mt-4">
          <div class="card-header bg-white">
            <h5 class="mb-0"><i class="bi bi-shield-lock me-2"></i> Change Password</h5>
          </div>
          <div class="card-body">
            <form @submit.prevent="changePassword">
              <div class="mb-3">
                <label class="form-label">Current Password</label>
                <input 
                  v-model="passwords.current" 
                  type="password" 
                  class="form-control"
                  required
                >
              </div>
              <div class="mb-3">
                <label class="form-label">New Password</label>
                <input 
                  v-model="passwords.new" 
                  type="password" 
                  class="form-control"
                  minlength="6"
                  required
                >
              </div>
              <div class="mb-3">
                <label class="form-label">Confirm New Password</label>
                <input 
                  v-model="passwords.confirm" 
                  type="password" 
                  class="form-control"
                  minlength="6"
                  required
                >
              </div>
              <button 
                type="submit" 
                class="btn btn-outline-primary w-100"
                :disabled="changingPassword"
              >
                {{ changingPassword ? 'Changing...' : 'Change Password' }}
              </button>
            </form>
          </div>
        </div>
      </div>
    </div>
  </div>
</template>

<script setup>
import { ref, computed, onMounted } from 'vue'
import api from '@/services/api'
import { useToastStore } from '@/stores/toast'
import { useAuthStore } from '@/stores/auth'

const toast = useToastStore()
const authStore = useAuthStore()

const user = computed(() => authStore.user)
const profile = ref({
  name: '',
  phone: '',
  branch: '',
  cgpa: null,
  graduation_year: null,
  skills: '',
  resume_path: null,
  roll_number: ''
})

const selectedFile = ref(null)
const fileInput = ref(null)
const saving = ref(false)
const uploading = ref(false)
const changingPassword = ref(false)

const passwords = ref({
  current: '',
  new: '',
  confirm: ''
})

const graduationYears = computed(() => {
  const currentYear = new Date().getFullYear()
  return Array.from({ length: 6 }, (_, i) => currentYear + i)
})

async function loadProfile() {
  try {
    const response = await api.get('/student/profile')
    const userData = response.data.user
    if (userData.profile) {
      profile.value = { ...userData.profile }
    }
  } catch (error) {
    toast.error('Failed to load profile')
  }
}

async function updateProfile() {
  saving.value = true
  try {
    await api.put('/student/profile', {
      name: profile.value.name,
      phone: profile.value.phone,
      branch: profile.value.branch,
      cgpa: profile.value.cgpa,
      graduation_year: profile.value.graduation_year,
      skills: profile.value.skills
    })
    toast.success('Profile updated successfully')
  } catch (error) {
    toast.error(error.response?.data?.error || 'Failed to update profile')
  } finally {
    saving.value = false
  }
}

function handleFileSelect(event) {
  const file = event.target.files[0]
  if (file) {
    selectedFile.value = file
  }
}

async function uploadResume() {
  if (!selectedFile.value) return
  
  uploading.value = true
  try {
    const formData = new FormData()
    formData.append('resume', selectedFile.value)
    
    const response = await api.post('/student/resume', formData, {
      headers: { 'Content-Type': 'multipart/form-data' }
    })
    
    profile.value.resume_path = response.data.path
    toast.success('Resume uploaded successfully')
    selectedFile.value = null
    fileInput.value.value = ''
  } catch (error) {
    toast.error(error.response?.data?.error || 'Failed to upload resume')
  } finally {
    uploading.value = false
  }
}

async function changePassword() {
  if (passwords.value.new !== passwords.value.confirm) {
    toast.error('Passwords do not match')
    return
  }
  
  changingPassword.value = true
  try {
    const success = await authStore.changePassword(
      passwords.value.current,
      passwords.value.new
    )
    
    if (success) {
      toast.success('Password changed successfully')
      passwords.value = { current: '', new: '', confirm: '' }
    } else {
      toast.error(authStore.error || 'Failed to change password')
    }
  } finally {
    changingPassword.value = false
  }
}

onMounted(loadProfile)
</script>
