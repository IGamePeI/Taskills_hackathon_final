<script setup lang="ts">
import { computed, onMounted, onUnmounted, ref } from 'vue'
import { vacationsApi } from '@/api/vacations.api'
import type { Vacation } from '@/types/vacation'

interface CalendarDay {
  date: Date
  isoDate: string
  isCurrentMonth: boolean
}

const vacations = ref<Vacation[]>([])
const currentMonth = ref(new Date(new Date().getFullYear(), new Date().getMonth(), 1))
const isLoading = ref(false)
const errorMessage = ref('')

let currentController: AbortController | null = null

const monthTitle = computed(() =>
  currentMonth.value.toLocaleDateString('ru-RU', {
    month: 'long',
    year: 'numeric',
  }),
)

// преобразуем дату в YYYY-MM-DD без смещения часового пояса
function formatIsoDate(date: Date): string {
  const year = date.getFullYear()
  const month = String(date.getMonth() + 1).padStart(2, '0')
  const day = String(date.getDate()).padStart(2, '0')

  return `${year}-${month}-${day}`
}

// формируем дни календаря, начиная с понедельника
const calendarDays = computed<CalendarDay[]>(() => {
  const year = currentMonth.value.getFullYear()
  const month = currentMonth.value.getMonth()

  const firstDay = new Date(year, month, 1)
  const lastDay = new Date(year, month + 1, 0)

  // получаем смещение первого дня относительно понедельника
  const offset = (firstDay.getDay() + 6) % 7

  const daysCount = offset + lastDay.getDate()
  const totalCells = Math.ceil(daysCount / 7) * 7

  return Array.from({ length: totalCells }, (_, index) => {
    const date = new Date(year, month, index - offset + 1)

    return {
      date,
      isoDate: formatIsoDate(date),
      isCurrentMonth: date.getMonth() === month,
    }
  })
})

// загружаем отпуска за выбранный месяц
async function loadVacations() {
  currentController?.abort()

  const controller = new AbortController()
  currentController = controller

  const year = currentMonth.value.getFullYear()
  const month = currentMonth.value.getMonth()

  const dateFrom = formatIsoDate(new Date(year, month, 1))
  const dateTo = formatIsoDate(new Date(year, month + 1, 0))

  isLoading.value = true
  errorMessage.value = ''

  try {
    vacations.value = await vacationsApi.getVacations(
      {
        date_from: dateFrom,
        date_to: dateTo,
      },
      controller.signal,
    )
  } catch (error) {
    if (error instanceof Error && error.name === 'AbortError') {
      return
    }

    errorMessage.value =
      error instanceof Error ? error.message : 'Не удалось загрузить график отпусков'
  } finally {
    if (currentController === controller) {
      isLoading.value = false
    }
  }
}

// переключаем календарь на предыдущий месяц
function previousMonth() {
  currentMonth.value = new Date(
    currentMonth.value.getFullYear(),
    currentMonth.value.getMonth() - 1,
    1,
  )

  loadVacations()
}

// переключаем календарь на следующий месяц
function nextMonth() {
  currentMonth.value = new Date(
    currentMonth.value.getFullYear(),
    currentMonth.value.getMonth() + 1,
    1,
  )

  loadVacations()
}

// возвращаем календарь к текущему месяцу
function goToCurrentMonth() {
  const today = new Date()
  currentMonth.value = new Date(today.getFullYear(), today.getMonth(), 1)
  loadVacations()
}

// получаем отпуска, которые пересекаются с конкретным днём
function getDayVacations(date: string): Vacation[] {
  return vacations.value.filter((vacation) => {
    const startDate = vacation.start_date.slice(0, 10)
    const endDate = vacation.end_date.slice(0, 10)

    return startDate <= date && endDate >= date
  })
}

// составляем ФИО сотрудника
function getFullName(vacation: Vacation): string {
  const user = vacation.user

  return [user.last_name, user.name, user.patronymic].filter(Boolean).join(' ')
}

onMounted(() => {
  loadVacations()
})

onUnmounted(() => {
  currentController?.abort()
})
</script>

