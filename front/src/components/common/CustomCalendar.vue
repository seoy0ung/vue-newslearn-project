<template>
  <div class="calendar-card">
    <!-- 헤더: 연/월 이동 -->
    <div class="calendar-header">
      <button class="nav-btn" @click="changeMonth(-1)">‹</button>
      <span class="current-month">{{ currentYear }}.{{ String(currentMonth + 1).padStart(2, '0') }}</span>
      <button class="nav-btn" @click="changeMonth(1)">›</button>
    </div>

    <!-- 요일 -->
    <div class="weekdays">
      <div v-for="day in weekDays" :key="day" class="weekday">{{ day }}</div>
    </div>

    <!-- 날짜 그리드 -->
    <div class="days-grid">
      <!-- 빈 칸 (첫 주 앞부분) -->
      <div 
        v-for="n in firstDayOfMonth" 
        :key="`empty-${n}`" 
        class="day empty"
      ></div>

      <!-- 날짜 -->
      <button
        v-for="date in daysInMonth"
        :key="date"
        class="day"
        :class="{
          'today': isToday(date),
          'selected': isSelected(date),
          'future': isFuture(date)
        }"
        :disabled="isFuture(date)"
        @click="selectDate(date)"
      >
        {{ date }}
      </button>
    </div>

    <!-- 날짜 초기화 버튼 (추가) -->
    <div class="calendar-footer" v-if="modelValue">
        <button class="reset-btn" @click="resetDate">
            날짜 선택 취소
        </button>
    </div>
  </div>
</template>

<script setup>
import { ref, computed, onMounted, watch } from 'vue'

const props = defineProps({
  modelValue: {
    type: String,
    default: ''
  }
})

const emit = defineEmits(['update:modelValue', 'select-date'])

// 상태
const currentYear = ref(new Date().getFullYear())
const currentMonth = ref(new Date().getMonth()) // 0~11

const weekDays = ['일', '월', '화', '수', '목', '금', '토']

// 계산된 속성
const firstDayOfMonth = computed(() => {
  return new Date(currentYear.value, currentMonth.value, 1).getDay()
})

const daysInMonth = computed(() => {
  return new Date(currentYear.value, currentMonth.value + 1, 0).getDate()
})

// 날짜 헬퍼
const isToday = (day) => {
  const today = new Date()
  return (
    today.getFullYear() === currentYear.value &&
    today.getMonth() === currentMonth.value &&
    today.getDate() === day
  )
}

const isSelected = (day) => {
  if (!props.modelValue) return false
  const [y, m, d] = props.modelValue.split('-').map(Number)
  return (
    y === currentYear.value &&
    m === Number(currentMonth.value) + 1 && // modelValue month is 1-based
    d === day
  )
}

const isFuture = (day) => {
  const today = new Date()
  const checkDate = new Date(currentYear.value, currentMonth.value, day)
  // 오늘 이후의 날짜는 비활성화 (미래 뉴스 없음)
  return checkDate > today
}

// 액션
const changeMonth = (delta) => {
  let newMonth = currentMonth.value + delta
  let newYear = currentYear.value

  if (newMonth > 11) {
    newMonth = 0
    newYear++
  } else if (newMonth < 0) {
    newMonth = 11
    newYear--
  }

  currentMonth.value = newMonth
  currentYear.value = newYear
}

const selectDate = (day) => {
  if (isFuture(day)) return

  const y = currentYear.value
  const m = String(currentMonth.value + 1).padStart(2, '0')
  const d = String(day).padStart(2, '0')
  const dateStr = `${y}-${m}-${d}`

  emit('update:modelValue', dateStr)
  emit('select-date', dateStr)
}

const resetDate = () => {
  emit('update:modelValue', '')
  emit('select-date', '') // 빈 문자열 전달 -> 부모가 처리
}

// 초기화: modelValue가 있으면 해당 월로 이동
watch(() => props.modelValue, (newVal) => {
  if (newVal) {
    const [y, m] = newVal.split('-').map(Number)
    currentYear.value = y
    currentMonth.value = m - 1
  }
}, { immediate: true })

</script>

<style scoped>
.calendar-card {
  background: white;
  border: 1px solid var(--gray-200);
  border-radius: var(--radius-2xl);
  padding: 24px;
  box-shadow: var(--shadow-sm);
}

.calendar-header {
  display: flex;
  justify-content: space-between;
  align-items: center;
  margin-bottom: 20px;
}

.current-month {
  font-size: 1.1rem;
  font-weight: 700;
  color: var(--gray-900);
}

.nav-btn {
  background: transparent;
  border: 1px solid var(--gray-200);
  border-radius: 50%;
  width: 32px;
  height: 32px;
  display: flex;
  align-items: center;
  justify-content: center;
  color: var(--gray-600);
  cursor: pointer;
  transition: all var(--transition-base);
}

.nav-btn:hover {
  background: var(--gray-50);
  color: var(--primary);
  border-color: var(--primary);
}

.weekdays {
  display: grid;
  grid-template-columns: repeat(7, 1fr);
  margin-bottom: 10px;
  text-align: center;
}

.weekday {
  font-size: 0.85rem;
  color: var(--gray-500);
  font-weight: 600;
}

.days-grid {
  display: grid;
  grid-template-columns: repeat(7, 1fr);
  row-gap: 8px;
}

.day {
  aspect-ratio: 1;
  display: flex;
  align-items: center;
  justify-content: center;
  border: none;
  background: transparent;
  font-size: 0.95rem;
  color: var(--gray-800);
  border-radius: var(--radius-full);
  cursor: pointer;
  transition: all 0.2s;
}

.day:not(.empty):not(.future):hover {
  background: var(--gray-100);
}

.day.selected {
  background: var(--primary);
  color: white;
  font-weight: 700;
}

.day.today {
  color: var(--primary);
  font-weight: 700;
  border: 1px solid var(--primary);
}

.day.selected.today {
  color: white;
}

.day.future {
  color: var(--gray-300);
  cursor: not-allowed;
}

.day.empty {
  cursor: default;
}

.calendar-footer {
    margin-top: 16px;
    padding-top: 16px;
    border-top: 1px solid var(--gray-100);
    text-align: center;
}

.reset-btn {
    background: var(--gray-100);
    color: var(--gray-600);
    border: none;
    padding: 8px 16px;
    border-radius: var(--radius-full);
    font-size: 0.9rem;
    cursor: pointer;
    font-weight: 600;
    transition: all 0.2s;
}

.reset-btn:hover {
    background: var(--gray-200);
    color: var(--gray-800);
}
</style>
