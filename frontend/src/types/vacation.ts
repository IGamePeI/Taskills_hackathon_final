import type { Employee } from '@/types/employee'

// возможные статусы отпуска
export type VacationStatus = 'planned' | 'approved' | 'rejected'

// информация об отпуске
export interface Vacation {
  id: number
  user_id: number
  start_date: string
  end_date: string
  status: VacationStatus
  user: Employee
  created_at: string
  updated_at: string
}

// данные для создания отпуска
export interface VacationCreate {
  user_id: number
  start_date: string
  end_date: string
  status?: VacationStatus
}

// данные для изменения отпуска
export interface VacationUpdate {
  start_date?: string
  end_date?: string
  status?: VacationStatus
}

// параметры фильтрации отпусков
export interface VacationFilters {
  subdivision?: string
  user_id?: number
  status?: VacationStatus
  date_from?: string
  date_to?: string
}
