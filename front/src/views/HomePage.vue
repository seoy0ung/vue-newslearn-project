<template>
  <div class="home-page" @mousemove="handleMouseMove">
    <NavBar />
    <!-- 시점 변화 배경 -->
    <div class="animated-bg">
      <!-- 레이어 1: 가장 먼 배경 (느리게) -->
      <div 
        class="mouse-blob blob-layer-1" 
        :style="{ 
          transform: `translate(${parallaxX * 0.3}px, ${parallaxY * 0.3}px)` 
        }"
      ></div>
      
      <!-- 레이어 2: 중간 거리 -->
      <div 
        class="mouse-blob blob-layer-2" 
        :style="{ 
          transform: `translate(${parallaxX * 0.55}px, ${parallaxY * 0.55}px)` 
        }"
      ></div>
      
      <!-- 레이어 3: 가장 가까운 배경 (빠르게) -->
      <div 
        class="mouse-blob blob-layer-3" 
        :style="{ 
          transform: `translate(${parallaxX * 0.7}px, ${parallaxY * 0.7}px)` 
        }"
      ></div>
    </div>

    <!-- 중앙 Hero (더 넓게 + 서비스명 중앙) -->
    <section class="hero">
      <div class="hero-inner">
        <p class="hero-kicker">하루 10분으로 세상 알기,</p>

        <img src="/logo1.png" alt="NewsLearn" class="hero-logo" />

        <!-- 로그인/비로그인 문구 다르게 -->
        <p class="hero-greeting" v-if="authStore.isAuthenticated">
          {{ authStore.user?.nickname || '○○○' }}님, 오늘도 반갑습니다.
        </p>
        <p class="hero-greeting" v-else>
          
        </p>

        <!-- 검색 (홈 중앙) -->
        <div class="hero-search">
          <input
            v-model="searchQuery"
            type="text"
            placeholder="검색어를 입력하세요..."
            @keyup.enter="handleSearch"
          />
          <button class="hero-search-btn" @click="handleSearch" aria-label="검색">
            🔍
          </button>
        </div>
      </div>
    </section>

    <div class="container home-wide">
      <!-- 로그인 시 -->
      <template v-if="authStore.isAuthenticated">
        <!-- 블록 1: 관심 분야 (블록 안에 탭 + 기사 그리드) -->
        <section class="panel">
          <div class="panel-head">
            <h2 class="panel-title">{{ authStore.user?.nickname || '○○○' }}님의 관심 분야</h2>
            <hr/>
          </div>

          <div class="panel-tabs">
            <CategoryTabs :embedded="true" />
          </div>

          <div class="panel-body">
            <div class="news-grid">
              <NewsCard
                v-for="article in filteredNews"
                :key="article.id"
                :news="article"
                :show-category-badge="false"
                @click="openNewsModal(article.id)"
                @toggle-scrap="toggleScrap(article.id)"
              />
            </div>
          </div>
        </section>

        <!-- 블록2: 추천기사 -->
        <section v-if="otherCategoryNews.length > 0" class="panel panel-gap">
          <div class="panel-head">
            <h2 class="panel-title">이런 기사는 어때요?</h2>
            <hr/>
            <p class="panel-subtitle">관심분야 외 추천 기사</p>
          </div>

          <div class="panel-body">
            <div class="recommended-grid">
              <NewsCard
                v-for="article in otherCategoryNews"
                :key="article.id"
                :news="article"
                @click="openNewsModal(article.id)"
                @toggle-scrap="toggleScrap(article.id)"
              />
            </div>
          </div>
        </section>
      </template>

      <!-- 비로그인 시 -->
      <template v-else>
        <section class="panel">
          <div class="panel-head">
            <h2 class="panel-title">오늘의 추천기사</h2>
            <p class="panel-subtitle">{{ todayDateText }}</p>
          </div>

          <div class="panel-body">
            <div class="recommended-grid">
              <NewsCard
                v-for="article in allCategoryNews"
                :key="article.id"
                :news="article"
                @click="openNewsModal(article.id)"
                @toggle-scrap="toggleScrap(article.id)"
              />
            </div>

            <div class="panel-footer">
              <button class="more-btn" type="button" @click="nextCategoryPage">
                다른 카테고리 보기 <span class="more-arrow">›</span>
              </button>
            </div>
          </div>
        </section>
      </template>

      <!-- 로딩 -->
      <div v-if="newsStore.loading && newsStore.news.length === 0" class="loading-container">
        <div class="loading"></div>
        <p>뉴스를 불러오는 중...</p>
      </div>
    </div>

    <!-- 모달들 그대로 -->
    <NewsModal
      ref="newsModalRef"
      :show="showNewsModal"
      :news-id="selectedNewsId"
      @close="closeNewsModal"
      @start-quiz="openQuizModal"
      @scrap-toggled="handleScrapToggled"
      @mark-read="handleMarkRead"
      @view-original="viewOriginalArticle"
      @interest-updated="handleInterestUpdated"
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
import { ref, computed, onMounted } from 'vue'
import { useAuthStore } from '@/stores/auth'
import { useNewsStore } from '@/stores/news'

