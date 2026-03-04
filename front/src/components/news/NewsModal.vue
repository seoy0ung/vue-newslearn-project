<template>
  <Teleport to="body">
    <div v-if="show" class="modal-overlay" @click.self="close">
      <div class="modal-content">
        <!-- 헤더 -->
        <div class="modal-header">
          <div class="header-left">
            <h2 class="modal-title">{{ newsData?.title || '기사 상세' }}</h2>

            <!-- 메타 -->
            <div v-if="newsData" class="title-meta">
              <span class="meta-pill">{{ newsData.category?.name || '카테고리' }}</span>
              <span class="meta-dot">•</span>
              <span class="news-date">{{ formatDate(newsData.published_at) }}</span>
            </div>

            <!-- 후속기사 알림 -->
            <div v-if="newsData?.follow_up_of" class="follow-up-notice">
              <span class="follow-up-icon">🔄</span>
              <div class="follow-up-content">
                <p class="follow-up-text">
                  이 기사는 <strong>{{ truncateTitle(newsData.follow_up_of.title) }}</strong>의 후속기사입니다
                </p>
                <button class="follow-up-link" @click="viewOriginalArticle">
                  → 선행기사 보러가기
                </button>
              </div>
            </div>
          </div>

          <div class="header-actions">
            <!-- 스크랩 -->
            <button
              v-if="authStore.isAuthenticated && newsData"
              class="icon-btn"
              @click="handleScrap"
              :title="newsData.is_scraped ? '스크랩 취소' : '스크랩'"
            >
              <span class="heart" :class="{ active: newsData.is_scraped }">
                {{ newsData.is_scraped ? '❤️' : '🤍' }}
              </span>
            </button>

            <button class="close-btn" @click="close">✕</button>
          </div>
        </div>

        <!-- 로딩 -->
        <div v-if="loading" class="modal-body">
          <div class="loading-container">
            <div class="loading"></div>
            <p>기사를 불러오는 중...</p>
          </div>
        </div>

        <!-- 내용 -->
        <div v-else-if="newsData" class="modal-body">
          <!-- 이미지 + 퀴즈 2컬럼 -->
          <div class="top-layout">
            <!-- LEFT: 이미지 -->
            <div class="hero-media" v-if="newsData.image_url">
              <img :src="newsData.image_url" :alt="newsData.title" />
            </div>

            <div v-else class="hero-media empty" aria-label="기사 이미지 없음">
              <div class="empty-img" role="img" aria-label="뉴스 아이콘">
                <span class="emoji">📰</span>
              </div>
            </div>


            <!-- RIGHT: 퀴즈 영역 (스포츠/연예 제외!) -->
            <div v-if="!isSimpleCategory" class="quiz-panel">
              <!-- 기존 퀴즈 패널 코드 그대로 -->
              <div v-if="!hasQuizResult && canTakeQuiz" class="quiz-glass">
                <div class="quiz-content">
                  <p class="panel-title">📝 퀴즈</p>
                  <Button variant="primary" @click="handleStartQuiz">
                    퀴즈 풀기
                  </Button>
                </div>
              </div>

              <!-- 관심분야이고 퀴즈 푼 경우 - 결과 표시 -->
              <div v-else-if="hasQuizResult && isInterestCategory" class="quiz-result-card">
                <!-- 👆 isInterestCategory 조건 추가! -->
                <div class="result-badge" :style="{ borderColor: quizRank.color }">
                  <div class="badge-emoji">{{ quizRank.emoji }}</div>
                  <div class="badge-label">{{ quizRank.label }}</div>
                </div>
                
                <div class="result-info">
                  <div class="score-line">
                    <span class="score-label">점수</span>
                    <span class="score-value">{{ quizScore }}점</span>
                  </div>
                  <div class="correct-line">
                    <span class="correct-label">정답</span>
                    <span class="correct-value">
                      {{ quizResult.correct_count }} / {{ quizResult.total_count }}
                    </span>
                  </div>
                  <div class="exp-line">
                    <span class="exp-label">총 획득 EXP</span>
                    <span class="exp-value">+{{ quizResult.total_exp_from_quiz || quizResult.exp_earned }}</span>
                  </div>
                </div>

                <Button variant="primary" size="sm" @click="handleRetryQuiz">
                  다시 풀기
                </Button>
              </div>

              <!-- 관심분야 아닌 경우 안내 -->
              <div v-if="!isInterestCategory && authStore.isAuthenticated" class="aside-notice">
                <p>이 카테고리를 관심분야로 추가하면 퀴즈를 풀 수 있어요.</p>
                <Button variant="primary" size="sm" @click="handleAddInterest">
                  관심분야 추가하기
                </Button>
              </div>
            </div>
          </div>

          <!-- 요약 -->
          <article class="block">
            <div class="block-head">
              <h3>요약</h3>
              <span class="block-hint">
                난이도:
                {{ (authStore.user?.difficulty ?? 2) === 1 ? '쉬움' : (authStore.user?.difficulty ?? 2) === 3 ? '어려움' : '보통' }}
              </span>
            </div>
            <p class="block-text">{{ currentSummary }}</p>
          </article>

          <!-- 키워드 (스포츠/연예 제외!) -->
          <article v-if="!isSimpleCategory && newsData.keywords?.length" class="block">
            <div class="block-head">
              <h3>주요 키워드</h3>
            </div>

            <div class="keywords-list">
              <div
                v-for="(keyword, index) in newsData.keywords"
                :key="index"
                class="keyword-item"
                :class="`difficulty-${keyword.difficulty}`"
              >
                {{ keyword.word }}
                <div class="keyword-tooltip">
                  {{ keyword.meaning }}
                </div>
              </div>
            </div>
          </article>

          <!-- 원문 (스포츠/연예 제외!) -->
          <article v-if="!isSimpleCategory" class="block">
            <div class="block-head">
              <h3>원문</h3>
            </div>
            <div class="content-wrapper" :class="{ expanded: showFullContent }">
              <p class="content-text">{{ newsData.content }}</p>
              <div v-if="!showFullContent && isContentLong" class="content-fade"></div>
            </div>
            
            <button 
              v-if="isContentLong" 
              class="expand-btn" 
              @click="showFullContent = !showFullContent"
            >
              {{ showFullContent ? '접기 ▲' : '더보기 ▼' }}
            </button>
          </article>

          <a
            v-if="newsData.url"
            :href="newsData.url"
            target="_blank"
            class="original-link"
          >
            원문 보기 →
          </a>
        </div>
      </div>
    </div> 
  </Teleport>
