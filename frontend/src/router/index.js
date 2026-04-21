import { createRouter, createWebHistory } from 'vue-router'
import { useAuthStore } from '@/stores/auth'

// Auth views
import LoginView from '@/views/auth/LoginView.vue'
import RegisterStudentView from '@/views/auth/RegisterStudentView.vue'
import RegisterCompanyView from '@/views/auth/RegisterCompanyView.vue'

// Public views
import HomeView from '@/views/HomeView.vue'
import DrivesPublicView from '@/views/DrivesPublicView.vue'

// Admin views
import AdminDashboard from '@/views/admin/DashboardView.vue'
import AdminCompanies from '@/views/admin/CompaniesView.vue'
import AdminStudents from '@/views/admin/StudentsView.vue'
import AdminDrives from '@/views/admin/DrivesView.vue'
import AdminApplications from '@/views/admin/ApplicationsView.vue'

// Company views
import CompanyDashboard from '@/views/company/DashboardView.vue'
import CompanyDrives from '@/views/company/DrivesView.vue'
import CompanyCreateDrive from '@/views/company/CreateDriveView.vue'
import CompanyProfile from '@/views/company/ProfileView.vue'
import CompanyApplications from '@/views/company/ApplicationsView.vue'

// Student views
import StudentDashboard from '@/views/student/DashboardView.vue'
import StudentDrives from '@/views/student/DrivesView.vue'
import StudentApplications from '@/views/student/ApplicationsView.vue'
import StudentProfile from '@/views/student/ProfileView.vue'
import StudentHistory from '@/views/student/HistoryView.vue'

const routes = [
  // Public routes
  { path: '/', name: 'home', component: HomeView },
  { path: '/drives', name: 'public-drives', component: DrivesPublicView },
  
  // Auth routes
  { path: '/login', name: 'login', component: LoginView, meta: { guest: true } },
  { path: '/register/student', name: 'register-student', component: RegisterStudentView, meta: { guest: true } },
  { path: '/register/company', name: 'register-company', component: RegisterCompanyView, meta: { guest: true } },
  
  // Admin routes
  { path: '/admin', name: 'admin-dashboard', component: AdminDashboard, meta: { requiresAuth: true, role: 'admin' } },
  { path: '/admin/companies', name: 'admin-companies', component: AdminCompanies, meta: { requiresAuth: true, role: 'admin' } },
  { path: '/admin/students', name: 'admin-students', component: AdminStudents, meta: { requiresAuth: true, role: 'admin' } },
  { path: '/admin/drives', name: 'admin-drives', component: AdminDrives, meta: { requiresAuth: true, role: 'admin' } },
  { path: '/admin/applications', name: 'admin-applications', component: AdminApplications, meta: { requiresAuth: true, role: 'admin' } },
  
  // Company routes
  { path: '/company', name: 'company-dashboard', component: CompanyDashboard, meta: { requiresAuth: true, role: 'company' } },
  { path: '/company/drives', name: 'company-drives', component: CompanyDrives, meta: { requiresAuth: true, role: 'company' } },
  { path: '/company/drives/create', name: 'company-create-drive', component: CompanyCreateDrive, meta: { requiresAuth: true, role: 'company' } },
  { path: '/company/profile', name: 'company-profile', component: CompanyProfile, meta: { requiresAuth: true, role: 'company' } },
  { path: '/company/applications', name: 'company-applications', component: CompanyApplications, meta: { requiresAuth: true, role: 'company' } },
  
  // Student routes
  { path: '/student', name: 'student-dashboard', component: StudentDashboard, meta: { requiresAuth: true, role: 'student' } },
  { path: '/student/drives', name: 'student-drives', component: StudentDrives, meta: { requiresAuth: true, role: 'student' } },
  { path: '/student/applications', name: 'student-applications', component: StudentApplications, meta: { requiresAuth: true, role: 'student' } },
  { path: '/student/profile', name: 'student-profile', component: StudentProfile, meta: { requiresAuth: true, role: 'student' } },
  { path: '/student/history', name: 'student-history', component: StudentHistory, meta: { requiresAuth: true, role: 'student' } },
]

const router = createRouter({
  history: createWebHistory(),
  routes
})

// Navigation guard
router.beforeEach((to, from, next) => {
  const authStore = useAuthStore()
  
  if (to.meta.requiresAuth && !authStore.isAuthenticated) {
    next({ name: 'login', query: { redirect: to.fullPath } })
  } else if (to.meta.guest && authStore.isAuthenticated) {
    next({ name: `${authStore.user.role}-dashboard` })
  } else if (to.meta.role && authStore.user?.role !== to.meta.role) {
    next({ name: `${authStore.user.role}-dashboard` })
  } else {
    next()
  }
})

export default router
