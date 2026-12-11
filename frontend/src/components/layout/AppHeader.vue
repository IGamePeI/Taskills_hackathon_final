<script setup lang="ts">
import { onBeforeUnmount, watch, ref } from 'vue'
import { RouterLink } from 'vue-router'

const menuOpen = ref(false)

const navigation = [
  { label: 'Главная', to: '/' },
  { label: 'Сотрудники', to: '/employees' },
  { label: 'График отпусков', to: '/vacations' },
  { label: 'Документы', to: '/documents' },
  { label: 'Справка', to: '/wiki' },
]

function closeMenu() {
  menuOpen.value = false
}

function handleEscape(event: KeyboardEvent) {
  if (event.key === 'Escape') closeMenu()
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

      <div class="header-utilities">
        <RouterLink class="utility-pill" to="/register">
          Регистрация
        </RouterLink>
        <RouterLink class="utility-pill utility-pill--green" to="/login">
          Вход
        </RouterLink>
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

          <div class="mobile-drawer__footer">
            <RouterLink class="utility-pill utility-pill--green" to="/login" @click="closeMenu">
              Вход
            </RouterLink>
            <RouterLink class="mobile-register" to="/register" @click="closeMenu">
              Регистрация
            </RouterLink>
          </div>
        </aside>
      </div>
    </Transition>
  </Teleport>
</template>

<style scoped lang="scss" src="./AppHeader.scss"></style>
