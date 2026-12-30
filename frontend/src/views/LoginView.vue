<script setup lang="ts">
import { ref } from 'vue'
import { RouterLink, useRoute, useRouter } from 'vue-router'
import { authStore } from '@/stores/auth'

const router = useRouter()
const route = useRoute()

const phoneNumber = ref('')
const password = ref('')
const showPassword = ref(false)

const errorMessage = ref('')
const isSubmitting = ref(false)

// выполняем вход в аккаунт
async function handleLogin() {
  errorMessage.value = ''
  isSubmitting.value = true

  try {
    await authStore.login({
      phone_number: phoneNumber.value.trim(),
      password: password.value,
    })

    // возвращаем пользователя на страницу, с которой его перенаправили на вход
    const redirect = route.query.redirect
    const target =
      typeof redirect === 'string' &&
      redirect.startsWith('/') &&
      !redirect.startsWith('//')
        ? redirect
        : { name: 'profile' }

    await router.push(target)
  } catch (error) {
    errorMessage.value =
      error instanceof Error
        ? error.message
        : 'Не удалось войти в аккаунт'
  } finally {
    isSubmitting.value = false
  }
}
</script>

<template>
  <section class="login-page">
    <div class="login-container">
      <div class="login-intro">
        <span class="login-eyebrow">КОРПОРАТИВНЫЙ ПОРТАЛ</span>

        <h1>Вход в систему</h1>

        <p>
          Войдите в личный кабинет, чтобы получить доступ
          к контактам коллег, документам и рабочей информации.
        </p>
      </div>

      <div class="login-panel">
        <div class="login-panel__header">
          <h2>Авторизация</h2>

          <p>Введите данные своей учётной записи</p>
        </div>

        <form class="login-form" @submit.prevent="handleLogin">
          <label class="login-field">
            <span>Номер телефона</span>

            <input
              v-model="phoneNumber"
              type="tel"
              name="phone_number"
              autocomplete="tel"
              placeholder="+7 999 123-45-67"
              required
            />
          </label>

          <label class="login-field">
            <span>Пароль</span>

            <div class="login-password">
              <input
                v-model="password"
                :type="showPassword ? 'text' : 'password'"
                name="password"
                autocomplete="current-password"
                placeholder="Введите пароль"
                required
              />

              <button
                type="button"
                class="login-password__toggle"
                :aria-label="showPassword ? 'Скрыть пароль' : 'Показать пароль'"
                @click="showPassword = !showPassword"
              >
                {{ showPassword ? 'Скрыть' : 'Показать' }}
              </button>
            </div>
          </label>

          <p v-if="errorMessage" class="login-error" role="alert">
            {{ errorMessage }}
          </p>

          <button
            class="login-submit"
            type="submit"
            :disabled="isSubmitting"
          >
            {{ isSubmitting ? 'Входим...' : 'Войти в портал' }}
          </button>
        </form>

        <div class="login-panel__footer">
          <span>Нет учётной записи?</span>

          <RouterLink to="/register">
            Зарегистрироваться
          </RouterLink>
        </div>
      </div>
    </div>
  </section>
</template>

<style scoped lang="scss" src="../assets/styles/login.scss"></style>
