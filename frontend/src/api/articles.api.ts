import type { Article, ArticleFilters } from '@/types/article'

const API_URL = '/api/v1/articles/'

export const articlesApi = {
  // получаем список статей с учётом фильтров
  async getArticles(
    filters: ArticleFilters = {},
    signal?: AbortSignal,
  ): Promise<Article[]> {
    const url = new URL(API_URL, window.location.origin)

    Object.entries(filters).forEach(([key, value]) => {
      if (value !== undefined && value.trim() !== '') {
        url.searchParams.set(key, value.trim())
      }
    })

    const response = await fetch(url, {
      method: 'GET',
      signal,
    })

    if (!response.ok) {
      throw new Error(`Ошибка загрузки статей: ${response.status}`)
    }

    return response.json() as Promise<Article[]>
  },

  // получаем подробную информацию о статье
  async getArticle(
    id: number,
    signal?: AbortSignal,
  ): Promise<Article> {
    const response = await fetch(`${API_URL}${id}`, {
      method: 'GET',
      signal,
    })

    if (!response.ok) {
      throw new Error(
        response.status === 404
          ? 'Статья не найдена'
          : `Ошибка загрузки статьи: ${response.status}`,
      )
    }

    return response.json() as Promise<Article>
  },
}