<template>
  <section class="vacations-page">
    <div class="vacations-heading">
      <div>
        <span class="vacations-kicker">РАБОЧЕЕ ПРОСТРАНСТВО</span>
        <h1>График отпусков</h1>
        <p class="vacations-description">
          Планируйте отдых и следите за отсутствием коллег.
        </p>
      </div>

      <div class="vacations-count">
        <span class="vacations-count__number">{{ vacations.length }}</span>
        <span class="vacations-count__label">отпусков в месяце</span>
      </div>
    </div>

    <div class="vacations-toolbar">
      <div class="vacations-toolbar__navigation">
        <button
          class="vacations-nav-button"
          type="button"
          aria-label="Предыдущий месяц"
          @click="previousMonth"
        >
          <svg viewBox="0 0 24 24" fill="none" aria-hidden="true">
            <path
              d="m15 18-6-6 6-6"
              stroke="currentColor"
              stroke-width="1.8"
              stroke-linecap="round"
              stroke-linejoin="round"
            />
          </svg>
        </button>

        <h2>{{ monthTitle }}</h2>

        <button
          class="vacations-nav-button"
          type="button"
          aria-label="Следующий месяц"
          @click="nextMonth"
        >
          <svg viewBox="0 0 24 24" fill="none" aria-hidden="true">
            <path
              d="m9 18 6-6-6-6"
              stroke="currentColor"
              stroke-width="1.8"
              stroke-linecap="round"
              stroke-linejoin="round"
            />
          </svg>
        </button>
      </div>

      <button class="vacations-today-button" type="button" @click="goToCurrentMonth">
        Сегодня
      </button>
    </div>

    <div class="vacations-legend">
      <span class="vacations-legend__item">
        <span class="vacations-legend__dot vacations-legend__dot--approved"></span>
        Одобрен
      </span>

      <span class="vacations-legend__item">
        <span class="vacations-legend__dot vacations-legend__dot--planned"></span>
        Запланирован
      </span>

      <span class="vacations-legend__item">
        <span class="vacations-legend__dot vacations-legend__dot--rejected"></span>
        Отклонён
      </span>
    </div>

    <div class="vacations-calendar">
      <div class="vacations-calendar__weekdays">
        <span v-for="weekday in ['Пн', 'Вт', 'Ср', 'Чт', 'Пт', 'Сб', 'Вс']" :key="weekday">
          {{ weekday }}
        </span>
      </div>

      <div v-if="isLoading" class="vacations-state">
        <span class="vacations-loader"></span>
        <p>Загружаем график отпусков...</p>
      </div>

      <div v-else-if="errorMessage" class="vacations-state vacations-state--error">
        <h2>Не удалось загрузить график</h2>
        <p>{{ errorMessage }}</p>
        <button type="button" class="vacations-retry" @click="loadVacations">
          Повторить загрузку
        </button>
      </div>

      <div v-else class="vacations-calendar__grid">
        <div
          v-for="day in calendarDays"
          :key="day.isoDate"
          class="vacations-day"
          :class="{ 'vacations-day--outside': !day.isCurrentMonth }"
        >
          <span class="vacations-day__number">
            {{ day.date.getDate() }}
          </span>

          <div class="vacations-day__events">
            <div
              v-for="vacation in getDayVacations(day.isoDate).slice(0, 2)"
              :key="vacation.id"
              class="vacation-chip"
              :class="`vacation-chip--${vacation.status}`"
              :title="`${getFullName(vacation)}: ${vacation.start_date} — ${vacation.end_date}`"
            >
              {{ getFullName(vacation) }}
            </div>

            <span
              v-if="getDayVacations(day.isoDate).length > 2"
              class="vacations-day__more"
            >
              + ещё {{ getDayVacations(day.isoDate).length - 2 }}
            </span>
          </div>
        </div>
      </div>
    </div>

    <p v-if="!isLoading && !errorMessage && vacations.length === 0" class="vacations-empty">
      На этот месяц отпусков пока нет.
    </p>
  </section>
</template>

<style scoped lang="scss" src="../assets/styles/vacations.scss"></style>
