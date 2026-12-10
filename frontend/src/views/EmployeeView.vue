<script setup lang="ts">
import { computed } from 'vue'
import { RouterLink, useRoute } from 'vue-router'

const route = useRoute()

const employeeId = computed(() => String(route.params.id))
</script>

<template>
  <section class="employee-profile">
    <RouterLink to="/employees" class="employee-profile__back">
      Вернуться к сотрудникам
    </RouterLink>

    <span class="employee-profile__kicker">СПРАВОЧНИК СОТРУДНИКОВ</span>

    <h1>Профиль сотрудника</h1>

    <p>Здесь будет подробная информация о сотруднике.</p>

    <div class="employee-profile__info">
      <span>Идентификатор сотрудника</span>
      <strong>{{ employeeId }}</strong>
    </div>
  </section>
</template>

<style scoped lang="scss">
@use '../assets/styles/variables' as *;

.employee-profile {
  width: min(calc(100% - 64px), var(--content-width));
  min-height: 620px;
  margin: 0 auto;
  padding: 82px 0 100px;

  h1 {
    margin: var(--space-3) 0;
    font-size: clamp(2.8rem, 5vw, 4.5rem);
    font-weight: 850;
  }

  > p {
    color: var(--color-ink-soft);
  }
}

.employee-profile__back {
  display: inline-block;
  margin-bottom: var(--space-8);
  color: var(--color-forest);
  font-size: 13px;
  font-weight: 700;

  &:hover {
    color: var(--color-green-hover);
  }
}

.employee-profile__kicker {
  display: block;
  color: var(--color-muted);
  font-size: 10px;
  font-weight: 750;
  letter-spacing: 0.13em;
}

.employee-profile__info {
  display: flex;
  max-width: 420px;
  flex-direction: column;
  gap: var(--space-2);
  margin-top: var(--space-8);
  padding: var(--space-5);
  border: 1px solid var(--color-border);
  border-radius: var(--radius-md);
  background: var(--color-surface);

  span {
    color: var(--color-muted);
    font-size: 12px;
  }

  strong {
    color: var(--color-forest);
    font-size: 18px;
  }
}

@media (max-width: $mobile) {
  .employee-profile {
    width: calc(100% - 32px);
    padding-top: var(--space-12);
  }
}
</style>
