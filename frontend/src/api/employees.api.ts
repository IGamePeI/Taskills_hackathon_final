import type { Employee } from '@/types/employee'

const API_URL = '/api/v1/users/'

export const employeesApi = {
  async getEmployees(search = '', signal?: AbortSignal): Promise<Employee[]> {
    const url = new URL(API_URL, window.location.origin)

    if (search.trim()) {
      url.searchParams.set('search', search.trim())
    }

    const response = await fetch(url, {
      method: 'GET',
      signal,
    })

    if (!response.ok) {
      throw new Error(`Ошибка загрузки сотрудников: ${response.status}`)
    }

    return response.json() as Promise<Employee[]>
  },
}
