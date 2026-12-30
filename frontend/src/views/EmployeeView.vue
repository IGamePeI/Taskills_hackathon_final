<script setup lang="ts">
import { computed, ref, watch } from 'vue'
import { RouterLink, useRoute } from 'vue-router'
import { employeesApi } from '@/api/employees.api'
import type { EmployeeProfile } from '@/types/employee'

const route = useRoute()

const employee = ref<EmployeeProfile | null>(null)
const isLoading = ref(true)
const errorMessage = ref('')

let currentController: AbortController | null = null

// составляем ФИО в привычном порядке
const fullName = computed(() => {
  if (!employee.value) return ''

  return [
    employee.value.last_name,
    employee.value.name,
    employee.value.patronymic,
  ]
    .filter(Boolean)
    .join(' ')
})

// формируем инициалы для аватара
const initials = computed(() => {
  if (!employee.value) return ''

  return `${employee.value.last_name.charAt(0)}${employee.value.name.charAt(0)}`
})

// загружаем данные сотрудника
async function loadEmployee() {
  currentController?.abort()

  const controller = new AbortController()
  currentController = controller

  employee.value = null
  errorMessage.value = ''
  isLoading.value = true

  const id = Number(route.params.id)

  if (!Number.isInteger(id) || id <= 0) {
    errorMessage.value = 'Некорректный идентификатор сотрудника'
    isLoading.value = false
    return
  }

  try {
    employee.value = await employeesApi.getEmployeeById(
      id,
      controller.signal,
    )

    if (!employee.value) {
      errorMessage.value = 'Сотрудник не найден'
    }
  } catch (error) {
    if (error instanceof Error && error.name === 'AbortError') {
      return
    }

    errorMessage.value =
      error instanceof Error
        ? error.message
        : 'Не удалось загрузить информацию о сотруднике'
  } finally {
    if (currentController === controller) {
      isLoading.value = false
    }
  }
}

// загружаем профиль при открытии страницы и изменении id
watch(() => route.params.id, loadEmployee, { immediate: true })
</script>

<template>
  <section class="employee-profile">
    <RouterLink to="/employees" class="employee-profile__back">
      К списку сотрудников
    </RouterLink>

    <div v-if="isLoading" class="employee-profile__state">
      <span class="employee-profile__loader"></span>
      <p>Загружаем профиль сотрудника...</p>
    </div>

    <div v-else-if="errorMessage" class="employee-profile__state">
      <h1>Не удалось открыть профиль</h1>
      <p>{{ errorMessage }}</p>

      <button
        type="button"
        class="employee-profile__retry"
        @click="loadEmployee"
      >
        Повторить загрузку
      </button>
    </div>

    <template v-else-if="employee">
      <div class="employee-profile__heading">
        <span class="employee-profile__kicker">
          СПРАВОЧНИК СОТРУДНИКОВ
        </span>

        <div class="employee-profile__main">
          <div class="employee-profile__avatar">
            {{ initials }}
          </div>

          <div class="employee-profile__identity">
            <h1>{{ fullName }}</h1>
            <p>{{ employee.position || 'Должность не указана' }}</p>
          </div>
        </div>

        <span class="employee-profile__status">
          Сотрудник компании
        </span>
      </div>

      <div class="employee-profile__content">
        <section class="employee-card">
          <div class="employee-card__heading">
            <span class="employee-card__number">01</span>
            <h2>Основная информация</h2>
          </div>

          <div class="employee-card__fields">
            <div class="employee-field">
              <span class="employee-field__label">Фамилия</span>
              <strong>{{ employee.last_name || 'Не указана' }}</strong>
            </div>

            <div class="employee-field">
              <span class="employee-field__label">Имя</span>
              <strong>{{ employee.name || 'Не указано' }}</strong>
            </div>

            <div class="employee-field">
              <span class="employee-field__label">Отчество</span>
              <strong>{{ employee.patronymic || 'Не указано' }}</strong>
            </div>

            <div class="employee-field">
              <span class="employee-field__label">Идентификатор</span>
              <strong>#{{ employee.id }}</strong>
            </div>
          </div>
        </section>

        <section class="employee-card">
          <div class="employee-card__heading">
            <span class="employee-card__number">02</span>
            <h2>Рабочая информация</h2>
          </div>

          <div class="employee-card__fields">
            <div class="employee-field">
              <span class="employee-field__label">Должность</span>
              <strong>{{ employee.position || 'Не указана' }}</strong>
            </div>

            <div class="employee-field">
              <span class="employee-field__label">Подразделение</span>
              <strong>{{ employee.subdivision || 'Не указано' }}</strong>
            </div>

            <div class="employee-field">
              <span class="employee-field__label">Роль в системе</span>
              <strong>
                {{ employee.role === 'admin' ? 'Администратор' : 'Сотрудник' }}
              </strong>
            </div>
          </div>
        </section>

        <section class="employee-card employee-card--contacts">
          <div class="employee-card__heading">
            <span class="employee-card__number">03</span>
            <h2>Контактная информация</h2>
          </div>

          <div class="employee-card__fields">
            <div class="employee-field">
              <span class="employee-field__label">Email</span>
              <a
                v-if="employee?.email"
                class="employee-field__link"
                :href="`mailto:${employee.email}`"
              >
                {{ employee.email }}
              </a>
              <strong v-else>Не указан</strong>
            </div>

            <div class="employee-field">
              <span class="employee-field__label">Телефон</span>
              <a
                v-if="employee?.phone_number"
                class="employee-field__link"
                :href="`tel:${employee.phone_number}`"
              >
                {{ employee.phone_number }}
              </a>
              <strong v-else>Не указан</strong>
            </div>
          </div>
        </section>
      </div>
    </template>
  </section>
</template>

<style scoped lang="scss" src="../assets/styles/employee.scss"></style>
