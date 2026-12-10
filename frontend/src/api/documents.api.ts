import type {
  CompanyDocument,
  DocumentDetails,
  DocumentFilters,
  DocumentUpdate,
  DocumentUpload,
} from '@/types/document'

const API_URL = '/api/v1/docs/'

export const documentsApi = {
  // получаем список документов с учётом фильтров
  async getDocuments(
    filters: DocumentFilters = {},
    signal?: AbortSignal,
  ): Promise<CompanyDocument[]> {
    const url = new URL(API_URL, window.location.origin)

    Object.entries(filters).forEach(([key, value]) => {
      if (value !== undefined && value !== '') {
        url.searchParams.set(key, value)
      }
    })

    const response = await fetch(url, {
      method: 'GET',
      signal,
    })

    if (!response.ok) {
      throw new Error(`Ошибка загрузки документов: ${response.status}`)
    }

    return response.json() as Promise<CompanyDocument[]>
  },

  // получаем подробную информацию о документе
  async getDocument(id: number): Promise<DocumentDetails> {
    const response = await fetch(`${API_URL}${id}`, {
      method: 'GET',
    })

    if (!response.ok) {
      throw new Error(`Ошибка получения документа: ${response.status}`)
    }

    return response.json() as Promise<DocumentDetails>
  },

  // загружаем новый документ
  async uploadDocument(data: DocumentUpload): Promise<CompanyDocument> {
    const formData = new FormData()

    formData.append('title', data.title)
    formData.append('category', data.category)
    formData.append('file', data.file)

    if (data.description) {
      formData.append('description', data.description)
    }

    const response = await fetch(API_URL, {
      method: 'POST',
      body: formData,
    })

    if (!response.ok) {
      throw new Error(`Ошибка загрузки документа: ${response.status}`)
    }

    return response.json() as Promise<CompanyDocument>
  },

  // обновляем информацию о документе
  async updateDocument(
    id: number,
    data: DocumentUpdate,
  ): Promise<CompanyDocument> {
    const response = await fetch(`${API_URL}${id}`, {
      method: 'PATCH',
      headers: {
        'Content-Type': 'application/json',
      },
      body: JSON.stringify(data),
    })

    if (!response.ok) {
      throw new Error(`Ошибка обновления документа: ${response.status}`)
    }

    return response.json() as Promise<CompanyDocument>
  },

  // удаляем документ
  async deleteDocument(id: number): Promise<void> {
    const response = await fetch(`${API_URL}${id}`, {
      method: 'DELETE',
    })

    if (!response.ok) {
      throw new Error(`Ошибка удаления документа: ${response.status}`)
    }
  },
}
