export type UserRole = 'worker' | 'admin'

// данные для регистрации
export interface RegisterData {
  name: string
  last_name: string
  patronymic: string
  email: string
  phone_number: string
  password: string
  position: string
  subdivision: string
  birth_date?: string | null
}

// данные для входа
export interface LoginData {
  phone_number: string
  password: string
}

// данные текущего пользователя
export interface AuthUser {
  id: number
  name: string
  last_name: string
  patronymic: string
  email: string
  phone_number: string
  position: string
  role: UserRole
  subdivision: string
  birth_date?: string | null
  avatar_key?: string | null
  is_approved: boolean
  created_at: string
  updated_at: string
}
