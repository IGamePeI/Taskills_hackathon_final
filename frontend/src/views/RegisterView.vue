<script setup lang="ts">
import { ref } from 'vue'
import { RouterLink, useRouter } from 'vue-router'
import { authStore } from '@/stores/auth'

const router = useRouter()

const name = ref('')
const lastName = ref('')
const patronymic = ref('')
const email = ref('')
const phoneNumber = ref('')
const position = ref('')
const subdivision = ref('')
const birthDate = ref('')
const password = ref('')
const confirmPassword = ref('')

const showPassword = ref(false)
const errorMessage = ref('')
const isSubmitting = ref(false)
const registrationSubmitted = ref(false)

// регистрируем нового пользователя
async function handleRegister() {
  errorMessage.value = ''

  if (password.value !== confirmPassword.value) {
    errorMessage.value = 'Пароли не совпадают'
    return
  }

  isSubmitting.value = true

  try {
    const createdUser = await authStore.register({
      name: name.value.trim(),
      last_name: lastName.value.trim(),
      patronymic: patronymic.value.trim(),
      email: email.value.trim(),
      phone_number: phoneNumber.value.trim(),
      password: password.value,
      position: position.value.trim(),
      subdivision: subdivision.value.trim(),
      birth_date: birthDate.value || null,
    })

    // первый пользователь сразу получает роль администратора и входит в систему
    if (createdUser.is_approved) {
      await router.push({ name: 'profile' })
      return
    }

    registrationSubmitted.value = true
  } catch (error) {
    errorMessage.value =
      error instanceof Error
        ? error.message
        : 'Не удалось создать аккаунт'
  } finally {
    isSubmitting.value = false
  }
}
</script>

<template>
  <section class="register-page">
    <div class="register-container">
      <div v-if="registrationSubmitted" class="register-card">
        <div class="register-success" role="status">
          <span class="register-eyebrow">ЗАЯВКА ОТПРАВЛЕНА</span>

          <h2>Ожидайте подтверждения</h2>

          <p>
            Аккаунт создан. Администратор проверит заявку и откроет
            доступ к порталу. После этого вы сможете войти со своим
            номером телефона и паролем.
          </p>

          <RouterLink class="register-success__link" to="/login">
            Перейти ко входу
          </RouterLink>
        </div>
      </div>

      <template v-else>
        <div class="register-heading">
          <span class="register-eyebrow">КОРПОРАТИВНЫЙ ПОРТАЛ</span>

          <h1>Создание аккаунта</h1>

          <p>
            Заполните данные, чтобы получить доступ
            к рабочему пространству компании.
          </p>
        </div>

        <div class="register-card">
        <div class="register-card__heading">
          <h2>Личные данные</h2>

          <p>
            Укажите информацию о себе и рабочем месте.
          </p>
        </div>

        <form class="register-form" @submit.prevent="handleRegister">
          <div class="register-form__section">
            <h3 class="register-form__title">
              Персональная информация
            </h3>

            <div class="register-form__grid">
              <label class="register-field">
                <span>Фамилия <b>*</b></span>

                <input
                  v-model="lastName"
                  type="text"
                  name="last_name"
                  autocomplete="family-name"
                  placeholder="Иванов"
                  required
                />
              </label>

              <label class="register-field">
                <span>Имя <b>*</b></span>

                <input
                  v-model="name"
                  type="text"
                  name="name"
                  autocomplete="given-name"
                  placeholder="Иван"
                  required
                />
              </label>

              <label class="register-field">
                <span>Отчество <b>*</b></span>

                <input
                  v-model="patronymic"
                  type="text"
                  name="patronymic"
                  placeholder="Иванович"
                  required
                />
              </label>

              <label class="register-field">
                <span>Дата рождения</span>

                <input
                  v-model="birthDate"
                  type="date"
                  name="birth_date"
                  autocomplete="bday"
                />
              </label>
            </div>
          </div>

          <div class="register-form__section">
            <h3 class="register-form__title">
              Контактная информация
            </h3>

            <div class="register-form__grid">
              <label class="register-field">
                <span>Email <b>*</b></span>

                <input
                  v-model="email"
                  type="email"
                  name="email"
                  autocomplete="email"
                  placeholder="example@mail.com"
                  required
                />
              </label>

              <label class="register-field">
                <span>Номер телефона <b>*</b></span>

                <input
                  v-model="phoneNumber"
                  type="tel"
                  name="phone_number"
                  autocomplete="tel"
                  placeholder="+7 999 123-45-67"
                  required
                />
              </label>
            </div>
          </div>

          <div class="register-form__section">
            <h3 class="register-form__title">
              Рабочая информация
            </h3>

            <div class="register-form__grid">
              <label class="register-field">
                <span>Должность <b>*</b></span>

                <input
                  v-model="position"
                  type="text"
                  name="position"
                  placeholder="Менеджер"
                  required
                />
              </label>

              <label class="register-field">
                <span>Подразделение <b>*</b></span>

                <input
                  v-model="subdivision"
                  type="text"
                  name="subdivision"
                  placeholder="Отдел разработки"
                  required
                />
              </label>
            </div>
          </div>

          <div class="register-form__section">
            <h3 class="register-form__title">
              Безопасность аккаунта
            </h3>

            <div class="register-form__grid">
              <label class="register-field">
                <span>Пароль <b>*</b></span>

                <div class="register-password">
                  <input
                    v-model="password"
                    :type="showPassword ? 'text' : 'password'"
                    name="password"
                    autocomplete="new-password"
                    placeholder="Придумайте пароль"
                    required
                  />
                </div>
              </label>

              <label class="register-field">
                <span>Повторите пароль <b>*</b></span>

                <div class="register-password">
                  <input
                    v-model="confirmPassword"
                    :type="showPassword ? 'text' : 'password'"
                    name="confirm_password"
                    autocomplete="new-password"
                    placeholder="Повторите пароль"
                    required
                  />
                </div>
              </label>
            </div>

            <label class="register-show-password">
              <input
                v-model="showPassword"
                type="checkbox"
              />

              <span>Показать пароли</span>
            </label>
          </div>

          <p
            v-if="errorMessage"
            class="register-error"
            role="alert"
          >
            {{ errorMessage }}
          </p>

          <div class="register-form__actions">
            <button
              class="register-submit"
              type="submit"
              :disabled="isSubmitting"
            >
              {{ isSubmitting ? 'Создаём аккаунт...' : 'Создать аккаунт' }}
            </button>

            <p class="register-login">
              Уже зарегистрированы?

              <RouterLink to="/login">
                Войти в аккаунт
              </RouterLink>
            </p>
          </div>
        </form>
        </div>

        <p class="register-note">
          Поля, отмеченные <b>*</b>, обязательны для заполнения.
        </p>
      </template>
    </div>
  </section>
</template>

<style scoped lang="scss" src="../assets/styles/register.scss"></style>
