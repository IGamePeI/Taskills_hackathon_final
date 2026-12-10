import { createRouter, createWebHistory } from 'vue-router'
import HomeView from '@/views/HomeView.vue'
import SectionView from '@/views/SectionView.vue'
import EmployeesView from '@/views/EmployeesView.vue'
import EmployeeView from '@/views/EmployeeView.vue'

const router = createRouter({
  history: createWebHistory(import.meta.env.BASE_URL),
  routes: [
    { path: '/', name: 'home', component: HomeView },

    {
      path: '/employees',
      name: 'employees',
      component: EmployeesView,
      meta: {
        title: 'Справочник сотрудников',
        description: 'Контакты, должности и подразделения коллег компании.',
      },
    },
    {
      path: '/employees/:id',
      name: 'employee',
      component: EmployeeView,
      meta: {
        title: 'Профиль сотрудника',
      },
    },
    {
      path: '/vacations',
      name: 'vacations',
      component: SectionView,
      meta: {
        title: 'График отпусков',
        description: 'Календарь отпусков и планирование отсутствий команды.',
      },
    },
    {
      path: '/documents',
      name: 'documents',
      component: SectionView,
      meta: {
        title: 'Каталог документов',
        description: 'Внутренние регламенты, инструкции и рабочие шаблоны.',
      },
    },
    {
      path: '/reference',
      name: 'reference',
      component: SectionView,
      meta: {
        title: 'Справочная информация',
        description: 'Ответы на вопросы и полезная информация о компании.',
      },
    },
    { path: '/:pathMatch(.*)*', redirect: '/' },
  ],
})

export default router
