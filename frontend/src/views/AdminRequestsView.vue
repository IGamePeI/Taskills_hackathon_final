<script setup lang="ts">
import { computed, onMounted, ref } from 'vue'
import { RouterLink } from 'vue-router'
import { authApi } from '@/api/auth.api'
import { authStore } from '@/stores/auth'
import type { AuthUser } from '@/types/auth'

const requests = ref<AuthUser[]>([])
const isLoading = ref(true)
const isCheckingAccess = ref(true)
const errorMessage = ref('')
const actionError = ref('')
const actionId = ref<number | null>(null)
const actionType = ref<'approve' | 'reject' | null>(null)

const user = computed(() => authStore.user.value)
const isAdmin = computed(() => user.value?.role === 'admin')

// составляем ФИО в привычном порядке
function getFullName(requester: AuthUser): string {
  return [
    requester.last_name,
    requester.name,
    requester.patronymic,
  ]
    .filter(Boolean)
    .join(' ')
}

// формируем инициалы для аватара-заглушки
function getInitials(requester: AuthUser): string {
  return `${requester.last_name.charAt(0)}${requester.name.charAt(0)}`
}

// форматируем дату создания заявки
function formatDate(date: string | null | undefined): string {
  if (!date) return 'Не указана'

  const parsedDate = new Date(date)

  if (Number.isNaN(parsedDate.getTime())) return 'Не указана'

  return new Intl.DateTimeFormat('ru-RU', {
    day: 'numeric',
    month: 'long',
    year: 'numeric',
  }).format(parsedDate)
}

// загружаем заявки на регистрацию
async function loadRequests() {
  isLoading.value = true
  errorMessage.value = ''

  try {
    requests.value = await authApi.getPendingUsers()
  } catch (error) {
    errorMessage.value =
      error instanceof Error
        ? error.message
        : 'Не удалось загрузить заявки'
  } finally {
    isLoading.value = false
  }
}

// подтверждаем заявку и убираем её из списка
async function approveRequest(requester: AuthUser) {
  actionId.value = requester.id
  actionType.value = 'approve'
  actionError.value = ''

  try {
    await authApi.approveUser(requester.id)
    requests.value = requests.value.filter((item) => item.id !== requester.id)
  } catch (error) {
    actionError.value =
      error instanceof Error
        ? error.message
        : 'Не удалось подтвердить заявку'
  } finally {
    actionId.value = null
    actionType.value = null
  }
}

// отклоняем заявку и удаляем неподтверждённый аккаунт
async function rejectRequest(requester: AuthUser) {
  const isConfirmed = window.confirm(
    `Отклонить заявку ${getFullName(requester)}? Учётная запись будет удалена.`,
  )

  if (!isConfirmed) return

  actionId.value = requester.id
  actionType.value = 'reject'
  actionError.value = ''

  try {
    await authApi.deleteUser(requester.id)
    requests.value = requests.value.filter((item) => item.id !== requester.id)
  } catch (error) {
    actionError.value =
      error instanceof Error
        ? error.message
        : 'Не удалось отклонить заявку'
  } finally {
    actionId.value = null
    actionType.value = null
  }
}

onMounted(async () => {
  try {
    if (!user.value) {
      await authStore.fetchCurrentUser()
    }

    if (!isAdmin.value) {
      return
    }

    await loadRequests()
  } finally {
    isCheckingAccess.value = false
    isLoading.value = false
  }
})
</script>

<template>
  <section class="admin-requests-page">
    <div class="admin-requests-heading">
      <div>
        <span class="admin-requests-kicker">АДМИНИСТРИРОВАНИЕ</span>
        <h1>Заявки на регистрацию</h1>
        <p class="admin-requests-description">
          Подтвердите новые учётные записи, чтобы сотрудники получили доступ к порталу.
        </p>
      </div>

      <div v-if="isAdmin" class="admin-requests-count">
        <span class="admin-requests-count__number">{{ requests.length }}</span>
        <span class="admin-requests-count__label">ожидают одобрения</span>
      </div>
    </div>

    <div v-if="isCheckingAccess || isLoading" class="admin-requests-state">
      <span class="admin-requests-loader"></span>
      <p>Загружаем заявки...</p>
    </div>

    <div v-else-if="!isAdmin" class="admin-requests-state admin-requests-state--error">
      <h2>Доступ ограничен</h2>
      <p v-if="!user">
        Для просмотра заявок войдите в аккаунт администратора.
      </p>
      <p v-else>
        Раздел доступен только администраторам портала.
      </p>

      <RouterLink v-if="!user" to="/login" class="admin-requests-retry">
        Войти в аккаунт
      </RouterLink>
    </div>

    <div v-else-if="errorMessage" class="admin-requests-state admin-requests-state--error">
      <h2>Не удалось загрузить заявки</h2>
      <p>{{ errorMessage }}</p>
      <button type="button" class="admin-requests-retry" @click="loadRequests">
        Повторить загрузку
      </button>
    </div>

    <template v-else>
      <p
        v-if="actionError"
        class="admin-requests-message admin-requests-message--error"
        role="alert"
      >
        {{ actionError }}
      </p>

      <div v-if="requests.length === 0" class="admin-requests-state">
        <h2>Новых заявок нет</h2>
        <p>Все зарегистрированные пользователи уже подтверждены.</p>
      </div>

      <div v-else class="admin-requests-list">
        <article
          v-for="requester in requests"
          :key="requester.id"
          class="admin-request-card"
        >
          <div class="admin-request-card__person">
            <div class="admin-request-avatar">
              {{ getInitials(requester) }}
            </div>

            <div class="admin-request-card__identity">
              <h2>{{ getFullName(requester) }}</h2>
              <p>{{ requester.position || 'Должность не указана' }}</p>
            </div>
          </div>

          <div class="admin-request-card__details">
            <div class="admin-request-field">
              <span class="admin-request-field__label">Подразделение</span>
              <strong>{{ requester.subdivision || 'Не указано' }}</strong>
            </div>

            <div class="admin-request-field">
              <span class="admin-request-field__label">Email</span>
              <strong>{{ requester.email || 'Не указан' }}</strong>
            </div>

            <div class="admin-request-field">
              <span class="admin-request-field__label">Телефон</span>
              <strong>{{ requester.phone_number || 'Не указан' }}</strong>
            </div>

            <div class="admin-request-field">
              <span class="admin-request-field__label">Дата заявки</span>
              <strong>{{ formatDate(requester.created_at) }}</strong>
            </div>
          </div>

          <div class="admin-request-card__actions">
            <button
              type="button"
              class="admin-request-card__reject"
              :disabled="actionId !== null"
              @click="rejectRequest(requester)"
            >
              {{
                actionId === requester.id && actionType === 'reject'
                  ? 'Отклоняем...'
                  : 'Отклонить'
              }}
            </button>

            <button
              type="button"
              class="admin-request-card__approve"
              :disabled="actionId !== null"
              @click="approveRequest(requester)"
            >
              {{
                actionId === requester.id && actionType === 'approve'
                  ? 'Подтверждаем...'
                  : 'Подтвердить'
              }}
            </button>
          </div>
        </article>
      </div>
    </template>
  </section>
</template>

<style scoped lang="scss" src="../assets/styles/admin-requests.scss"></style>
