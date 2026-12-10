<script setup lang="ts">
import { ref } from 'vue'
import { RouterLink, useRouter } from 'vue-router'
import { authStore } from '@/stores/auth'

const router = useRouter()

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

    await router.push({ name: 'profile' })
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
  <main class="auth-page">
    <aside class="auth-aside">
      <RouterLink to="/" class="auth-brand">
        <span class="auth-brand__icon">t</span>
        <span>taskills</span>
      </RouterLink>

      <div class="auth-aside__content">
        <span class="auth-eyebrow">
          ЕДИНОЕ ПРОСТРАНСТВО КОМАНДЫ
        </span>

        <h1>
          Всё важное<br />
          для работы<br />
          <span>в одном месте</span>
        </h1>

        <p>
          Коллеги, документы, графики и справочная
          информация — теперь всегда под рукой
        </p>

        <div class="auth-decoration">
          <div class="auth-decoration__card">
            <span class="auth-decoration__icon">✳</span>

            <div>
              <strong>Команда рядом</strong>
              <span>Найдите нужного коллегу</span>
            </div>

            <span class="auth-decoration__status"></span>
          </div>

          <div class="auth-decoration__tags">
            <span>Сотрудники</span>
            <span>Документы</span>
            <span>Календарь</span>
          </div>
        </div>
      </div>
    </aside>

    <section class="auth-main">
      <div class="auth-form-wrap">
        <span class="auth-eyebrow auth-eyebrow--green">
          С ВОЗВРАЩЕНИЕМ
        </span>

        <h2>Войти в аккаунт</h2>

        <p class="auth-subtitle">
          Введите данные, чтобы продолжить работу
        </p>

        <form class="auth-form" @submit.prevent="handleLogin">
          <label class="auth-field">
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

          <label class="auth-field">
            <span>Пароль</span>

            <div class="auth-password">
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
                class="auth-password__toggle"
                :aria-label="showPassword ? 'Скрыть пароль' : 'Показать пароль'"
                @click="showPassword = !showPassword"
              >
                {{ showPassword ? 'Скрыть' : 'Показать' }}
              </button>
            </div>
          </label>

          <p
            v-if="errorMessage"
            class="auth-error"
            role="alert"
          >
            {{ errorMessage }}
          </p>

          <button
            class="auth-submit"
            type="submit"
            :disabled="isSubmitting"
          >
            {{ isSubmitting ? 'Входим...' : 'Войти в портал' }}
          </button>
        </form>

        <p class="auth-switch">
          Впервые здесь?

          <RouterLink to="/register">
            Зарегистрироваться
          </RouterLink>
        </p>
      </div>
    </section>
  </main>
</template>

<style lang="scss" src="../assets/styles/login.scss"></style>
