import { createRouter, createWebHistory } from 'vue-router'
import { authStore } from '@/stores/auth'
import HomeView from '@/views/HomeView.vue'

import LoginView from '@/views/LoginView.vue'
import RegisterView from '@/views/RegisterView.vue'
import ProfileView from '@/views/ProfileView.vue'

import EmployeesView from '@/views/EmployeesView.vue'
import EmployeeView from '@/views/EmployeeView.vue'

import VacationsView from '@/views/VacationsView.vue'

import DocumentsView from '@/views/DocumentsView.vue'

import WikiView from '@/views/WikiView.vue'
import ArticleView from '@/views/ArticleView.vue'

import AdminRequestsView from '@/views/AdminRequestsView.vue'

// описываем метаданные маршрутов для проверки доступа
declare module 'vue-router' {
  interface RouteMeta {
    requiresAuth?: boolean
    requiresAdmin?: boolean
  }
}

const router = createRouter({
  history: createWebHistory(import.meta.env.BASE_URL),
  routes: [
    { path: '/', 
      name: 'home', 
      component: HomeView 
    },
    {
      path: '/login',
      name: 'login',
      component: LoginView,
    },
    {
      path: '/register',
      name: 'register',
      component: RegisterView,
    },
    {
      path: '/profile',
      name: 'profile',
      component: ProfileView,
      meta: { requiresAuth: true },
    },
    {
      path: '/employees',
      name: 'employees',
      component: EmployeesView,
      meta: { requiresAuth: true },
    },
    {
      path: '/employees/:id',
      name: 'employee',
      component: EmployeeView,
      meta: { requiresAuth: true },
    },
    {
      path: '/vacations',
      name: 'vacations',
      component: VacationsView,
      meta: { requiresAuth: true },
    },
    {
      path: '/documents',
      name: 'documents',
      component: DocumentsView,
      meta: { requiresAuth: true },
    },
    {
      path: '/wiki',
      name: 'wiki',
      component: WikiView,
      meta: { requiresAuth: true },
    },
    {
      path: '/wiki/:id',
      name: 'article',
      component: ArticleView,
      meta: { requiresAuth: true },
    },
    {
      path: '/admin/requests',
      name: 'admin-requests',
      component: AdminRequestsView,
      meta: { requiresAuth: true, requiresAdmin: true },
    },
  ],
})

// не пускаем неавторизованных пользователей на защищённые страницы
router.beforeEach(async (to) => {
  if (!to.meta.requiresAuth) return true

  await authStore.ensureInitialized()

  if (!authStore.isAuthenticated.value) {
    return {
      name: 'login',
      query: { redirect: to.fullPath },
    }
  }

  if (to.meta.requiresAdmin && authStore.user.value?.role !== 'admin') {
    return { name: 'home' }
  }

  return true
})

export default router
