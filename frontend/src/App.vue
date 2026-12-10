<script setup lang="ts">
import { onMounted } from 'vue'
import { RouterView } from 'vue-router'
import AppHeader from './components/layout/AppHeader.vue'
import AppFooter from './components/layout/AppFooter.vue'
import { authStore } from '@/stores/auth'

// проверяем авторизацию при запуске приложения
onMounted(() => {
  authStore.fetchCurrentUser()
})
</script>

<template>
  <div class="app-shell">
    <AppHeader />
    <main>
      <RouterView />
    </main>
    <AppFooter />
  </div>
</template>

<style scoped lang="scss" src="./App.scss"></style>
