<script setup lang="ts">
import { computed, onBeforeUnmount, watch, ref } from 'vue'
import { RouterLink, useRoute, useRouter } from 'vue-router'
import { authStore } from '@/stores/auth'

const router = useRouter()
const route = useRoute()

const menuOpen = ref(false)

// получаем состояние авторизации из общего хранилища
const isAuthenticated = authStore.isAuthenticated
const isLoading = authStore.isLoading

const navigation = computed(() => {
  const items = [
    { label: 'Главная', to: '/' },
    { label: 'Сотрудники', to: '/employees' },
    { label: 'График отпусков', to: '/vacations' },
    { label: 'Документы', to: '/documents' },
    { label: 'Справка', to: '/wiki' },
  ]

  if (authStore.user.value?.role === 'admin') {
    items.push({ label: 'Заявки', to: '/admin/requests' })
  }

  return items
})

function closeMenu() {
  menuOpen.value = false
}

function handleEscape(event: KeyboardEvent) {
  if (event.key === 'Escape') closeMenu()
}

// выходим из аккаунта
async function handleLogout() {
  closeMenu()

  try {
    await authStore.logout()
  } catch (error) {
    console.error('Не удалось выполнить запрос выхода:', error)
  } finally {
    // если пользователь находился в личном кабинете или админ-разделе, возвращаем его на главную
    if (['/profile', '/admin/requests'].includes(route.path)) {
      await router.push('/')
    }
  }
}

watch(menuOpen, (isOpen) => {
  if (isOpen) {
    document.body.style.overflow = 'hidden'
    window.addEventListener('keydown', handleEscape)
  } else {
    document.body.style.overflow = ''
    window.removeEventListener('keydown', handleEscape)
  }
})

onBeforeUnmount(() => {
  document.body.style.overflow = ''
  window.removeEventListener('keydown', handleEscape)
})
</script>

<template>
  <header class="site-header">
    <div class="header-top">
      <RouterLink class="brand" to="/" aria-label="Taskills — главная" @click="closeMenu">
        <span class="brand-mark" aria-hidden="true">
          <span class="brand-mark__tile"></span>
          <span class="brand-mark__letter">t</span>
        </span>
        <span class="brand-name">taskills</span>
      </RouterLink>

      <!-- кнопки для компьютера -->
      <div v-if="!isLoading" class="header-utilities">
        <template v-if="isAuthenticated">
          <RouterLink class="utility-pill" to="/profile">
            Личный кабинет
          </RouterLink>

          <button
            class="utility-pill utility-pill--green"
            type="button"
            @click="handleLogout"
          >
            Выйти
          </button>
        </template>

        <template v-else>
          <RouterLink class="utility-pill" to="/register">
            Регистрация
          </RouterLink>

          <RouterLink class="utility-pill utility-pill--green" to="/login">
            Вход
          </RouterLink>
        </template>
      </div>

      <button
        class="menu-toggle"
        type="button"
        :aria-expanded="menuOpen"
        aria-label="Открыть меню"
        aria-controls="mobile-navigation"
        @click="menuOpen = !menuOpen"
      >
        <span></span>
        <span></span>
      </button>
    </div>

    <nav class="navigation-wrap" aria-label="Основная навигация">
      <RouterLink
        v-for="item in navigation"
        :key="item.to"
        :to="item.to"
        class="navigation-link"
        exact-active-class="navigation-link--active"
      >
        {{ item.label }}
      </RouterLink>
    </nav>
  </header>

  <Teleport to="body">
    <Transition name="drawer">
      <div v-if="menuOpen" class="mobile-menu-layer">
        <button
          class="mobile-menu-backdrop"
          type="button"
          aria-label="Закрыть меню"
          @click="closeMenu"
        ></button>

        <aside
          id="mobile-navigation"
          class="mobile-drawer"
          aria-label="Мобильная навигация"
          aria-modal="true"
          role="dialog"
        >
          <div class="mobile-drawer__header">
            <RouterLink class="brand" to="/" @click="closeMenu">
              <span class="brand-mark" aria-hidden="true">
                <span class="brand-mark__tile"></span>
                <span class="brand-mark__letter">t</span>
              </span>
              <span class="brand-name">taskills</span>
            </RouterLink>

            <button
              class="mobile-drawer__close"
              type="button"
              aria-label="Закрыть меню"
              @click="closeMenu"
            >
              &times;
            </button>
          </div>

          <nav class="mobile-drawer__nav" aria-label="Мобильная навигация">
            <RouterLink
              v-for="item in navigation"
              :key="item.to"
              :to="item.to"
              class="mobile-drawer__link"
              exact-active-class="mobile-drawer__link--active"
              @click="closeMenu"
            >
              {{ item.label }}
              <span aria-hidden="true">→</span>
            </RouterLink>
          </nav>

          <!-- кнопки авторизации для телефона -->
          <div v-if="!isLoading" class="mobile-drawer__footer">
            <template v-if="isAuthenticated">
              <RouterLink
                class="utility-pill utility-pill--green"
                to="/profile"
                @click="closeMenu"
              >
                Личный кабинет
              </RouterLink>

              <button
                class="utility-pill utility-pill--muted"
                type="button"
                @click="handleLogout"
              >
                Выйти
              </button>
            </template>

            <template v-else>
              <RouterLink
                class="utility-pill utility-pill--green"
                to="/login"
                @click="closeMenu"
              >
                Вход
              </RouterLink>

              <RouterLink
                class="mobile-register"
                to="/register"
                @click="closeMenu"
              >
                Регистрация
              </RouterLink>
            </template>
          </div>
        </aside>
      </div>
    </Transition>
  </Teleport>
</template>

<style scoped lang="scss" src="./AppHeader.scss"></style>
