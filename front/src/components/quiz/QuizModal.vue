<!-- 퀴즈 팝업 -->
 <template>
  <Teleport to="body">
    <div v-if="show" class="modal-overlay" @click.self="handleClose">
      <div class="modal-content quiz-modal">
        <!-- 헤더 -->
        <div class="modal-header">
          <h2 class="modal-title">
            {{ showResult ? '퀴즈 결과' : '퀴즈' }}
          </h2>
          <button class="close-btn" @click="handleClose">✕</button>
        </div>
        
        <!-- 진행률 바 (새로 추가!) -->
        <div v-if="!showResult && quizData" class="progress-bar-wrapper">
          <div class="progress-bar-fill" :style="{ width: progressPercentage + '%' }"></div>
        </div>

        <!-- 로딩 -->
        <div v-if="loading" class="modal-body">
          <div class="loading-container">
            <div class="loading"></div>
            <p>퀴즈를 불러오는 중...</p>
          </div>
        </div>

        <!-- 퀴즈 풀기 -->
        <div v-else-if="!showResult && quizData" class="modal-body">
          <div class="quiz-info">
            <h3 class="quiz-title">{{ quizData.title }}</h3>
            <p class="quiz-count">총 {{ quizData.questions?.length || 0 }}문제</p>
          </div>

          <!-- 문제 리스트 -->
          <div class="questions-list" ref="listRef">
            <div
              v-for="(question, index) in quizData.questions"
              :key="question.id"
              class="question-item"
              :class="{ answered: answers[question.id] }"
              :ref="(el) => (questionRefs[index] = el)"
            >
              <div class="question-header">
                <span class="question-number">{{ index + 1 }}</span>
                <span class="question-type-badge">
                  {{ question.question_type === 'ox' ? 'O/X' : '객관식' }}
                </span>
              </div>

              <p class="question-text">{{ question.question }}</p>

              <!-- 선택지 -->
              <div class="options-list">
                <label
                  v-for="(option, optionIndex) in question.options"
                  :key="optionIndex"
                  class="option-item"
                  :class="{ selected: answers[question.id] === getOptionLabel(optionIndex) }"
                >
                  <input
                    type="radio"
                    :name="`question-${question.id}`"
                    :value="getOptionLabel(optionIndex)"
                    v-model="answers[question.id]"
                    class="option-radio"
                    @change="onSelectOption(index)"
                  />
                  <span class="option-label">{{ getOptionLabel(optionIndex) }}</span>
                  <span class="option-text">{{ option }}</span>
                </label>
              </div>
            </div>
          </div>

          <!-- 제출 버튼 -->
          <div class="modal-actions">
            <Button
              variant="primary"
              size="lg"
              :disabled="!allAnswered"
              @click="handleSubmit"
            >
              제출하기
            </Button>
          </div>

          <p v-if="!allAnswered" class="submit-hint">
            모든 문제를 풀어주세요
          </p>
        </div>

        <!-- 결과 화면 (NEW v2) -->
        <div v-else-if="showResult && resultData" class="modal-body">
          <div class="result-wrap">
            <div class="result-hero">
              <div class="result-badge" :class="rankInfo?.code">
                <div class="badge-emoji">{{ rankInfo?.emoji }}</div>
                <div class="badge-title">{{ rankInfo?.label }}</div>
                <div class="badge-desc">{{ rankInfo?.desc }}</div>
              </div>

              <div class="result-summary">
                <div class="summary-item">
                  <div class="label">맞은 개수</div>
                  <div class="value">
                    {{ resultData.correct_count }} <span class="slash">/</span> {{ resultData.total_count }}
                  </div>
                </div>

                <div class="summary-item">
                  <div class="label">획득 경험치</div>
                  <div class="value exp">+{{ resultData.exp_earned }} EXP</div>
                </div>
              </div>
            </div>

            <!-- 오답 리스트는 그대로 -->
            <div v-if="resultData.wrong_answers?.length > 0" class="wrong-answers">
              <h4 class="section-title">틀린 문제</h4>
              ...
            </div>

            <div class="modal-actions result-actions">
              <Button v-if="resultData.correct_count < resultData.total_count" variant="primary" @click="handleRetry">
                다시 풀기
              </Button>
              <Button variant="outline" @click="handleClose">닫기</Button>
            </div>
          </div>
        </div>
      </div>
    </div>
  </Teleport>
</template>

