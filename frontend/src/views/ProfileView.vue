<script setup lang="ts">
import { computed } from 'vue'
import { RouterLink } from 'vue-router'
import { authStore } from '@/stores/auth'

const user = computed(() => authStore.user.value)
const isLoading = computed(() => authStore.isLoading.value)

// составляем ФИО в привычном порядке
const fullName = computed(() => {
  if (!user.value) return ''

  return [
    user.value.last_name,
    user.value.name,
    user.value.patronymic,
  ]
    .filter(Boolean)
    .join(' ')
})

// формируем инициалы для аватара
const initials = computed(() => {
  if (!user.value) return ''

  return `${user.value.last_name.charAt(0)}${user.value.name.charAt(0)}`
})

// переводим роль пользователя на русский
const roleLabel = computed(() => {
  if (!user.value) return ''

  return user.value.role === 'admin' ? 'Администратор' : 'Сотрудник'
})

// форматируем дату
function formatDate(date: string | null | undefined): string {
  if (!date) return 'Не указана'

  const parsedDate = /^\d{4}-\d{2}-\d{2}$/.test(date)
    ? new Date(`${date}T00:00:00`)
    : new Date(date)

  if (Number.isNaN(parsedDate.getTime())) return 'Не указана'

  return new Intl.DateTimeFormat('ru-RU', {
    day: 'numeric',
    month: 'long',
    year: 'numeric',
  }).format(parsedDate)
}
</script>

<template>
  <section class="employee-profile">
    <RouterLink to="/" class="employee-profile__back">
      На главную
    </RouterLink>

    <div v-if="isLoading" class="employee-profile__state">
      <span class="employee-profile__loader"></span>
      <p>Загружаем профиль...</p>
    </div>

    <div v-else-if="!user" class="employee-profile__state">
      <h1>Профиль недоступен</h1>
      <p>Для просмотра личного профиля необходимо войти в аккаунт.</p>

      <RouterLink to="/login" class="employee-profile__retry">
        Войти в аккаунт
      </RouterLink>
    </div>

    <template v-else>
      <div class="employee-profile__heading">
        <span class="employee-profile__kicker">
          ЛИЧНЫЙ КАБИНЕТ
        </span>

        <div class="employee-profile__main">
          <div class="employee-profile__avatar">
            {{ initials }}
          </div>

          <div class="employee-profile__identity">
            <h1>{{ fullName }}</h1>
            <p>{{ user.position || 'Должность не указана' }}</p>
          </div>
        </div>

        <span class="employee-profile__status">
          Мой профиль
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
              <strong>{{ user.last_name || 'Не указана' }}</strong>
            </div>

            <div class="employee-field">
              <span class="employee-field__label">Имя</span>
              <strong>{{ user.name || 'Не указано' }}</strong>
            </div>

            <div class="employee-field">
              <span class="employee-field__label">Отчество</span>
              <strong>{{ user.patronymic || 'Не указано' }}</strong>
            </div>

            <div class="employee-field">
              <span class="employee-field__label">Дата рождения</span>
              <strong>{{ formatDate(user.birth_date) }}</strong>
            </div>

            <div class="employee-field">
              <span class="employee-field__label">Идентификатор</span>
              <strong>#{{ user.id }}</strong>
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
              <strong>{{ user.position || 'Не указана' }}</strong>
            </div>

            <div class="employee-field">
              <span class="employee-field__label">Подразделение</span>
              <strong>{{ user.subdivision || 'Не указано' }}</strong>
            </div>

            <div class="employee-field">
              <span class="employee-field__label">Роль в системе</span>
              <strong>{{ roleLabel }}</strong>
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
              <strong>{{ user.email || 'Не указан' }}</strong>
            </div>

            <div class="employee-field">
              <span class="employee-field__label">Телефон</span>
              <strong>{{ user.phone_number || 'Не указан' }}</strong>
            </div>
          </div>
        </section>
      </div>
    </template>
  </section>
</template>

<style scoped lang="scss" src="../assets/styles/employee.scss"></style>