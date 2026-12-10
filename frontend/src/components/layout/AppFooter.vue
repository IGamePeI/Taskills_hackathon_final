<template>
  <footer class="site-footer">
    <div class="footer-inner">
      <RouterLink class="footer-brand" to="/">taskills<span>.</span></RouterLink>
      <p>Внутреннее пространство для работы и общения команды.</p>
      <span class="footer-caption">КОРПОРАТИВНЫЙ ПОРТАЛ</span>
    </div>
  </footer>
</template>

<script setup lang="ts">
import { RouterLink } from 'vue-router'
</script>

<style scoped lang="scss" src="./AppFooter.scss"></style>