</template>


<script setup>
import { ref, computed, watch, onUnmounted } from 'vue'
import { useAuthStore } from '@/stores/auth'
import { useNewsStore } from '@/stores/news'
import Button from '@/components/common/Button.vue'

const props = defineProps({
  show: Boolean,
  newsId: Number
})

const emit = defineEmits([
  'close', 
  'start-quiz', 
  'scrap-toggled', 
  'mark-read', 
  'view-original',
  'interest-updated'
])

const authStore = useAuthStore()
const newsStore = useNewsStore()

const newsData = ref(null)
const loading = ref(false)
const showFullContent = ref(false)
const quizResult = ref(null)

const isContentLong = computed(() => {
  return (newsData.value?.content?.length || 0) > 300
})

const currentSummary = computed(() => {
  if (!newsData.value) return ''

  const userDifficulty = authStore.user?.difficulty || 2

  let summary = ''
  if (userDifficulty === 1) summary = newsData.value.summary_easy
  else if (userDifficulty === 3) summary = newsData.value.summary_hard
  else summary = newsData.value.summary_medium

  if (!summary || summary.trim() === '') {
    return newsData.value.content?.substring(0, 300) + '...' || '요약 정보가 없습니다.'
  }
  return summary
})

const isInterestCategory = computed(() => {
  if (!newsData.value || !authStore.user) return false
  const userInterests = authStore.user.interest_categories || []
  const categoryId = newsData.value.category?.id
  return userInterests.includes(categoryId)
})

const canTakeQuiz = computed(() => authStore.isAuthenticated && isInterestCategory.value)

watch(
  () => [props.show, props.newsId],
  async ([isOpen, id]) => {
    if (isOpen && id) await loadNews()
  }
)

watch(
  () => props.show,
  (isOpen) => {
    if (isOpen) {
      // 모달 열릴 때: body 스크롤 막기
      document.body.style.overflow = 'hidden'
    } else {
      // 모달 닫힐 때: body 스크롤 복구
      document.body.style.overflow = ''
    }
  }
)

// 컴포넌트 언마운트 시 복구
onUnmounted(() => {
  document.body.style.overflow = ''
})

const loadNews = async () => {
  loading.value = true
  try {
    const data = await newsStore.fetchNewsDetail(props.newsId)
    newsData.value = data
    showFullContent.value = false
    
    if (authStore.isAuthenticated) {
      emit('mark-read', props.newsId)
    }
  } catch (error) {
    console.error('뉴스 로드 실패:', error)
  } finally {
    loading.value = false
  }
}

