<script setup lang="ts">
import { computed } from 'vue'
import { useRoute } from 'vue-router'

const route = useRoute()

// метаданные маршрута задают заголовок и описание открытого раздела
const title = computed(() => String(route.meta.title ?? 'Раздел портала'))
const description = computed(() => String(route.meta.description ?? 'Информация скоро появится.'))
</script>

<template>
  <section class="section-page">
    <span class="section-kicker">РАБОЧЕЕ ПРОСТРАНСТВО</span>
    <h1>{{ title }}</h1>
    <p class="section-description">{{ description }}</p>
    <div class="section-placeholder">
      <span class="placeholder-icon">↗</span>
      <span class="placeholder-label">СЛЕДУЮЩИЙ ЭТАП РАЗРАБОТКИ</span>
      <h2>Раздел готовится к запуску</h2>
      <p>
        Здесь появится полноценный рабочий интерфейс. Сейчас мы завершаем общую визуальную систему
        портала.
      </p>
    </div>
  </section>
</template>

<style scoped lang="scss" src="../assets/styles/section.scss"></style>
