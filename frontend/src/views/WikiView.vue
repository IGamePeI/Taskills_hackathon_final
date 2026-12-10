<script setup lang="ts">
import { computed, onMounted, onUnmounted, ref, watch } from 'vue'
import { articlesApi } from '@/api/articles.api'
import type { Article } from '@/types/article'

const articles = ref<Article[]>([])
const allArticles = ref<Article[]>([])

const searchQuery = ref('')
const selectedCategory = ref('')

const isLoading = ref(false)
const errorMessage = ref('')

let searchTimer: number | undefined
let currentController: AbortController | null = null

// получаем категории из полного списка статей
const categories = computed(() => {
  return [...new Set(allArticles.value.map((article) => article.category))]
    .filter(Boolean)
    .sort((a, b) => a.localeCompare(b, 'ru'))
})

// загружаем статьи с учётом поиска и категории
async function loadArticles(initial = false) {
  currentController?.abort()

  const controller = new AbortController()
  currentController = controller

  isLoading.value = true
  errorMessage.value = ''

  try {
    const result = await articlesApi.getArticles(
      {
        search: searchQuery.value.trim(),
        category: selectedCategory.value,
      },
      controller.signal,
    )

    if (initial) {
      allArticles.value = result
    }

    articles.value = result
  } catch (error) {
    if (error instanceof Error && error.name === 'AbortError') {
      return
    }

    errorMessage.value =
      error instanceof Error
        ? error.message
        : 'Не удалось загрузить статьи'
  } finally {
    if (currentController === controller) {
      isLoading.value = false
    }
  }
}

// сокращаем текст статьи для карточки
function getPreview(content: string): string {
  const plainText = content.replace(/<[^>]*>/g, '').trim()

  if (plainText.length > 150) {
    return `${plainText.slice(0, 150)}...`
  }

  return plainText
}

// форматируем дату обновления
function formatDate(date: string): string {
  return new Date(date).toLocaleDateString('ru-RU', {
    day: 'numeric',
    month: 'long',
    year: 'numeric',
  })
}

// сбрасываем фильтры
function resetFilters() {
  searchQuery.value = ''
  selectedCategory.value = ''
}

// задерживаем поиск, чтобы не отправлять запрос при каждом нажатии
watch([searchQuery, selectedCategory], () => {
  window.clearTimeout(searchTimer)

  searchTimer = window.setTimeout(() => {
    loadArticles()
  }, 400)
})

onMounted(() => {
  loadArticles(true)
})

onUnmounted(() => {
  window.clearTimeout(searchTimer)
  currentController?.abort()
})
</script>

<template>
  <section class="wiki-page">
    <div class="wiki-heading">
      <div>
        <span class="wiki-kicker">БАЗА ЗНАНИЙ КОМПАНИИ</span>
        <h1>Справочная информация</h1>
        <p class="wiki-description">
          Инструкции, ответы на вопросы и полезные материалы
          для комфортной работы в компании.
        </p>
      </div>

      <div class="wiki-count">
        <span class="wiki-count__number">{{ articles.length }}</span>
        <span class="wiki-count__label">материалов найдено</span>
      </div>
    </div>

    <div class="wiki-search">
      <svg viewBox="0 0 24 24" fill="none" aria-hidden="true">
        <circle
          cx="10.8"
          cy="10.8"
          r="6.8"
          stroke="currentColor"
          stroke-width="1.7"
        />
        <path
          d="m16 16 4.5 4.5"
          stroke="currentColor"
          stroke-width="1.7"
          stroke-linecap="round"
        />
      </svg>

      <input
        v-model="searchQuery"
        type="search"
        placeholder="Найти статью или инструкцию..."
        aria-label="Поиск по базе знаний"
      />

      <button
        v-if="searchQuery"
        type="button"
        @click="searchQuery = ''"
      >
        Очистить
      </button>
    </div>

    <div class="wiki-categories">
      <span class="wiki-categories__label">Категории</span>

      <div class="wiki-categories__list">
        <button
          type="button"
          :class="{ 'wiki-category--active': !selectedCategory }"
          @click="selectedCategory = ''"
        >
          Все материалы
        </button>

        <button
          v-for="category in categories"
          :key="category"
          type="button"
          :class="{
            'wiki-category--active': selectedCategory === category,
          }"
          @click="selectedCategory = category"
        >
          {{ category }}
        </button>
      </div>
    </div>

    <div class="wiki-section-heading">
      <div>
        <h2>Полезные материалы</h2>
        <p>Всё необходимое для решения рабочих вопросов.</p>
      </div>
    </div>

    <div v-if="isLoading" class="wiki-state">
      <span class="wiki-loader"></span>
      <p>Загружаем материалы...</p>
    </div>

    <div
      v-else-if="errorMessage"
      class="wiki-state wiki-state--error"
    >
      <h2>Не удалось загрузить материалы</h2>
      <p>{{ errorMessage }}</p>

      <button type="button" @click="loadArticles()">
        Повторить загрузку
      </button>
    </div>

    <div v-else-if="articles.length === 0" class="wiki-state">
      <h2>Материалы не найдены</h2>
      <p>
        Попробуйте изменить поисковый запрос или выбрать другую категорию.
      </p>

      <button type="button" @click="resetFilters">
        Сбросить фильтры
      </button>
    </div>

    <div v-else class="wiki-grid">
      <article
        v-for="article in articles"
        :key="article.id"
        class="wiki-card"
      >
        <div class="wiki-card__top">
          <span class="wiki-card__category">
            {{ article.category }}
          </span>

          <span class="wiki-card__date">
            {{ formatDate(article.updated_at) }}
          </span>
        </div>

        <div class="wiki-card__icon" aria-hidden="true">
          <svg viewBox="0 0 24 24" fill="none">
            <path
              d="M5 4.75A1.75 1.75 0 0 1 6.75 3H19v16H6.75A1.75 1.75 0 0 0 5 20.75v-16Z"
              stroke="currentColor"
              stroke-width="1.6"
              stroke-linejoin="round"
            />
            <path
              d="M5 17.5c0-1 .8-1.75 1.75-1.75H19M9 7h6M9 10.5h7"
              stroke="currentColor"
              stroke-width="1.6"
              stroke-linecap="round"
            />
          </svg>
        </div>

        <h3>{{ article.title }}</h3>

        <p class="wiki-card__description">
          {{ getPreview(article.content) || 'Описание отсутствует.' }}
        </p>

        <div class="wiki-card__footer">
          <span>Обновлено {{ formatDate(article.updated_at) }}</span>

          <RouterLink
            :to="`/reference/${article.id}`"
            class="wiki-card__link"
          >
            Читать статью
          </RouterLink>
        </div>
      </article>
    </div>
  </section>
</template>

<style scoped lang="scss" src="../assets/styles/wiki.scss"></style>