<script setup>
import { ref, computed, watch, nextTick, onUnmounted } from 'vue'
import { useNewsStore } from '@/stores/news'
import { useAuthStore } from '@/stores/auth'
import Button from '@/components/common/Button.vue'

const props = defineProps({
  show: Boolean,
  quizId: Number
})

const emit = defineEmits(['close', 'refresh-result']) 

const newsStore = useNewsStore()
const authStore = useAuthStore()

const quizData = ref(null)
const resultData = ref(null)
const answers = ref({})
const loading = ref(false)
const showResult = ref(false)
const listRef = ref(null)
const questionRefs = ref([])

const STORAGE_KEY = computed(() => `quiz:lastResult:${props.quizId ?? 'none'}`)

const allAnswered = computed(() => {
  if (!quizData.value?.questions) return false
  return quizData.value.questions.every(q => answers.value[q.id])
})

/** 열릴 때: (1) 최근 결과 있으면 복원, (2) 없으면 퀴즈 로드 */
watch(
  () => [props.show, props.quizId],
  async ([isOpen, id]) => {
    if (!isOpen || !id) return
    await boot()
  }
)

watch(
  () => [props.show, props.quizId],
  async ([isOpen, id]) => {
    if (!isOpen && id) {
      // 모달이 닫힐 때 부모 새로고침
      emit('refresh-result')
    }
    
    if (isOpen && id) {
      await boot()
    }
  }
)

onUnmounted(() => {
  document.body.style.overflow = ''
})

const boot = async () => {
  // 초기화
  loading.value = true
  quizData.value = null
  answers.value = {}
  resultData.value = null
  showResult.value = false

  // 1) 최근 결과가 있으면 우선 보여주기
  const cached = readCachedResult()
  if (cached) {
    resultData.value = cached
    showResult.value = true
    loading.value = false
    return
  }

  // 2) 없으면 문제 로드
  try {
    const data = await newsStore.startQuiz(props.quizId)
    quizData.value = data
  } catch (error) {
    console.error('퀴즈 로드 실패:', error)
  } finally {
    loading.value = false
  }
}

const readCachedResult = () => {
  try {
    const raw = localStorage.getItem(STORAGE_KEY.value)
    if (!raw) return null
    const parsed = JSON.parse(raw)

    // 간단한 유효성 체크
    if (!parsed || typeof parsed.score !== 'number') return null
    return parsed
  } catch {
    return null
  }
}

const onSelectOption = async (index) => {
  await nextTick()
  
  const nextIndex = index + 1
  const container = listRef.value
  const nextEl = questionRefs.value[nextIndex]
  
  if (!container || !nextEl) return

  // 스크롤 위치 계산 (컨테이너 기준!)
  const containerRect = container.getBoundingClientRect()
  const elementRect = nextEl.getBoundingClientRect()
  
  // 현재 스크롤 + 다음 요소의 상대 위치
  const scrollTarget = container.scrollTop + (elementRect.top - containerRect.top) - 10
  
  container.scrollTo({
    top: scrollTarget,
    behavior: 'smooth'
  })
}

const writeCachedResult = (result) => {
  try {
    localStorage.setItem(STORAGE_KEY.value, JSON.stringify(result))
  } catch (e) {
    console.warn('결과 저장 실패(스토리지):', e)
  }
}

const clearCachedResult = () => {
  try {
    localStorage.removeItem(STORAGE_KEY.value)
  } catch {}
}

const getOptionLabel = (index) => {
  const labels = ['A', 'B', 'C', 'D', 'E']
  return labels[index] || String(index + 1)
}

const handleSubmit = async () => {
  if (!props.quizId) return
  loading.value = true

  try {
    const formattedAnswers = Object.entries(answers.value).map(([questionId, answer]) => ({
      question_id: parseInt(questionId),
      answer
    }))

    const result = await newsStore.submitQuiz(props.quizId, formattedAnswers)
    resultData.value = result
    showResult.value = true

    // 결과 저장
    writeCachedResult(result)

    // 경험치/레벨 반영
    await authStore.fetchProfile()
    
    // 즉시 부모에게 새로고침 요청!
    emit('refresh-result')
    
  } catch (error) {
    console.error('퀴즈 제출 실패:', error)
    alert('퀴즈 제출에 실패했습니다. 다시 시도해주세요.')
  } finally {
    loading.value = false
  }
}

