<script setup lang="ts">
import { computed, onMounted, onUnmounted, ref, watch } from 'vue'
import { documentsApi } from '@/api/documents.api'
import type { CompanyDocument, DocumentDetails } from '@/types/document'

const documents = ref<CompanyDocument[]>([])
const searchQuery = ref('')
const selectedCategory = ref('')

const isLoading = ref(false)
const errorMessage = ref('')

const selectedDocument = ref<DocumentDetails | null>(null)
const isViewerLoading = ref(false)
const viewerError = ref('')

let searchTimer: number | undefined
let currentController: AbortController | null = null
let detailRequestId = 0

const categories = ref<string[]>([])

// определяем, можно ли показать файл прямо в браузере
const isPreviewable = computed(() => {
  const contentType = selectedDocument.value?.content_type ?? ''

  return contentType === 'application/pdf' || contentType.startsWith('image/')
})

// загружаем документы с учётом поиска и категории
async function loadDocuments() {
  currentController?.abort()

  const controller = new AbortController()
  currentController = controller

  isLoading.value = true
  errorMessage.value = ''

  try {
    const result = await documentsApi.getDocuments(
      {
        search: searchQuery.value.trim(),
        category: selectedCategory.value,
      },
      controller.signal,
    )

    documents.value = result

    // список категорий сохраняем по полной выборке без фильтров
    if (!searchQuery.value.trim() && !selectedCategory.value) {
      categories.value = [...new Set(result.map((document) => document.category))]
        .filter(Boolean)
        .sort((a, b) => a.localeCompare(b, 'ru'))
    }
  } catch (error) {
    if (error instanceof Error && error.name === 'AbortError') {
      return
    }

    errorMessage.value =
      error instanceof Error ? error.message : 'Не удалось загрузить документы'
  } finally {
    if (currentController === controller) {
      isLoading.value = false
    }
  }
}

// открываем подробную информацию о документе
async function openDocument(id: number) {
  const requestId = ++detailRequestId

  selectedDocument.value = null
  viewerError.value = ''
  isViewerLoading.value = true

  try {
    const document = await documentsApi.getDocument(id)

    if (requestId === detailRequestId) {
      selectedDocument.value = document
    }
  } catch (error) {
    if (requestId === detailRequestId) {
      viewerError.value =
        error instanceof Error ? error.message : 'Не удалось открыть документ'
    }
  } finally {
    if (requestId === detailRequestId) {
      isViewerLoading.value = false
    }
  }
}

// закрываем просмотр документа
function closeViewer() {
  detailRequestId++
  selectedDocument.value = null
  viewerError.value = ''
  isViewerLoading.value = false
}

// определяем подпись типа файла
function getFileType(document: CompanyDocument): string {
  const extension = document.file_name.split('.').pop()?.toUpperCase()

  return extension && extension !== document.file_name.toUpperCase()
    ? extension
    : 'ФАЙЛ'
}

// форматируем дату добавления документа
function formatDate(date: string): string {
  return new Date(date).toLocaleDateString('ru-RU', {
    day: 'numeric',
    month: 'long',
    year: 'numeric',
  })
}

// задерживаем поиск, чтобы не отправлять запрос при каждом нажатии клавиши
watch([searchQuery, selectedCategory], () => {
  window.clearTimeout(searchTimer)

  searchTimer = window.setTimeout(() => {
    loadDocuments()
  }, 400)
})

onMounted(() => {
  loadDocuments()
})

onUnmounted(() => {
  window.clearTimeout(searchTimer)
  currentController?.abort()
})
</script>