const close = () => {
  emit('close')
  newsData.value = null
  loading.value = false
}

const formatDate = (dateString) => {
  if (!dateString) return ''
  const date = new Date(dateString)
  return date.toLocaleDateString('ko-KR', { year: 'numeric', month: 'long', day: 'numeric' })
}

// 스포츠,연예 카테고리 체크
const isSimpleCategory = computed(() => {
  if (!newsData.value?.category?.name) return false
  const categoryName = newsData.value.category.name
  return categoryName === '스포츠' || categoryName === '연예'
})

// 제목 자르기
const truncateTitle = (title) => {
  if (!title) return ''
  if (title.length <= 30) return title
  return title.substring(0, 30) + '...'
}

// 선행기사 보기
const viewOriginalArticle = () => {
  if (newsData.value?.follow_up_of?.id) {
    emit('close')
    
    setTimeout(() => {
      emit('view-original', newsData.value.follow_up_of.id)
    }, 300)
  }
}

const handleScrap = async () => {
  if (!newsData.value) return

  const currentState = newsData.value.is_scraped
  const newState = !currentState

  try {
    if (currentState) await newsStore.unscrapNews(props.newsId)
    else await newsStore.scrapNews(props.newsId)

    newsData.value.is_scraped = newState
    emit('scrap-toggled', props.newsId, newState)
  } catch (error) {
    console.error('스크랩 실패:', error)
    alert('스크랩에 실패했습니다.')
  }
}

const handleStartQuiz = () => {
  emit('start-quiz', newsData.value)
}

const handleRetryQuiz = () => {
  // 기존 결과 삭제
  if (newsData.value?.quizzes?.[0]) {
    const quizId = newsData.value.quizzes[0].id
    const storageKey = `quiz:lastResult:${quizId}`
    localStorage.removeItem(storageKey)
  }
  
  // 퀴즈 시작
  emit('start-quiz', newsData.value)
}

// 퀴즈 결과 새로고침 개선
const refreshQuizResult = async () => {
  // 약간의 지연 후 새로고침 (백엔드 업데이트 대기)
  await new Promise(resolve => setTimeout(resolve, 200))
  loadQuizResult()
}

// NewsModal.vue의 handleAddInterest 수정
const handleAddInterest = async () => {
  try {
    // 현재 사용자의 관심분야 가져오기
    const currentInterests = authStore.user?.interest_categories || []
    const currentCategoryId = newsData.value?.category?.id
    
    // 이미 관심분야에 있으면 리턴
    if (currentInterests.includes(currentCategoryId)) {
      return
    }
    
    // 관심분야 추가
    const updatedInterests = [...currentInterests, currentCategoryId]
    
    await authStore.updateProfile({
      interest_categories: updatedInterests
    })
    
    // 홈페이지 새로고침을 위한 이벤트 emit
    emit('interest-updated')

  } catch (error) {
    console.error('관심분야 추가 실패:', error)
    alert('관심분야 추가에 실패했습니다. 다시 시도해주세요.')
  }
}

const loadQuizResult = () => {
  if (!newsData.value?.quizzes?.[0]) {
    quizResult.value = null
    return
  }
  
  const quizId = newsData.value.quizzes[0].id
  const storageKey = `quiz:lastResult:${quizId}`
  
  try {
    const cached = localStorage.getItem(storageKey)
    if (cached) {
      quizResult.value = JSON.parse(cached)
    } else {
      quizResult.value = null
    }
  } catch {
    quizResult.value = null
  }
}

// 퀴즈 완료 여부
const hasQuizResult = computed(() => !!quizResult.value)

// 점수 계산
const quizScore = computed(() => {
  if (!quizResult.value) return 0
  const { correct_count, total_count } = quizResult.value
  return Math.round((correct_count / total_count) * 100)
})

// 등급 정보
const quizRank = computed(() => {
  if (!quizResult.value) return null
  const { correct_count, total_count } = quizResult.value
  
  if (correct_count === total_count) {
    return { emoji: '🏆', label: '퍼펙트', color: '#10b981' }
  }
  if (correct_count === total_count - 1) {
    return { emoji: '👏', label: '굿', color: '#667eea' }
  }
  return { emoji: '💪', label: '연습중', color: '#94a3b8' }
})

watch(
  () => [props.show, props.newsId],
  async ([isOpen, id]) => {
    if (isOpen && id) {
      await loadNews()
      loadQuizResult()
    }
  }
)

