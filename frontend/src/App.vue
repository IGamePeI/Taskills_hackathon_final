<script setup lang="ts">
import { onMounted, computed } from 'vue'
import { RouterView, useRoute } from 'vue-router'
import AppHeader from '@/components/layout/AppHeader.vue'
import AppFooter from '@/components/layout/AppFooter.vue'
import { authStore } from '@/stores/auth'

const route = useRoute()

const isAuthPage = computed(() =>
  ['/login', '/register'].includes(route.path),
)

// проверяем авторизацию при запуске приложения
onMounted(() => {
  authStore.ensureInitialized()
})
</script>

<template>
  <div class="app-shell">
    <AppHeader />

    <main>
      <RouterView />
    </main>

    <AppFooter v-if="!isAuthPage" />
  </div>
</template>

<style scoped lang="scss" src="./App.scss"></style>