/** 다시풀기 = 캐시 지우고 새로 시작 */
const handleRetry = async () => {
  if (!props.quizId) return
  loading.value = true

  try {
    clearCachedResult()

    const data = await newsStore.retryQuiz(props.quizId)
    quizData.value = data
    answers.value = {}
    showResult.value = false
    resultData.value = null
  } catch (error) {
    console.error('재시험 시작 실패:', error)
    alert('다시 풀기에 실패했습니다.')
  } finally {
    loading.value = false
  }
}

const handleClose = () => {
  emit('close')
  
  // 결과 있으면 새로고침 요청
  if (showResult.value) {
    emit('refresh-result')
  }

  // UI 정리
  quizData.value = null
  answers.value = {}
  loading.value = false
  showResult.value = false
  resultData.value = null
}



const getRank = (correct, total) => {
  if (!total) return { code: 'normal', label: '참여', emoji: '✨', desc: '첫 도전 좋아요!' }
  if (correct === total) return { code: 'excellent', label: '퍼펙트', emoji: '🏆', desc: '완벽하게 이해했어요!' }
  if (correct === total - 1) return { code: 'good', label: '굿', emoji: '👏', desc: '거의 다 맞았어요!' }
  return { code: 'normal', label: '연습중', emoji: '💪', desc: '조금만 더 해봐요!' }
}

const rankInfo = computed(() => {
  if (!resultData.value) return null
  return getRank(resultData.value.correct_count, resultData.value.total_count)
})

const progressPercentage = computed(() => {
  if (!quizData.value?.questions) return 0
  const answered = Object.keys(answers.value).length
  const total = quizData.value.questions.length
  return (answered / total) * 100
})

</script>

<style scoped>
.modal-overlay {
  position: fixed;
  inset: 0;
  background: rgba(0, 0, 0, 0.75);
  display: flex;
  align-items: center;
  justify-content: center;
  z-index: 2000;
  padding: 16px;
}

.quiz-modal {
  max-width: 700px;
  border-radius: 20px;
}

.progress-bar-wrapper {
  height: 4px;
  background: var(--gray-200);
  position: relative;
}

.progress-bar-fill {
  height: 100%;
  background: var(--primary-gradient);
  transition: width 0.3s ease;
}

.modal-header {
  padding: 18px 22px;
  border-bottom: 1px solid var(--gray-200);
  display: flex;
  align-items: center;
  justify-content: space-between;
}

.modal-title {
  font-size: 1.15rem;
  font-weight: 800;
  letter-spacing: -0.01em;
  margin: 0;
}

.modal-body {
  padding: 20px 22px;
}

.quiz-info {
  background: var(--gray-50);
  border-radius: 14px;
  padding: 16px;
  margin-bottom: 16px;
  border: 1px solid var(--gray-200);
}

.quiz-title {
  font-size: 1.1rem;
  font-weight: 700;
  margin: 0 0 8px 0;
  color: var(--gray-900);
}

.quiz-count {
  color: var(--gray-600);
  font-size: 0.85rem;
  margin: 0;
}

/* 문제 리스트 스크롤 */
.questions-list {
  max-height: 450px;
  overflow-y: auto;
  padding-right: 6px;
  margin-bottom: 16px;
  scroll-behavior: smooth;
  scroll-padding-top: 20px;
}

.questions-list::-webkit-scrollbar {
  width: 8px;
}
.questions-list::-webkit-scrollbar-thumb {
  background: rgba(148, 163, 184, 0.35);
  border-radius: 999px;
}
.questions-list::-webkit-scrollbar-track {
  background: transparent;
}

.question-item {
  background: white;
  border-radius: 16px;
  padding: 18px;
  border: 1px solid var(--gray-200);
  box-shadow: 0 4px 10px rgba(15, 23, 42, 0.04);
  margin-bottom: 16px;
  transition: border-color 0.2s ease;
}

.question-item:last-child {
  margin-bottom: 0;
}

.question-item.answered {
  border-color: rgba(102, 126, 234, 0.3);
}

.question-header {
  display: flex;
  align-items: center;
  justify-content: space-between;
  margin-bottom: 14px;
}

.question-number {
  display: inline-flex;
  align-items: center;
  justify-content: center;
  width: 28px;
  height: 28px;
  font-size: 0.85rem;
  background: var(--primary-gradient);
  color: white;
  font-weight: 700;
  border-radius: var(--radius-full);
}

.question-type-badge {
  font-size: 0.7rem;
  padding: 4px 10px;
  background: var(--gray-100);
  border-radius: var(--radius-full);
  font-weight: 600;
  color: var(--gray-600);
}

