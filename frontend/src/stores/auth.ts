import { ref, computed } from 'vue'
import { authApi } from '@/api/auth.api'
import type { AuthUser, LoginData, RegisterData } from '@/types/auth'

// храним данные пользователя в общем состоянии приложения
const user = ref<AuthUser | null>(null)

// определяем, авторизован ли пользователь
const isAuthenticated = computed(() => user.value !== null)

// проверяем, загружаются ли данные
const isLoading = ref(false)

// отмечаем, что сессия уже проверена при старте приложения
const isInitialized = ref(false)
let initPromise: Promise<void> | null = null

async function fetchCurrentUser(): Promise<void> {
  try {
    isLoading.value = true
    user.value = await authApi.getCurrentUser()
  } catch {
    user.value = null
  } finally {
    isLoading.value = false
  }
}

export const authStore = {
  user,
  isAuthenticated,
  isLoading,
  isInitialized,

  fetchCurrentUser,

  // однократно проверяем сессию перед переходом по защищённым маршрутам
  async ensureInitialized(): Promise<void> {
    if (isInitialized.value) return

    if (!initPromise) {
      initPromise = fetchCurrentUser().finally(() => {
        isInitialized.value = true
        initPromise = null
      })
    }

    await initPromise
  },

  // выполняем вход и получаем данные пользователя
  async login(data: LoginData): Promise<void> {
    isLoading.value = true

    try {
      await authApi.login(data)
      user.value = await authApi.getCurrentUser()
      isInitialized.value = true
    } finally {
      isLoading.value = false
    }
  },

  // регистрируем пользователя; первый администратор входит сразу, остальные ждут одобрения
  async register(data: RegisterData): Promise<AuthUser> {
    isLoading.value = true

    try {
      const createdUser = await authApi.register(data)

      if (createdUser.is_approved) {
        await authApi.login({
          phone_number: data.phone_number,
          password: data.password,
        })

        user.value = await authApi.getCurrentUser()
        isInitialized.value = true
      }

      return createdUser
    } finally {
      isLoading.value = false
    }
  },

  // завершаем пользовательскую сессию
  async logout(): Promise<void> {
    isLoading.value = true

    try {
      await authApi.logout()
    } finally {
      user.value = null
      isInitialized.value = true
      isLoading.value = false
    }
  },
}
