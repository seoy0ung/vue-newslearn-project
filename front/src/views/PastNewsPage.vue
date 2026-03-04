<template>
  <div class="past-news-page">
    <NavBar />

    <div class="container main-content">
      <div class="layout-wrapper">
        <!-- 사이드바 (캘린더) -->
        <aside class="sidebar">
            <div class="sticky-calendar">
                <h2 class="sidebar-title">날짜 선택</h2>
                <CustomCalendar 
                    v-model="selectedDate" 
                    @select-date="handleDateSelect" 
                />
            </div>
        </aside>

        <!-- 메인 컨텐츠 (기사 목록) -->
        <main class="content-area">
            <div class="header-section">
                <h1 class="page-title">지난 뉴스</h1>
                <p class="page-subtitle">
                    {{ selectedDate ? `${formatDate(selectedDate)}의 소식입니다.` : '과거의 모든 뉴스를 모아봤습니다.' }}
                </p>
            </div>

            <!-- 카테고리 탭 (추가) -->
            <div class="category-section">
                <CategoryTabs :embedded="true" :show-all="true" />
            </div>

            <div class="news-section">
                <div v-if="loading" class="loading-container">
                    <div class="loading"></div>
                    <p>뉴스를 불러오는 중...</p>
                </div>

                <div v-else-if="articles.length > 0" class="news-grid">
                    <NewsCard
                        v-for="article in articles"
                        :key="article.id"
                        :news="article"
                        @click="openNewsModal(article.id)"
                        @toggle-scrap="toggleScrap(article.id)"
                    />
                </div>

                <div v-else class="empty-state">
                    <div class="empty-icon">📅</div>
                    <p class="empty-text">
                        {{ selectedDate ? '해당 날짜에 발행된 기사가 없습니다.' : '등록된 기사가 없습니다.' }}
                    </p>
                    <p class="empty-sub">다른 날짜나 카테고리를 선택해보세요.</p>
                </div>
            </div>
        </main>
      </div>
    </div>

    <!-- 모달 컴포넌트 재사용 -->
    <NewsModal
      ref="newsModalRef"
      :show="showNewsModal"
      :news-id="selectedNewsId"
      @close="closeNewsModal"
      @start-quiz="openQuizModal"
      @scrap-toggled="handleScrapToggled"
      @mark-read="handleMarkRead"
      @view-original="viewOriginalArticle"
    />

    <QuizModal
      :show="showQuizModal"
      :quiz-id="selectedQuizId"
      @close="closeQuizModal"
      @refresh-result="handleQuizResultRefresh"
    />
  </div>
</template>

<script setup>
import { ref, computed, onMounted, watch } from 'vue'
import { useNewsStore } from '@/stores/news'
import { useAuthStore } from '@/stores/auth'
import NavBar from '@/components/layout/NavBar.vue'
import NewsCard from '@/components/news/NewsCard.vue'
import NewsModal from '@/components/news/NewsModal.vue'
import QuizModal from '@/components/quiz/QuizModal.vue'
import CustomCalendar from '@/components/common/CustomCalendar.vue'
import CategoryTabs from '@/components/news/CategoryTabs.vue'
import { newsAPI } from '@/services/api'

const newsStore = useNewsStore()
const authStore = useAuthStore()

const articles = ref([])
const loading = ref(false)
const selectedDate = ref('')
const selectedCategoryName = ref(null) // 카테고리 이름 필터링용

// 모달 관련 상태
const showNewsModal = ref(false)
const selectedNewsId = ref(null)
const showQuizModal = ref(false)
const selectedQuizId = ref(null)
const newsModalRef = ref(null)

const formatDate = (dateStr) => {
    if (!dateStr) return ''
    const [y, m, d] = dateStr.split('-')
    return `${y}년 ${m}월 ${d}일`
}

const handleDateSelect = (date) => {
    selectedDate.value = date
    fetchPastNews()
}

// store의 카테고리 변경 감지
watch(() => newsStore.selectedCategory, (newCatId) => {
    // "전체" 클릭 시 -> 날짜는 유지하고 카테고리만 전체로 변경
    if (newCatId === null) {
        selectedCategoryName.value = null
        fetchPastNews()
        return
    }

    // 특정 카테고리 선택 시 -> 날짜는 유지
    const cat = newsStore.categories.find(c => c.id === newCatId)
    selectedCategoryName.value = cat ? cat.name : null
    fetchPastNews()
})


// 뉴스 가져오기
const fetchPastNews = async () => {
  loading.value = true
  articles.value = [] 
  
  try {
    const params = {}
    
    // 1. 날짜 (없으면 archive 모드)
    if (selectedDate.value) {
        params.date = selectedDate.value
    } else {
        params.scope = 'archive' // 전체 과거 뉴스
    }
    
    params.all_categories = true

    // 2. 카테고리
    if (selectedCategoryName.value) {
        params.category = selectedCategoryName.value
    }
    
    const response = await newsAPI.getNews(params)
    articles.value = response.data.results || response.data
    
    // 스크랩 상태 반영
    if (authStore.isAuthenticated) {
        await newsStore.fetchScraps()
        const scrapedIds = new Set(newsStore.scraps.map(a => a.id))
        articles.value.forEach(article => {
            article.is_scraped = scrapedIds.has(article.id)
        })
    }

  } catch (error) {
    console.error('Failed to fetch past news:', error)
    articles.value = []
  } finally {
    loading.value = false
  }
}

