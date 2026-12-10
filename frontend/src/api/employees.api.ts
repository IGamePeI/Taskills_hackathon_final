import type { Employee, EmployeeProfile } from '@/types/employee'

const API_URL = '/api/v1/users/'

export const employeesApi = {
  // получаем список сотрудников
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

  // находим сотрудника по идентификатору
  async getEmployeeById(
    id: number,
    signal?: AbortSignal,
  ): Promise<EmployeeProfile> {
    const response = await fetch(`${API_URL}${id}`, {
      method: 'GET',
      signal,
    })

    if (!response.ok) {
      throw new Error(`Ошибка загрузки профиля: ${response.status}`)
    }

    return response.json() as Promise<EmployeeProfile>
  },
}