import NavBar from '@/components/layout/NavBar.vue'
import CategoryTabs from '@/components/news/CategoryTabs.vue'
import NewsCard from '@/components/news/NewsCard.vue'
import NewsModal from '@/components/news/NewsModal.vue'
import QuizModal from '@/components/quiz/QuizModal.vue'

const authStore = useAuthStore()
const newsStore = useNewsStore()

// 모달
const showNewsModal = ref(false)
const selectedNewsId = ref(null)
const showQuizModal = ref(false)
const selectedQuizId = ref(null)
const scrapLoading = ref(new Set())
const newsModalRef = ref(null)

const parallaxX = ref(0)
const parallaxY = ref(0)

const handleMouseMove = (e) => {
  // 화면 중앙 기준으로 마우스 위치 계산
  const centerX = window.innerWidth / 2
  const centerY = window.innerHeight / 2
  
  // 마우스가 중앙에서 얼마나 떨어졌는지 (-1 ~ 1 사이 값으로 정규화)
  const normalizedX = (e.clientX - centerX) / centerX
  const normalizedY = (e.clientY - centerY) / centerY
  
  // 반대 방향으로 이동 (시점 효과)
  parallaxX.value = normalizedX * 300
  parallaxY.value = normalizedY * 300
}


// 홈 중앙 검색
const searchQuery = ref('')
const handleSearch = () => {
  const query = searchQuery.value.trim()
  if (!query) {
    alert('검색어를 입력해주세요.')
    return
  }
  const url = `https://search.naver.com/search.naver?where=news&query=${encodeURIComponent(query)}`
  window.open(url, '_blank')
  searchQuery.value = ''
}

const handleInterestUpdated = async () => {
  try {
    // 기존 읽음 상태 저장
    const readArticles = new Set()
    newsStore.news.forEach(article => {
      if (article.is_read) readArticles.add(article.id)
    })
    if (newsStore.recommendedNews?.others) {
      for (const categoryName in newsStore.recommendedNews.others) {
        newsStore.recommendedNews.others[categoryName].forEach(article => {
          if (article.is_read) readArticles.add(article.id)
        })
      }
    }
    
    // API 호출
    await authStore.fetchProfile()
    await newsStore.fetchNews()
    await newsStore.fetchScraps()
    
    // 읽음 상태 복원
    newsStore.news.forEach(article => {
      if (readArticles.has(article.id)) article.is_read = true
    })
    if (newsStore.recommendedNews?.others) {
      for (const categoryName in newsStore.recommendedNews.others) {
        newsStore.recommendedNews.others[categoryName].forEach(article => {
          if (readArticles.has(article.id)) article.is_read = true
        })
      }
    }
    
    // 새 카테고리 선택
    const userInterests = authStore.user?.interest_categories || []
    const lastAddedCategoryId = userInterests[userInterests.length - 1]
    if (lastAddedCategoryId) {
      newsStore.selectCategory(lastAddedCategoryId)
    }
    
  } catch (error) {
    console.error('데이터 새로고침 실패:', error)
  }
}

