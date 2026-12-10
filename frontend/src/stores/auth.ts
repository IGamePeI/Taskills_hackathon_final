import { ref, computed } from 'vue'
import { authApi } from '@/api/auth.api'
import type { AuthUser, LoginData, RegisterData } from '@/types/auth'

// храним данные пользователя в общем состоянии приложения
const user = ref<AuthUser | null>(null)

// определяем, авторизован ли пользователь
const isAuthenticated = computed(() => user.value !== null)

// проверяем, загружаются ли данные
const isLoading = ref(false)

export const authStore = {
  user,
  isAuthenticated,
  isLoading,

  // загружаем данные текущего пользователя
  async fetchCurrentUser(): Promise<void> {
    try {
      isLoading.value = true
      user.value = await authApi.getCurrentUser()
    } catch {
      user.value = null
    } finally {
      isLoading.value = false
    }
  },

  // выполняем вход и получаем данные пользователя
  async login(data: LoginData): Promise<void> {
    isLoading.value = true

    try {
      await authApi.login(data)
      user.value = await authApi.getCurrentUser()
    } finally {
      isLoading.value = false
    }
  },

  // регистрируем пользователя и автоматически выполняем вход
  async register(data: RegisterData): Promise<void> {
    isLoading.value = true

    try {
      await authApi.register(data)
      await authApi.login({
        phone_number: data.phone_number,
        password: data.password,
      })

      user.value = await authApi.getCurrentUser()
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
      isLoading.value = false
    }
  },
}
