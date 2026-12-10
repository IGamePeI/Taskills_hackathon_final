import { createRouter, createWebHistory } from 'vue-router'
import HomeView from '@/views/HomeView.vue'

import EmployeesView from '@/views/EmployeesView.vue'
import EmployeeView from '@/views/EmployeeView.vue'

import VacationsView from '@/views/VacationsView.vue'

import DocumentsView from '@/views/DocumentsView.vue'

import WikiView from '@/views/WikiView.vue'
import ArticleView from '@/views/ArticleView.vue'

const router = createRouter({
  history: createWebHistory(import.meta.env.BASE_URL),
  routes: [
    { path: '/', name: 'home', component: HomeView },

    {
      path: '/employees',
      name: 'employees',
      component: EmployeesView,
    },
    {
      path: '/employees/:id',
      name: 'employee',
      component: EmployeeView,
    },
    {
      path: '/vacations',
      name: 'vacations',
      component: VacationsView,
    },
    {
      path: '/documents',
      name: 'documents',
      component: DocumentsView,
    },
    {
      path: '/wiki',
      name: 'wiki',
      component: WikiView,
    },
    {
      path: '/wiki/:id',
      name: 'article',
      component: ArticleView,
    },
  ],
})

export default router
