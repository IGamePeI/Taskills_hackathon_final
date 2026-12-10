// информация о документе из каталога
export interface CompanyDocument {
  id: number
  title: string
  category: string
  description: string | null
  file_name: string
  content_type: string
  created_at: string
  updated_at: string
}

// подробная информация о документе с ссылкой на файл
export interface DocumentDetails extends CompanyDocument {
  file_url: string
}

// параметры поиска и фильтрации документов
export interface DocumentFilters {
  search?: string
  category?: string
}

// данные для загрузки документа
export interface DocumentUpload {
  title: string
  category: string
  description?: string
  file: File
}

// данные для редактирования документа
export interface DocumentUpdate {
  title?: string
  category?: string
  description?: string
}
