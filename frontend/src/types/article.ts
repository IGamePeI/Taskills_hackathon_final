export interface Article {
  id: number
  category: string
  title: string
  content: string
  created_at: string
  updated_at: string
}

// параметры поиска и фильтрации статей
export interface ArticleFilters {
  search?: string
  category?: string
}