// 부모 컴포넌트에서 호출할 수 있게 expose
defineExpose({
  refreshQuizResult
})

</script>


<style scoped>
.modal-overlay {
  position: fixed;
  inset: 0;
  background: rgba(0,0,0,0.7);
  display: flex;
  align-items: center;
  justify-content: center;
  z-index: 1000;
  padding: 16px;
}

.modal-content {
  background: #fff;
  border-radius: 10px;
  max-width: 1000px;
  width: 100%;
  max-height: 90vh;
  overflow-y: auto;
  box-shadow: var(--shadow-2xl);
  padding: 30px;
}

/* header */
.modal-header {
  background: white;
  border-bottom: 1px solid var(--gray-200);
  padding: 14px 16px;

  display: flex;
  align-items: flex-start;
  justify-content: space-between;
  gap: 12px;
}

.header-left{
  display: flex;
  flex-direction: column;
  gap: 6px;
  min-width: 0;
}

.title-meta{
  display: flex;
  align-items: center;
  gap: 8px;
  color: var(--gray-600);
  font-size: 0.9rem;
  flex-wrap: wrap;
}

.meta-dot{ opacity: .5; }

.modal-title {
  font-size: 1.8rem;
  font-weight: 700;
  color: var(--gray-900);
  line-height: 1.5;
}

.header-actions {
  display: flex;
  align-items: center;
  gap: 8px;
}

.icon-btn {
  width: 40px;
  height: 40px;
  border-radius: var(--radius-full);
  background: var(--gray-100);
  border: none;
  cursor: pointer;
  display: grid;
  place-items: center;
  transition: all var(--transition-base);
}
.icon-btn:hover {
  background: var(--gray-200);
  transform: scale(1.06);
}
.icon-btn.active {
  border-color: rgba(239, 68, 68, 0.35);
  background: rgba(239, 68, 68, 0.06);
}

.close-btn {
  width: 40px;
  height: 40px;
  border-radius: 999px;
  background: var(--gray-100);
  border: none;
  font-size: 1.5rem;
  cursor: pointer;
}

.modal-body { padding: 16px; }

/* top 2-col */
.top-layout {
  display: grid;
  grid-template-columns: 1fr 320px;
  gap: 16px;
  align-items: start;
  margin-bottom: 16px;
}

.hero-media {
  width: 100%;
  height: 360px;
  overflow: hidden;
  background: var(--gray-100);
}
.hero-media img { width: 100%; height: 100%; object-fit: cover; }
.hero-media.placeholder {
  display: flex;
  align-items: center;
  justify-content: center;
  color: var(--gray-400);
  font-weight: 700;
}

.side-card {
  padding: 14px;
  background: #fff;
}

.side-title {
  margin: 0 0 10px;
  font-weight: 400;
  color: var(--gray-900);
}

.meta-pill {
  padding: 6px 10px;
  border-radius: var(--radius-full);
  border: 1px solid rgba(229,231,235,1);
  background: white;
  color: var(--gray-700);
  font-weight: 700;
  font-size: 0.82rem;
}

.meta-dot { opacity: 0.5; }

.side-actions { display: grid; gap: 10px; }

.interest-notice {
  padding: 12px;
  border-radius: 14px;
  background: rgba(37, 99, 235, 0.06);
  border: 1px solid rgba(37, 99, 235, 0.12);
}
.interest-notice p {
  margin: 0 0 8px;
  color: var(--gray-700);
  font-size: 0.9rem;
}

/* stack */
.stack { display: grid; gap: 12px; }

.block {
  background: white;
  border: 1px solid rgba(229,231,235,0.9);
  border-radius: 10px;
  padding: 30px;
  margin-bottom: 10px;
}

.block-head {
  display: flex;
  align-items: baseline;
  justify-content: space-between;
  margin-bottom: 10px;
}
.block-head h3 { margin: 0; font-size: 1rem; }
.block-hint { color: var(--gray-500); font-size: 0.85rem; }

.block-text, .content-text {
  margin: 0;
  white-space: pre-line;
  line-height: 1.8;
  color: var(--gray-800);
}

.original-link {
  display: inline-flex;
  align-items: center;
  gap: 8px;
  font-weight: 700;
  color: var(--primary);
  padding: 10px 4px;
}

/* keywords */
.keywords-list {
  display: flex;
  flex-wrap: wrap;
  gap: 8px;
}