const viewOriginalArticle = (articleId) => {
  openNewsModal(articleId)
}

// 로그인(관심분야) 뉴스
const filteredNews = computed(() => newsStore.filteredNews)

// 로그인(관심분야 외) 추천: 카테고리별 1개씩
const otherCategoryNews = computed(() => {
  const recommended = newsStore.recommendedNews
  if (!recommended || !recommended.others) return []

  const articles = []
  for (const categoryName in recommended.others) {
    const arr = recommended.others[categoryName]
    if (arr && arr.length > 0 && arr[0]?.id) articles.push(arr[0])
  }
  return articles
})

// 비로그인: “카테고리 5개씩만” 보여주기 위한 페이징
const pageSize = 5
const pageIndex = ref(0)

const categoryIdsInNews = computed(() => {
  // newsStore.news 기준으로 실제로 기사 있는 카테고리만 정리
  const set = new Set()
  for (const a of newsStore.news) {
    const cid = a.category?.id
    if (cid) set.add(cid)
  }
  return Array.from(set)
})

const totalPages = computed(() => {
  const total = categoryIdsInNews.value.length
  return total === 0 ? 0 : Math.ceil(total / pageSize)
})

const pagedCategoryIds = computed(() => {
  const start = pageIndex.value * pageSize
  return categoryIdsInNews.value.slice(start, start + pageSize)
})

const allCategoryNews = computed(() => {
  // 카테고리별로 1개씩 뽑되, 현재 페이지(5개)만
  const byCategory = {}
  for (const article of newsStore.news) {
    const cid = article.category?.id
    if (!cid) continue
    if (!byCategory[cid]) byCategory[cid] = []
    byCategory[cid].push(article)
  }

  const result = []
  for (const cid of pagedCategoryIds.value) {
    const arr = byCategory[cid]
    if (arr && arr.length > 0) result.push(arr[0])
  }
  return result
})

const nextCategoryPage = () => {
  if (totalPages.value <= 1) return
  pageIndex.value = (pageIndex.value + 1) % totalPages.value
}

const todayDateText = computed(() => {
  const today = new Date()
  const y = today.getFullYear()
  const m = today.getMonth() + 1
  const d = today.getDate()
  const w = ['일', '월', '화', '수', '목', '금', '토'][today.getDay()]
  return `${y}.${String(m).padStart(2, '0')}.${String(d).padStart(2, '0')} (${w})`
})

onMounted(async () => {
  await newsStore.fetchCategories()
  await newsStore.fetchNews()

  if (authStore.isAuthenticated) {
    const userInterests = authStore.user?.interest_categories || []
    const firstInterest = newsStore.categories.find(cat => userInterests.includes(cat.id))
    if (firstInterest) newsStore.selectCategory(firstInterest.id)

    await newsStore.fetchRecommended()
    await newsStore.fetchScraps()
  }
})

// 모달 핸들러
const openNewsModal = (newsId) => {
  selectedNewsId.value = newsId
  showNewsModal.value = true
}
const closeNewsModal = () => {
  showNewsModal.value = false
  selectedNewsId.value = null
}

const handleScrapToggled = (newsId, isScraped) => {
  // 1. 메인 뉴스에서 업데이트
  const article = newsStore.news.find(n => n.id === newsId)
  if (article) {
    article.is_scraped = isScraped
  }
  
  // 2. 추천기사에서도 업데이트!
  if (newsStore.recommendedNews?.others) {
    for (const categoryName in newsStore.recommendedNews.others) {
      const categoryArticles = newsStore.recommendedNews.others[categoryName]
      const recommendedArticle = categoryArticles.find(n => n.id === newsId)
      if (recommendedArticle) {
        recommendedArticle.is_scraped = isScraped
        break
      }
    }
  }
}

