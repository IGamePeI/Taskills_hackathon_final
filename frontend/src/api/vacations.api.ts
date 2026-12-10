import type {
  Vacation,
  VacationCreate,
  VacationFilters,
  VacationUpdate,
} from '@/types/vacation'

const API_URL = '/api/v1/vacations/'

export const vacationsApi = {
  // получаем список отпусков с учётом фильтров
  async getVacations(
    filters: VacationFilters = {},
    signal?: AbortSignal,
  ): Promise<Vacation[]> {
    const url = new URL(API_URL, window.location.origin)

    Object.entries(filters).forEach(([key, value]) => {
      if (value !== undefined && value !== '') {
        url.searchParams.set(key, String(value))
      }
    })

    const response = await fetch(url, {
      method: 'GET',
      signal,
    })

    if (!response.ok) {
      throw new Error(`Ошибка загрузки отпусков: ${response.status}`)
    }

    return response.json() as Promise<Vacation[]>
  },

  // получаем отпуска текущего пользователя
  async getMyVacations(signal?: AbortSignal): Promise<Vacation[]> {
    const response = await fetch(`${API_URL}my`, {
      method: 'GET',
      signal,
    })

    if (!response.ok) {
      throw new Error(`Ошибка загрузки отпусков: ${response.status}`)
    }

    return response.json() as Promise<Vacation[]>
  },

  // создаём новый отпуск
  async createVacation(data: VacationCreate): Promise<Vacation> {
    const response = await fetch(API_URL, {
      method: 'POST',
      headers: {
        'Content-Type': 'application/json',
      },
      body: JSON.stringify(data),
    })

    if (!response.ok) {
      throw new Error(`Ошибка создания отпуска: ${response.status}`)
    }

    return response.json() as Promise<Vacation>
  },

  // обновляем существующий отпуск
  async updateVacation(
    id: number,
    data: VacationUpdate,
  ): Promise<Vacation> {
    const response = await fetch(`${API_URL}${id}`, {
      method: 'PATCH',
      headers: {
        'Content-Type': 'application/json',
      },
      body: JSON.stringify(data),
    })

    if (!response.ok) {
      throw new Error(`Ошибка обновления отпуска: ${response.status}`)
    }

    return response.json() as Promise<Vacation>
  },

  // удаляем отпуск
  async deleteVacation(id: number): Promise<void> {
    const response = await fetch(`${API_URL}${id}`, {
      method: 'DELETE',
    })

    if (!response.ok) {
      throw new Error(`Ошибка удаления отпуска: ${response.status}`)
    }
  },
}