.question-text {
  font-size: 1rem;
  font-weight: 600;
  line-height: 1.65;
  margin: 0 0 14px 0;
  color: var(--gray-900);
}

.options-list {
  display: flex;
  flex-direction: column;
  gap: 10px;
}

.option-item {
  display: flex;
  align-items: center;
  gap: 12px;
  padding: 14px;
  background: white;
  border: 2px solid var(--gray-200);
  border-radius: 12px;
  cursor: pointer;
  transition: all var(--transition-base);
}

.option-item:hover {
  border-color: var(--primary);
  background: rgba(37, 99, 235, 0.04);
}

.option-item.selected {
  border-color: var(--primary);
  background: rgba(37, 99, 235, 0.08);
}

.option-radio {
  width: 18px;
  height: 18px;
  cursor: pointer;
}

.option-label {
  display: inline-flex;
  align-items: center;
  justify-content: center;
  width: 26px;
  height: 26px;
  background: var(--gray-100);
  border-radius: var(--radius-full);
  font-weight: 700;
  font-size: 0.8rem;
  color: var(--gray-700);
}

.option-item.selected .option-label {
  background: var(--primary);
  color: white;
}

.option-text {
  flex: 1;
  font-size: 0.9375rem;
  line-height: 1.5;
  color: var(--gray-800);
}

/* 제출 버튼 영역 */
.modal-actions {
  display: flex;
  gap: 10px;
  justify-content: center;
}

.submit-hint {
  text-align: center;
  color: var(--gray-500);
  font-size: 0.875rem;
  margin: 12px 0 0 0;
}

/* 결과 화면 */
.result-wrap {
  display: flex;
  flex-direction: column;
  gap: 20px;
}

.result-hero {
  display: grid;
  grid-template-columns: 240px 1fr;
  gap: 18px;
  padding: 18px;
  border-radius: 18px;
  border: 1px solid var(--gray-200);
  background: linear-gradient(135deg, rgba(102, 126, 234, 0.08), rgba(240, 147, 251, 0.06));
}

.result-badge {
  background: rgba(255,255,255,0.8);
  border: 1px solid rgba(229,231,235,0.9);
  border-radius: 18px;
  padding: 16px;
  display: flex;
  flex-direction: column;
  justify-content: center;
  gap: 8px;
  text-align: center;
}

.result-badge.excellent { border-color: rgba(16,185,129,0.35); }
.result-badge.good { border-color: rgba(102,126,234,0.35); }
.result-badge.normal { border-color: rgba(148,163,184,0.35); }

.badge-emoji { font-size: 38px; line-height: 1; }
.badge-title { font-size: 1.25rem; font-weight: 900; color: var(--gray-900); margin: 0; }
.badge-desc { font-size: 0.95rem; color: var(--gray-700); font-weight: 600; margin: 0; }

.result-summary {
  display: flex;
  flex-direction: column;
  justify-content: center;
  gap: 14px;
}

.summary-item {
  display: flex;
  align-items: baseline;
  justify-content: space-between;
  padding: 12px 14px;
  border-radius: 14px;
  background: rgba(255, 255, 255, 0.75);
  border: 1px solid rgba(229, 231, 235, 0.9);
}

.summary-item .label {
  color: var(--gray-600);
  font-weight: 700;
  font-size: 0.9rem;
}

.summary-item .value {
  font-weight: 900;
  color: var(--gray-900);
  font-size: 1.05rem;
}

.summary-item .value .slash {
  opacity: 0.4;
  margin: 0 6px;
}

.summary-item .value.exp {
  background: var(--primary-gradient);
  -webkit-background-clip: text;
  -webkit-text-fill-color: transparent;
  background-clip: text;
}

.result-actions {
  justify-content: flex-end;
  padding-top: 10px;
}

.close-btn {
  width: 40px;
  height: 40px;
  border-radius: 999px;
  background: var(--gray-100);
  border: 1px solid var(--gray-200);
  cursor: pointer;
  display: inline-flex;
  align-items: center;
  justify-content: center;
  font-size: 18px;
  line-height: 1;
  color: var(--gray-700);
  transition: transform 0.15s ease, background 0.15s ease;
}

.close-btn:hover {
  background: var(--gray-200);
  transform: scale(1.05);
}

@media (max-width: 768px) {
  .result-hero {
    grid-template-columns: 1fr;
  }
  .result-actions {
    flex-direction: column;
  }
  .modal-actions {
    margin-top: 24px;
    padding-top: 16px;
    border-top: 1px solid var(--gray-200);
  }
}
</style>