const handleMarkRead = (newsId) => {
  const article = newsStore.news.find(n => n.id === newsId)
  if (article) article.is_read = true

  if (newsStore.recommendedNews?.others) {
    for (const categoryName in newsStore.recommendedNews.others) {
      const arr = newsStore.recommendedNews.others[categoryName]
      const a = arr.find(n => n.id === newsId)
      if (a) { a.is_read = true; break }
    }
  }
}

const openQuizModal = (newsData) => {
  const quiz = newsData?.quizzes?.[0]
  if (!quiz) {
    alert('이 기사에는 아직 퀴즈가 없습니다.')
    return
  }

  // 순서 중요: quizId 먼저 세팅하고, 모달 띄우기
  selectedQuizId.value = quiz.id
  showQuizModal.value = true
}

const handleQuizResultRefresh = async () => {
  // 약간 지연 후 새로고침
  await new Promise(resolve => setTimeout(resolve, 150))
  newsModalRef.value?.refreshQuizResult()
}

const closeQuizModal = () => {
  showQuizModal.value = false
  selectedQuizId.value = null
}


const toggleScrap = async (newsId) => {
  if (!authStore.isAuthenticated) {
    alert('로그인이 필요합니다.')
    return
  }

  // 이미 처리 중이면 무시!
  if (scrapLoading.value.has(newsId)) {
    return
  }

  scrapLoading.value.add(newsId)

  try {
    // 1. 메인 뉴스 목록에서 찾기
    const article = newsStore.news.find(n => n.id === newsId)
    
    // 2. 추천 뉴스에서도 찾기
    let recommendedArticle = null
    if (newsStore.recommendedNews?.others) {
      for (const categoryName in newsStore.recommendedNews.others) {
        const found = newsStore.recommendedNews.others[categoryName].find(n => n.id === newsId)
        if (found) {
          recommendedArticle = found
          break
        }
      }
    }
    
    const currentArticle = article || recommendedArticle
    
    // 현재 스크랩 상태 확인
    const isCurrentlyScraped = currentArticle?.is_scraped || false
    
    // 스크랩/취소
    if (isCurrentlyScraped) {
      await newsStore.unscrapNews(newsId)
    } else {
      await newsStore.scrapNews(newsId)
    }
    
  } catch (error) {
    console.error('스크랩 실패:', error)
  } finally {
    scrapLoading.value.delete(newsId)
  }
}


</script>



<style scoped>
hr {
  border: 1px solid rgb(240, 240, 240);
}

.home-page {
  min-height: 100vh;
  background: var(--gray-50);
  position: relative;
  overflow-x: hidden;
}

/* 애니메이션 배경 */
.animated-bg {
  position: fixed;
  top: 0;
  left: 0;
  right: 0;
  bottom: 0;
  pointer-events: none;
  z-index: 0;
  overflow: hidden;
}

/* 시점 변화 블롭들 */
.mouse-blob {
  position: absolute;
  border-radius: 50%;
  filter: blur(150px);
  pointer-events: none;
  transition: transform 0.15s ease-out;
}

/* 레이어 1: 왼쪽 위 (가장 멀리, 천천히) */
.blob-layer-1 {
  width: 800px;
  height: 800px;
  background: radial-gradient(
    circle, 
    rgba(59, 130, 246, 0.40) 0%, 
    rgba(59, 130, 246, 0) 70%
  );
  top: 10%;
  left: -10%;
}

/* 레이어 2: 오른쪽 중간 (중간 거리) */
.blob-layer-2 {
  width: 650px;
  height: 650px;
  background: radial-gradient(
    circle, 
    rgba(14, 165, 233, 0.40) 0%, 
    rgba(14, 165, 233, 0) 70%
  );
  top: 40%;
  right: -5%;
}

/* 레이어 3: 왼쪽 아래 (가장 가까이, 빠르게) */
.blob-layer-3 {
  width: 450px;
  height: 450px;
  background: radial-gradient(
    circle, 
    rgba(37, 99, 235, 0.40) 0%, 
    rgba(37, 99, 235, 0) 70%
  );
  bottom: 25%;
  left: 20%;
}

