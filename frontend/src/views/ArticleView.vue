<script setup lang="ts">
import { computed, onUnmounted, ref, watch } from 'vue'
import { useRoute, RouterLink } from 'vue-router'
import MarkdownIt from 'markdown-it'
import { articlesApi } from '@/api/articles.api'
import type { Article } from '@/types/article'

const route = useRoute()

const article = ref<Article | null>(null)
const isLoading = ref(false)
const errorMessage = ref('')

// форматирование текста статьи
const markdown = new MarkdownIt({
  html: false,
  linkify: true,
  breaks: true,
})

const renderedContent = computed(() => {
  if (!article.value) return ''

  return markdown.render(article.value.content)
})

let currentController: AbortController | null = null

// загружаем статью по её идентификатору из адресной строки
async function loadArticle(id: string | string[]) {
  currentController?.abort()

  const controller = new AbortController()
  currentController = controller

  article.value = null
  errorMessage.value = ''

  const articleId = Number(id)

  if (!Number.isInteger(articleId) || articleId <= 0) {
    errorMessage.value = 'Некорректный адрес статьи'
    return
  }

  isLoading.value = true

  try {
    article.value = await articlesApi.getArticle(
      articleId,
      controller.signal,
    )
  } catch (error) {
    if (error instanceof Error && error.name === 'AbortError') {
      return
    }

    errorMessage.value =
      error instanceof Error
        ? error.message
        : 'Не удалось загрузить статью'
  } finally {
    if (currentController === controller) {
      isLoading.value = false
    }
  }
}

// следим за изменением идентификатора в адресной строке
watch(
  () => route.params.id,
  (id) => {
    if (id) {
      loadArticle(id)
    }
  },
  { immediate: true },
)

// форматируем дату
function formatDate(date: string): string {
  return new Date(date).toLocaleDateString('ru-RU', {
    day: 'numeric',
    month: 'long',
    year: 'numeric',
  })
}

onUnmounted(() => {
  currentController?.abort()
})
</script>

<template>
  <section class="article-page">
    <RouterLink to="/wiki" class="article-back">
      <span aria-hidden="true">←</span>
      Вернуться к базе знаний
    </RouterLink>

    <div v-if="isLoading" class="article-state">
      <span class="article-loader"></span>
      <p>Загружаем статью...</p>
    </div>

    <div v-else-if="errorMessage" class="article-state article-state--error">
      <h1>Не удалось открыть статью</h1>
      <p>{{ errorMessage }}</p>

      <RouterLink to="/wiki" class="article-button">
        Вернуться к материалам
      </RouterLink>
    </div>

    <article v-else-if="article" class="article-content">
      <div class="article-meta">
        <span class="article-category">{{ article.category }}</span>
        <span>Обновлено {{ formatDate(article.updated_at) }}</span>
      </div>

      <h1>{{ article.title }}</h1>

      <div class="article-divider"></div>

      <div
        class="article-body"
        v-html="renderedContent"
      ></div>

      <div class="article-bottom">
        <span>
          Последнее обновление: {{ formatDate(article.updated_at) }}
        </span>

        <RouterLink to="/wiki" class="article-button">
          К другим материалам
        </RouterLink>
      </div>
    </article>
  </section>
</template>

<style scoped lang="scss" src="../assets/styles/article.scss"></style>
