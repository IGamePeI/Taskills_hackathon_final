<script setup lang="ts">
import { onMounted, computed } from 'vue'
import { RouterView, useRoute } from 'vue-router'
import AppHeader from './components/layout/AppHeader.vue'
import AppFooter from './components/layout/AppFooter.vue'
import { authStore } from '@/stores/auth'

const route = useRoute()

const isAuthPage = computed(() =>
  ['/login', '/register'].includes(route.path),
)

// проверяем авторизацию при запуске приложения
onMounted(() => {
  authStore.fetchCurrentUser()
})
</script>

<template>
  <div class="app-shell">
    <template v-if="!isAuthPage">
      <AppHeader />
      <main>
        <RouterView />
      </main>
      <AppFooter />
    </template>

    <RouterView v-else />
  </div>
</template>

<style scoped lang="scss" src="./App.scss"></style>
