export interface Employee {
  id: number
  name: string
  last_name: string
  patronymic: string
  position: string
  subdivision: string
}

export interface EmployeeProfile extends Employee {
  email?: string | null
  phone_number?: string | null
  role?: string
  birth_date?: string | null
  avatar_key?: string | null
  is_approved?: boolean
  created_at?: string | null
  updated_at?: string | null
}