<template>
  <section class="documents-page">
    <div class="documents-heading">
      <div>
        <span class="documents-kicker">РАБОЧЕЕ ПРОСТРАНСТВО</span>
        <h1>Документы</h1>
        <p class="documents-description">
          Все важные документы компании в одном месте.
        </p>
      </div>

      <div class="documents-count">
        <span class="documents-count__number">{{ documents.length }}</span>
        <span class="documents-count__label">документов найдено</span>
      </div>
    </div>

    <div class="documents-toolbar">
      <label class="documents-search">
        <svg viewBox="0 0 24 24" fill="none" aria-hidden="true">
          <circle cx="10.8" cy="10.8" r="6.8" stroke="currentColor" stroke-width="1.7" />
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
          placeholder="Поиск по названию документа"
          aria-label="Поиск документов"
        />

        <button
          v-if="searchQuery"
          type="button"
          class="documents-search__clear"
          aria-label="Очистить поиск"
          @click="searchQuery = ''"
        >
          Очистить
        </button>
      </label>

      <label class="documents-category">
        <span>Категория</span>
        <select v-model="selectedCategory" aria-label="Фильтр по категории">
          <option value="">Все категории</option>
          <option v-for="category in categories" :key="category" :value="category">
            {{ category }}
          </option>
        </select>
      </label>
    </div>

    <div v-if="isLoading" class="documents-state">
      <span class="documents-loader"></span>
      <p>Загружаем документы...</p>
    </div>

    <div v-else-if="errorMessage" class="documents-state documents-state--error">
      <h2>Не удалось загрузить документы</h2>
      <p>{{ errorMessage }}</p>
      <button type="button" class="documents-retry" @click="loadDocuments">
        Повторить загрузку
      </button>
    </div>

    <div v-else-if="documents.length === 0" class="documents-state">
      <h2>{{ searchQuery || selectedCategory ? 'Документы не найдены' : 'Пока нет документов' }}</h2>
      <p>
        {{
          searchQuery || selectedCategory
            ? 'Измените поисковый запрос или выберите другую категорию.'
            : 'Здесь появятся документы компании.'
        }}
      </p>
    </div>

    <div v-else class="documents-grid">
      <article v-for="document in documents" :key="document.id" class="document-card">
        <div class="document-card__top">
          <span class="document-card__file-type">
            {{ getFileType(document) }}
          </span>
          <span class="document-card__category">{{ document.category }}</span>
        </div>

        <div class="document-card__icon" aria-hidden="true">
          <svg viewBox="0 0 24 24" fill="none">
            <path
              d="M7 3.75h7l4 4v12.5H7a2 2 0 0 1-2-2v-12.5a2 2 0 0 1 2-2Z"
              stroke="currentColor"
              stroke-width="1.6"
              stroke-linejoin="round"
            />
            <path
              d="M14 3.75v4h4M8.5 12h7M8.5 15.5h7"
              stroke="currentColor"
              stroke-width="1.6"
              stroke-linecap="round"
            />
          </svg>
        </div>

        <h2>{{ document.title }}</h2>

        <p class="document-card__description">
          {{ document.description || 'Описание отсутствует.' }}
        </p>

        <div class="document-card__footer">
          <span>{{ formatDate(document.created_at) }}</span>
          <button type="button" @click="openDocument(document.id)">
            Открыть
          </button>
        </div>
      </article>
    </div>

    <div v-if="selectedDocument || isViewerLoading || viewerError" class="document-viewer">
      <button
        class="document-viewer__backdrop"
        type="button"
        aria-label="Закрыть просмотр"
        @click="closeViewer"
      ></button>

      <section
        class="document-viewer__panel"
        role="dialog"
        aria-modal="true"
        aria-labelledby="document-viewer-title"
      >
        <div class="document-viewer__header">
          <div>
            <span class="documents-kicker">ПРОСМОТР ДОКУМЕНТА</span>
            <h2 id="document-viewer-title">
              {{ selectedDocument?.title || 'Документ' }}
            </h2>
          </div>

          <button
            type="button"
            class="document-viewer__close"
            aria-label="Закрыть"
            @click="closeViewer"
          >
            Закрыть
          </button>
        </div>

        <div v-if="isViewerLoading" class="documents-state">
          <span class="documents-loader"></span>
          <p>Открываем документ...</p>
        </div>

        <div v-else-if="viewerError" class="documents-state documents-state--error">
          <h2>Не удалось открыть документ</h2>
          <p>{{ viewerError }}</p>
        </div>

        <div v-else-if="selectedDocument" class="document-viewer__content">
          <iframe
            v-if="selectedDocument.content_type === 'application/pdf'"
            :src="selectedDocument.file_url"
            :title="selectedDocument.title"
            class="document-viewer__frame"
          ></iframe>

          <img
            v-else-if="selectedDocument.content_type.startsWith('image/')"
            :src="selectedDocument.file_url"
            :alt="selectedDocument.title"
            class="document-viewer__image"
          />

          <div v-else class="document-viewer__unsupported">
            <p>Предпросмотр этого формата не поддерживается браузером.</p>
            <a :href="selectedDocument.file_url" target="_blank" rel="noopener noreferrer">
              Открыть или скачать файл
            </a>
          </div>

          <a
            v-if="isPreviewable"
            :href="selectedDocument.file_url"
            target="_blank"
            rel="noopener noreferrer"
            class="document-viewer__download"
          >
            Открыть файл отдельно
          </a>
        </div>
      </section>
    </div>
  </section>
</template>

<style scoped lang="scss" src="../assets/styles/documents.scss"></style>
