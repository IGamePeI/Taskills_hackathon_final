<script setup lang="ts">
import { RouterLink } from 'vue-router'

const shortcuts = [
  {
    number: '01',
    title: 'Справочник сотрудников',
    description: 'Контакты, должности и подразделения коллег.',
    to: '/employees',
    action: 'Найти сотрудника',
    icon: 'people',
  },
  {
    number: '02',
    title: 'График отпусков',
    description: 'Планирование отпусков и календарь команды.',
    to: '/vacations',
    action: 'Открыть календарь',
    icon: 'calendar',
  },
  {
    number: '03',
    title: 'Каталог документов',
    description: 'Регламенты, инструкции и рабочие шаблоны.',
    to: '/documents',
    action: 'Перейти к документам',
    icon: 'document',
  },
  {
    number: '04',
    title: 'Справочная информация',
    description: 'Ответы на вопросы и внутренние правила.',
    to: '/reference',
    action: 'Открыть справку',
    icon: 'info',
  },
]

const news = [
  {
    date: '10.12.2026',
    category: 'ОБЪЯВЛЕНИЕ',
    title: 'Обновлён порядок оформления заявок',
    text: 'Актуальная инструкция появится в каталоге документов.',
  },
  {
    date: '08.12.2026',
    category: 'КОМАНДА',
    title: 'Открыта запись на внутреннее обучение',
    text: 'Посмотрите расписание и выберите удобное время.',
  },
]
</script>

<template>
  <div class="home-page">
    <section class="hero">
      <div class="hero-copy" data-enter>
        <span class="eyebrow"><span class="eyebrow-line"></span>ЕДИНОЕ ПРОСТРАНСТВО КОМАНДЫ</span>
        <h1>Корпоративный портал <span>для вашей работы</span></h1>
        <p>
          Сотрудники, документы, графики и важная информация компании — собраны в одном удобном
          месте
        </p>
        <div class="hero-actions">
          <RouterLink class="button button--primary" to="/employees"> Найти коллегу </RouterLink>
          <RouterLink class="button button--light" to="/documents"> Каталог документов </RouterLink>
        </div>
      </div>

      <!-- визуальная композиция показывает реальные разделы будущего портала -->
      <div class="hero-visual" aria-label="Предварительный просмотр разделов портала">
        <div class="visual-backdrop"></div>
        <div class="visual-orbit visual-orbit--one"></div>
        <div class="visual-orbit visual-orbit--two"></div>

        <div class="preview-card preview-card--employee">
          <div class="preview-topline">
            <span>СПРАВОЧНИК</span>
            <span class="preview-menu">•••</span>
          </div>
          <div class="employee-preview">
            <div class="employee-avatar">АК</div>
            <div>
              <strong>Александр К.</strong>
              <span>Отдел разработки</span>
            </div>
            <span class="online-dot"></span>
          </div>
          <div class="preview-divider"></div>
          <div class="preview-contact"><span>✉</span> email@example.com</div>
          <div class="preview-contact"><span>⌕</span> +7 (000) 000-00-00</div>
        </div>

        <div class="preview-card preview-card--calendar">
          <div class="preview-topline">
            <span>ОТПУСКА</span>
            <span class="calendar-month">ДЕКАБРЬ 2026</span>
          </div>
          <div class="calendar-days">
            <span>ПН</span><span>ВТ</span><span>СР</span><span>ЧТ</span><span>ПТ</span>
          </div>
          <div class="calendar-dates">
            <span>7</span><span>8</span><span class="date-active">9</span
            ><span class="date-range">10</span><span class="date-range">11</span>
          </div>
          <div class="calendar-legend"><span></span> Запланированный отпуск</div>
        </div>

        <div class="preview-card preview-card--document">
          <div class="document-icon">PDF</div>
          <div class="document-copy">
            <span>ПОСЛЕДНИЙ ДОКУМЕНТ</span>
            <strong>Правила внутреннего распорядка</strong>
            <small>Обновлено 09.12.2026</small>
          </div>
        </div>

        <div class="visual-bubble">
          <span class="bubble-symbol">✳</span>
        </div>
      </div>

      <div class="hero-bottomline" aria-hidden="true"></div>
    </section>

    <section class="sections-section">
      <div class="section-heading">
        <div>
          <span class="section-kicker">БЫСТРЫЙ ДОСТУП</span>
          <h2>Выберите нужный раздел</h2>
        </div>
        <p>Основные инструменты команды собраны в одном месте.</p>
      </div>
      <div class="section-grid">
        <RouterLink v-for="item in shortcuts" :key="item.number" :to="item.to" class="section-card">
          <div class="section-card__top">
            <span>{{ item.number }}</span>
            <span class="section-card__icon" aria-hidden="true">
              <svg v-if="item.icon === 'people'" viewBox="0 0 24 24" fill="none">
                <path
                  d="M16 20v-1.6a3.4 3.4 0 0 0-3.4-3.4H6.4A3.4 3.4 0 0 0 3 18.4V20m9-12a3.5 3.5 0 1 1-7 0 3.5 3.5 0 0 1 7 0Zm4 1h5m-2.5-2.5v5"
                  stroke="currentColor"
                  stroke-width="1.7"
                  stroke-linecap="round"
                />
              </svg>
              <svg v-else-if="item.icon === 'calendar'" viewBox="0 0 24 24" fill="none">
                <rect
                  x="3"
                  y="5"
                  width="18"
                  height="16"
                  rx="3"
                  stroke="currentColor"
                  stroke-width="1.7"
                />
                <path
                  d="M7 3v4m10-4v4M3 10h18"
                  stroke="currentColor"
                  stroke-width="1.7"
                  stroke-linecap="round"
                />
              </svg>
              <svg v-else-if="item.icon === 'document'" viewBox="0 0 24 24" fill="none">
                <path
                  d="M7 3h7l5 5v13H7a2 2 0 0 1-2-2V5a2 2 0 0 1 2-2Z"
                  stroke="currentColor"
                  stroke-width="1.7"
                  stroke-linejoin="round"
                />
                <path
                  d="M14 3v6h5M9 14h6m-6 3h6"
                  stroke="currentColor"
                  stroke-width="1.7"
                  stroke-linecap="round"
                />
              </svg>
              <svg v-else viewBox="0 0 24 24" fill="none">
                <circle cx="12" cy="12" r="9" stroke="currentColor" stroke-width="1.7" />
                <path
                  d="M9.7 9a2.4 2.4 0 1 1 4.1 1.7c-1.1 1.1-1.8 1.4-1.8 3m0 3h.01"
                  stroke="currentColor"
                  stroke-width="1.7"
                  stroke-linecap="round"
                />
              </svg>
            </span>
          </div>
          <h3>{{ item.title }}</h3>
          <p>{{ item.description }}</p>
          <span class="section-card__action">{{ item.action }}</span>
        </RouterLink>
      </div>
    </section>

    <section class="news-section">
      <div class="news-heading">
        <div>
          <span class="section-kicker">ВНУТРЕННИЕ НОВОСТИ</span>
          <h2>Что нового?</h2>
        </div>
        <span class="news-label">ДЕКАБРЬ 2026</span>
      </div>
      <div class="news-list">
        <article v-for="item in news" :key="item.title" class="news-item">
          <time>{{ item.date }}</time>
          <div class="news-item__body">
            <span>{{ item.category }}</span>
            <h3>{{ item.title }}</h3>
            <p>{{ item.text }}</p>
          </div>
        </article>
      </div>
    </section>
  </div>
</template>

<style scoped lang="scss" src="../assets/styles/home.scss"></style>
