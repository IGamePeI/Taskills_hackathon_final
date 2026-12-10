<script setup lang="ts">
import { onMounted, onUnmounted, ref, watch } from 'vue'
import { RouterLink } from 'vue-router'
import { employeesApi } from '@/api/employees.api'
import type { Employee } from '@/types/employee'

const employees = ref<Employee[]>([])
const searchQuery = ref('')
const isLoading = ref(false)
const errorMessage = ref('')

let searchTimer: number | undefined
let currentController: AbortController | null = null

// загружаем сотрудников с учётом поискового запроса
async function loadEmployees() {
  currentController?.abort()

  const controller = new AbortController()
  currentController = controller

  isLoading.value = true
  errorMessage.value = ''

  try {
    employees.value = await employeesApi.getEmployees(searchQuery.value, controller.signal)
  } catch (error) {
    if (error instanceof Error && error.name === 'AbortError') {
      return
    }

    errorMessage.value =
      error instanceof Error ? error.message : 'Не удалось загрузить список сотрудников'
  } finally {
    if (currentController === controller) {
      isLoading.value = false
    }
  }
}

// составляем ФИО в привычном порядке
function getFullName(employee: Employee): string {
  return [employee.last_name, employee.name, employee.patronymic].filter(Boolean).join(' ')
}

// формируем инициалы для аватара-заглушки
function getInitials(employee: Employee): string {
  return `${employee.last_name.charAt(0)}${employee.name.charAt(0)}`
}

// задерживаем запрос, чтобы не отправлять его при каждом нажатии клавиши
watch(searchQuery, () => {
  window.clearTimeout(searchTimer)

  searchTimer = window.setTimeout(() => {
    loadEmployees()
  }, 400)
})

onMounted(() => {
  loadEmployees()
})

onUnmounted(() => {
  window.clearTimeout(searchTimer)
  currentController?.abort()
})
</script>

<template>
  <section class="employees-page">
    <div class="employees-heading">
      <div>
        <span class="employees-kicker">РАБОЧЕЕ ПРОСТРАНСТВО</span>
        <h1>Сотрудники</h1>
        <p class="employees-description">Найдите коллегу, узнайте его должность и подразделение.</p>
      </div>

      <div class="employees-count">
        <span class="employees-count__number">{{ employees.length }}</span>
        <span class="employees-count__label">найдено сотрудников</span>
      </div>
    </div>

    <div class="employees-search">
      <svg class="employees-search__icon" viewBox="0 0 24 24" fill="none" aria-hidden="true">
        <circle cx="10.8" cy="10.8" r="6.8" stroke="currentColor" stroke-width="1.7" />
        <path d="m16 16 4.5 4.5" stroke="currentColor" stroke-width="1.7" stroke-linecap="round" />
      </svg>

      <input
        v-model="searchQuery"
        type="search"
        placeholder="Поиск по ФИО, должности или подразделению"
        aria-label="Поиск сотрудников"
      />

      <button
        v-if="searchQuery"
        class="employees-search__clear"
        type="button"
        aria-label="Очистить поиск"
        @click="searchQuery = ''"
      >
        Очистить
      </button>
    </div>

    <div class="employees-list">
      <div class="employees-list__header">
        <span>СОТРУДНИК</span>
        <span>ПОДРАЗДЕЛЕНИЕ</span>
        <span>ДОЛЖНОСТЬ</span>
      </div>

      <div v-if="isLoading" class="employees-state">
        <span class="employees-loader"></span>
        <p>Загружаем список сотрудников...</p>
      </div>

      <div v-else-if="errorMessage" class="employees-state employees-state--error">
        <h2>Не удалось загрузить сотрудников</h2>
        <p>{{ errorMessage }}</p>
        <button type="button" class="employees-retry" @click="loadEmployees">
          Повторить загрузку
        </button>
      </div>

      <div v-else-if="employees.length === 0" class="employees-state">
        <h2>
          {{ searchQuery ? 'Ничего не найдено' : 'Список пока пуст' }}
        </h2>
        <p>
          {{
            searchQuery
              ? 'Попробуйте изменить поисковый запрос.'
              : 'В справочнике пока нет сотрудников.'
          }}
        </p>
      </div>

      <RouterLink
        v-for="employee in employees"
        v-else
        :key="employee.id"
        :to="{ name: 'employee', params: { id: employee.id } }"
        class="employee-row"
      >
        <div class="employee-row__person">
          <div class="employee-avatar">
            {{ getInitials(employee) }}
          </div>

          <span class="employee-row__name">
            {{ getFullName(employee) }}
          </span>
        </div>

        <span class="employee-row__department">
          {{ employee.subdivision || 'Не указано' }}
        </span>

        <span class="employee-row__position">
          {{ employee.position || 'Не указана' }}
        </span>
      </RouterLink>
    </div>
  </section>
</template>

<style scoped lang="scss" src="../assets/styles/employees.scss"></style>