/* 기존 섹션들 z-index */
.hero,
.panel {
  position: relative;
  z-index: 1;
}

/* 나머지 스타일 전부 그대로 */
.hero {
  padding: 180px 0 100px;
}

.hero-inner {
  max-width: 900px;
  margin: 0 auto;
  text-align: center;
  padding: 0 var(--spacing-lg);
}

.hero-kicker {
  color: var(--gray-600);
  font-size: 1.3rem;
  margin-bottom: 0px;
}

.hero-greeting {
  color: var(--gray-700);
  font-weight: 600;
  font-size: 2rem;
  margin-bottom: 32px;
}

.hero-search {
  max-width: 500px;
  margin: 0 auto;
  display: flex;
  align-items: center;
  gap: 10px;
  padding: 10px;
  background: white;
  border: 1px solid rgba(229, 231, 235, 1);
  border-radius: var(--radius-full);
  box-shadow: var(--shadow-md);
}

.hero-search input {
  flex: 1;
  border: none;
  outline: none;
  padding: 0.75rem 0.95rem;
  font-size: 1rem;
  background: transparent;
}

.hero-search-btn {
  width: 44px;
  height: 44px;
  border-radius: var(--radius-full);
  border: 1px solid rgba(229, 231, 235, 1);
  background: white;
  cursor: pointer;
  transition: transform var(--transition-base), box-shadow var(--transition-base);
  box-shadow: var(--shadow-sm);
}

.hero-search-btn:hover {
  transform: translateY(-1px);
  box-shadow: var(--shadow-md);
}

.hero-logo {
  height: 80px;
  width: auto;
  margin-bottom: 0px;
}

.home-wide { 
  max-width: 1520px; 
  margin: 0 auto;
  padding: 0 var(--spacing-lg);
}

.panel {
  background: white;
  border: 1px solid rgba(229, 231, 235, 0.9);
  border-radius: var(--radius-2xl);
  box-shadow: var(--shadow-sm);
  padding: 28px;
}

.panel-gap {
  margin-top: 22px;
}

.panel-head {
  display: flex;
  flex-direction: column;
  gap: 6px;
  margin-bottom: 14px;
}

.panel-title {
  font-size: 1.25rem;
  font-weight: 800;
  color: var(--gray-900);
  letter-spacing: -0.02em;
}

.panel-subtitle {
  color: var(--gray-600);
  font-size: 0.92rem;
  margin: 0;
}

.panel-tabs {
  margin-bottom: 14px;
}

.news-grid,
.recommended-grid {
  display: grid;
  grid-template-columns: repeat(5, minmax(0, 1fr));
  gap: 14px;
}

.panel-footer {
  display: flex;
  justify-content: center;
  margin-top: 16px;
  padding-top: 16px;
  border-top: 1px solid rgba(229, 231, 235, 0.8);
}

.more-btn {
  border: none;
  background: transparent;
  color: var(--gray-700);
  font-weight: 700;
  cursor: pointer;
  padding: 10px 12px;
  border-radius: var(--radius-full);
  transition: background var(--transition-base);
}

.more-btn:hover {
  background: var(--gray-100);
}

.more-arrow {
  margin-left: 6px;
  color: var(--gray-500);
}

.loading-container {
  display: flex;
  flex-direction: column;
  align-items: center;
  gap: var(--spacing-md);
  padding: var(--spacing-2xl);
  color: var(--gray-600);
}

/* 반응형 */
@media (max-width: 1280px) {
  .news-grid, .recommended-grid { grid-template-columns: repeat(4, 1fr); }
}
@media (max-width: 1024px) {
  .news-grid, .recommended-grid { grid-template-columns: repeat(3, 1fr); }
}
@media (max-width: 768px) {
  .news-grid, .recommended-grid { grid-template-columns: repeat(2, 1fr); }
  .hero-logo { height: 60px; }
}
@media (max-width: 520px) {
  .news-grid, .recommended-grid { grid-template-columns: 1fr; }
}
</style>