.keyword-item {
  position: relative;
  padding: 0.5rem 1rem;
  background: white;
  border: 2px solid var(--gray-300);
  border-radius: 999px;
  font-weight: 700;
  font-size: 0.9rem;
  cursor: help;
}

.keyword-item.difficulty-easy { border-color: #10b981; color: #10b981; }
.keyword-item.difficulty-medium { border-color: #f59e0b; color: #f59e0b; }
.keyword-item.difficulty-hard { border-color: #ef4444; color: #ef4444; }

.keyword-tooltip {
  position: absolute;
  bottom: 100%;
  left: 50%;
  transform: translateX(-50%) translateY(-8px);
  padding: 10px;
  background: rgba(0,0,0,0.9);
  color: white;
  border-radius: 10px;
  font-size: 0.85rem;
  width: max-content;
  max-width: 250px;
  opacity: 0;
  visibility: hidden;
  transition: 0.2s ease;
  pointer-events: none;
}
.keyword-item:hover .keyword-tooltip {
  opacity: 1;
  visibility: visible;
  transform: translateX(-50%) translateY(-12px);
}

@media (max-width: 900px) {
  .top-layout { grid-template-columns: 1fr; }
  .hero-media { height: 240px; }
}

.follow-up-notice {
  display: flex;
  gap: 10px;
  padding: 12px 14px;
  background: linear-gradient(135deg, rgba(16, 185, 129, 0.08) 0%, rgba(5, 150, 105, 0.08) 100%);
  border-left: 3px solid #10b981;
  border-radius: 8px;
  margin-top: 12px;
}

.follow-up-icon {
  font-size: 1.25rem;
  flex-shrink: 0;
}

.follow-up-content {
  flex: 1;
}

.follow-up-text {
  font-size: 0.9rem;
  color: var(--gray-700);
  line-height: 1.5;
  margin: 0 0 8px 0;
}

.follow-up-text strong {
  color: var(--gray-900);
  font-weight: 700;
}

.follow-up-link {
  background: #10b981;
  color: white;
  border: none;
  padding: 5px 12px;
  border-radius: 999px;
  font-size: 0.8rem;
  font-weight: 700;
  cursor: pointer;
  transition: all var(--transition-base);
}

.follow-up-link:hover {
  background: #059669;
  transform: translateX(2px);
}

.content-wrapper {
  position: relative;
  max-height: 180px;
  overflow: hidden;
  transition: max-height 0.4s ease;
}

.content-wrapper.expanded {
  max-height: none;
}

.content-fade {
  position: absolute;
  bottom: 0;
  left: 0;
  right: 0;
  height: 80px;
  background: linear-gradient(to bottom, transparent, white);
  pointer-events: none;
}

.expand-btn {
  width: 100%;
  margin-top: 12px;
  padding: 10px;
  border: 1px solid var(--gray-200);
  border-radius: var(--radius-xl);
  background: white;
  color: var(--primary);
  font-weight: 700;
  font-size: 0.9rem;
  cursor: pointer;
  transition: all var(--transition-base);
}

.expand-btn:hover {
  background: rgba(37, 99, 235, 0.04);
  border-color: var(--primary);
}

/* 글래스모피즘 퀴즈 시작 */
.quiz-glass {
  position: relative;
  min-height: 360px;
  display: flex;
  align-items: center;
  justify-content: center;
  border-radius: 16px;
  overflow: hidden;
  background: rgba(255, 255, 255, 0.85);
  backdrop-filter: blur(20px);
  border: 1px solid rgba(229, 231, 235, 0.6);
}


/* 뒤 배경 - 실제 문제 형식 */
.quiz-glass::before {
  content: '';
  position: absolute;
  inset: 0;
  padding: 30px 20px;
  z-index: 0;
  pointer-events: none;
  background-image: 
    linear-gradient(to bottom, 
      transparent 0%, 
      transparent 10%, 
      rgba(0, 0, 0, 0.02) 10%, 
      rgba(0, 0, 0, 0.02) 12%, 
      transparent 12%,
      transparent 30%,
      rgba(0, 0, 0, 0.02) 30%,
      rgba(0, 0, 0, 0.02) 32%,
      transparent 32%,
      transparent 35%,
      rgba(0, 0, 0, 0.02) 35%,
      rgba(0, 0, 0, 0.02) 37%,
      transparent 37%,
      transparent 40%,
      rgba(0, 0, 0, 0.02) 40%,
      rgba(0, 0, 0, 0.02) 42%,
      transparent 42%,
      transparent 45%,
      rgba(0, 0, 0, 0.02) 45%,
      rgba(0, 0, 0, 0.02) 47%,
      transparent 47%,
      transparent 60%,
      rgba(0, 0, 0, 0.02) 60%,
      rgba(0, 0, 0, 0.02) 62%,
      transparent 62%,
      transparent 70%,
      rgba(0, 0, 0, 0.02) 70%,
      rgba(0, 0, 0, 0.02) 72%,
      transparent 72%,
      transparent 75%,
      rgba(0, 0, 0, 0.02) 75%,
      rgba(0, 0, 0, 0.02) 77%,
      transparent 77%
    );
  filter: blur(8px);
  opacity: 0.4;
}

.quiz-glass::after {
  content: '1. 다음 중 올바른 설명은?\n\nA. 예씨입니다\nB. 반갑습니다\nC. 민기홍바보\nD. 임서영천재\n\n2. 다음 설명이 맞으면 O, 틀리면 X를 고르시오.\n\nA. O\nB. X\n\n3. 다음 중 가장 적절한 것은?\n\nA. 이거 문제게아니게\nB. 사실문제가아님\nC. 가짜지만진짜인척하기\nD. 블러처리나이스에요';
  position: absolute;
  inset: 0;
  padding: 30px 20px;
  font-size: 0.85rem;
  line-height: 1.8;
  color: var(--gray-500);
  white-space: pre-wrap;
  word-wrap: break-word;
  z-index: 0;
  pointer-events: none;
  filter: blur(4px);
  opacity: 0.25;
}

.quiz-start {
  text-align: center;
  padding: 16px;
  background: white;
  border-radius: 16px;
  border: 1px solid rgba(229, 231, 235, 0.9);
}

.quiz-content {
  position: relative;
  z-index: 2;
  text-align: center;
  padding: 30px;
  background: rgba(255, 255, 255, 0.9);
  border-radius: 16px;
  backdrop-filter: blur(10px);
  box-shadow: 0 8px 32px rgba(0, 0, 0, 0.08);
}

.panel-title {
  margin: 0 0 20px 0;
  font-weight: 900;
  font-size: 1.3rem;
  color: var(--gray-900);
  letter-spacing: -0.02em;
}

/* 퀴즈 결과 카드 */
.quiz-result-card {
  padding: 16px;
  background: white;
  border-radius: 16px;
  border: 1px solid rgba(229, 231, 235, 0.9);
  display: flex;
  flex-direction: column;
  gap: 14px;
  text-align: center;
}

.result-badge {
  padding: 12px;
  border-radius: 12px;
  border: 2px solid;
  background: rgba(255, 255, 255, 0.5);
}

.badge-emoji {
  font-size: 2rem;
  margin-bottom: 4px;
}

.badge-label {
  font-weight: 800;
  font-size: 1.1rem;
  color: var(--gray-900);
}

.result-info {
  display: flex;
  flex-direction: column;
  gap: 8px;
  padding: 12px;
  background: var(--gray-50);
  border-radius: 12px;
}

.score-line,
.correct-line,
.exp-line {
  display: flex;
  justify-content: space-between;
  align-items: center;
}

.score-label,
.correct-label,
.exp-label {
  font-size: 0.85rem;
  color: var(--gray-600);
  font-weight: 600;
}

.score-value {
  font-size: 1.25rem;
  font-weight: 900;
  color: var(--gray-900);
}

.correct-value {
  font-weight: 800;
  color: var(--gray-900);
}

.exp-value {
  font-weight: 800;
  background: var(--primary-gradient);
  -webkit-background-clip: text;
  -webkit-text-fill-color: transparent;
  background-clip: text;
}

.aside-notice {
  padding: 12px;
  border-radius: 14px;
  background: rgba(37, 99, 235, 0.06);
  border: 1px solid rgba(37, 99, 235, 0.12);
  text-align: center;
}

.aside-notice p {
  margin: 0 0 8px;
  color: var(--gray-700);
  font-size: 0.9rem;
}

.hero-media.empty {
  display: flex;
  align-items: center;
  justify-content: center;
  background: var(--gray-50);
  border: 1px solid var(--gray-200);
}

.empty-img {
  width: 100%;
  height: 100%;
  min-height: 120px; /* 카드 높이에 맞춰 조절 */
  display: flex;
  align-items: center;
  justify-content: center;
}

.emoji {
  font-size: 240px;        /* 크기 */
  line-height: 1;
  opacity: 0.9;
}


</style>
