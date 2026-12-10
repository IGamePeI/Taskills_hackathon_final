import type {
  AuthUser,
  LoginData,
  RegisterData,
} from '@/types/auth'

const API_URL = '/api/v1'

// получаем сообщение об ошибке от сервера
async function getErrorMessage(response: Response): Promise<string> {
  try {
    const data = await response.json()

    if (typeof data.detail === 'string') {
      return data.detail
    }

    return `Ошибка запроса: ${response.status}`
  } catch {
    return `Ошибка запроса: ${response.status}`
  }
}

export const authApi = {
  // регистрируем нового пользователя
  async register(data: RegisterData): Promise<AuthUser> {
    const response = await fetch(`${API_URL}/users/`, {
      method: 'POST',
      headers: {
        'Content-Type': 'application/json',
      },
      credentials: 'include',
      body: JSON.stringify(data),
    })

    if (!response.ok) {
      throw new Error(await getErrorMessage(response))
    }

    return response.json() as Promise<AuthUser>
  },

  // выполняем вход
  async login(data: LoginData): Promise<void> {
    const response = await fetch(`${API_URL}/auth/login`, {
      method: 'POST',
      headers: {
        'Content-Type': 'application/json',
      },
      credentials: 'include',
      body: JSON.stringify(data),
    })

    if (!response.ok) {
      throw new Error(await getErrorMessage(response))
    }
  },

  // получаем данные авторизованного пользователя
  async getCurrentUser(): Promise<AuthUser> {
    const response = await fetch(`${API_URL}/auth/me`, {
      method: 'GET',
      credentials: 'include',
    })

    if (!response.ok) {
      throw new Error(await getErrorMessage(response))
    }

    return response.json() as Promise<AuthUser>
  },

  // выполняем выход из аккаунта
  async logout(): Promise<void> {
    const response = await fetch(`${API_URL}/auth/logout`, {
      method: 'GET',
      credentials: 'include',
    })

    if (!response.ok) {
      throw new Error(await getErrorMessage(response))
    }
  },
}