// 스크랩 토글
const toggleScrap = async (newsId) => {
    if (!authStore.isAuthenticated) {
        alert('로그인이 필요합니다.')
        return
    }
    
    try {
        const article = articles.value.find(n => n.id === newsId)
        if (!article) return

        if (article.is_scraped) {
            await newsStore.unscrapNews(newsId)
            article.is_scraped = false
        } else {
            await newsStore.scrapNews(newsId)
            article.is_scraped = true
        }
    } catch (error) {
        console.error('스크랩 처리 실패:', error)
    }
}


// 모달 핸들러
const openNewsModal = (newsId) => {
  selectedNewsId.value = newsId
  showNewsModal.value = true
}

const closeNewsModal = () => {
  showNewsModal.value = false
  selectedNewsId.value = null
}

const openQuizModal = (newsData) => {
  const quiz = newsData?.quizzes?.[0]
  if (!quiz) {
    alert('이 기사에는 아직 퀴즈가 없습니다.')
    return
  }
  selectedQuizId.value = quiz.id
  showQuizModal.value = true
}

const closeQuizModal = () => {
  showQuizModal.value = false
  selectedQuizId.value = null
}

const handleQuizResultRefresh = async () => {
  await new Promise(resolve => setTimeout(resolve, 150))
  newsModalRef.value?.refreshQuizResult()
}

const handleScrapToggled = (newsId, isScraped) => {
    const article = articles.value.find(n => n.id === newsId)
    if (article) {
        article.is_scraped = isScraped
    }
}

const handleMarkRead = (newsId) => {
    const article = articles.value.find(n => n.id === newsId)
    if (article) {
        article.is_read = true
    }
}

const viewOriginalArticle = (newsId) => {
    openNewsModal(newsId)
}

onMounted(() => {
    // 초기 로드: 날짜 없음 (전체 보기)
    selectedDate.value = ''
    newsStore.selectCategory(null) // 카테고리도 초기화
    selectedCategoryName.value = null
    
    // 카테고리 목록 로드 (store 채우기)
    newsStore.fetchCategories().then(() => {
        fetchPastNews()
    })
})
</script>

<style scoped>
.past-news-page {
  min-height: 100vh;
  background: var(--gray-50);
}

.main-content {
  padding-top: 100px;
  padding-bottom: 60px;
  max-width: 1400px;
  margin: 0 auto;
}

.layout-wrapper {
    display: flex;
    gap: 40px;
    align-items: flex-start;
}

/* 사이드바 */
.sidebar {
    width: 320px;
    flex-shrink: 0;
}

.sticky-calendar {
    position: sticky;
    top: 120px;
}

.sidebar-title {
    font-size: 1.2rem;
    font-weight: 800;
    color: var(--gray-900);
    margin-bottom: 16px;
    padding-left: 4px;
}

.selected-date-info {
    margin-top: 20px;
    background: white;
    padding: 20px;
    border-radius: var(--radius-xl);
    border: 1px solid var(--gray-200);
    text-align: center;
}

.label {
    font-size: 0.9rem;
    color: var(--gray-500);
    margin-bottom: 4px;
}

.date-text {
    font-size: 1.2rem;
    font-weight: 700;
    color: var(--primary);
    margin-bottom: 12px;
}

.reset-date-btn {
    background: var(--gray-100);
    border: none;
    padding: 8px 16px;
    border-radius: var(--radius-full);
    font-size: 0.9rem;
    color: var(--gray-700);
    cursor: pointer;
    transition: background 0.2s;
}

.reset-date-btn:hover {
    background: var(--gray-200);
}


/* 메인 컨텐츠 영역 */
.content-area {
    flex: 1;
    min-width: 0;
}

.header-section {
    margin-bottom: 20px;
}

.category-section {
    margin-bottom: 30px;
}

.page-title {
    font-size: 2rem;
    color: var(--gray-900);
    margin-bottom: 8px;
    font-weight: 800;
}

.page-subtitle {
    color: var(--gray-600);
    font-size: 1.1rem;
}


/* 기사 그리드 */
.news-grid {
  display: grid;
  grid-template-columns: repeat(auto-fill, minmax(280px, 1fr));
  gap: 20px;
}

/* Empty State */
.empty-state {
    text-align: center;
    padding: 80px 0;
    background: white;
    border-radius: var(--radius-2xl);
    border: 1px dashed var(--gray-300);
}

.empty-icon {
    font-size: 3rem;
    margin-bottom: 16px;
}

.empty-text {
    font-size: 1.2rem;
    color: var(--gray-800);
    font-weight: 600;
    margin-bottom: 8px;
}

.empty-sub {
    color: var(--gray-500);
}


.loading-container {
  display: flex;
  flex-direction: column;
  align-items: center;
  gap: var(--spacing-md);
  padding: 100px 0;
  color: var(--gray-600);
}

/* 반응형 */
@media (max-width: 1024px) {
    .layout-wrapper {
        flex-direction: column;
        gap: 30px;
    }
    
    .sidebar {
        width: 100%;
    }
    
    .sticky-calendar {
        position: static;
    }
    
    .selected-date-info {
        display: flex;
        align-items: center;
        justify-content: space-between;
        padding: 16px 24px;
    }
    
    .date-text {
        margin-bottom: 0;
        margin-right: auto;
        margin-left: 12px;
    }
}
</style>
