// 뉴스 스토어
import { defineStore } from 'pinia'
import { ref, computed } from 'vue'
import { newsAPI, quizAPI, categoryAPI } from '@/services/api'

export const useNewsStore = defineStore('news', () => {
  // State
  const news = ref([])
  const recommendedNews = ref([])
  const categories = ref([])
  const selectedCategory = ref(null)
  const currentNews = ref(null)
  const scraps = ref([])
  const quizzes = ref([])
  const currentQuiz = ref(null)
  const loading = ref(false)
  const detailLoading = ref(false)
  const error = ref(null)

  // Getters
  const filteredNews = computed(() => {
    if (!selectedCategory.value) return news.value
    return news.value.filter(n => n.category.id === selectedCategory.value)
  })

  const todayDate = computed(() => {
    const today = new Date()
    const year = today.getFullYear()
    const month = String(today.getMonth() + 1).padStart(2, '0')
    const day = String(today.getDate()).padStart(2, '0')
    return `${year}-${month}-${day}`
  })

  // Actions

  // 카테고리 가져오기
  async function fetchCategories() {
    try {
      const response = await categoryAPI.getCategories()
      let cats = response.data

      const targetKeywords = ['스포츠', '연예', '엔터']
      cats.sort((a, b) => {
        const aIsTarget = targetKeywords.some(k => a.name.includes(k))
        const bIsTarget = targetKeywords.some(k => b.name.includes(k))
        if (aIsTarget && !bIsTarget) return 1
        if (!aIsTarget && bIsTarget) return -1
        return 0
      })

      categories.value = cats
      return true
    } catch (err) {
      console.error('카테고리 로드 실패:', err)
      categories.value = []
      throw err
    }
  }

  // 뉴스 목록 가져오기
  async function fetchNews(params = {}) {
    detailLoading.value = true
    error.value = null

    try {
      const response = await newsAPI.getNews(params)
      news.value = response.data.results || response.data
    } catch (err) {
      error.value = err.response?.data?.message || '뉴스를 불러오는데 실패했습니다.'
      throw err
    } finally {
      detailLoading.value = false
    }
  }

  async function fetchRecommended() {
    loading.value = true
    error.value = null

    try {
      const response = await newsAPI.getRecommended()
      recommendedNews.value = response.data
      return true
    } catch (err) {
      error.value = '추천 뉴스를 불러오는데 실패했습니다.'
      console.error('추천 뉴스 로드 실패:', err)
      throw err
    } finally {
      loading.value = false
    }
  }

  // 뉴스 상세 가져오기
  async function fetchNewsDetail(id) {
    loading.value = true
    error.value = null

    try {
      const response = await newsAPI.getNewsDetail(id)
      currentNews.value = response.data
      return response.data
    } catch (err) {
      error.value = err.response?.data?.message || '뉴스를 불러오는데 실패했습니다.'
      throw err
    } finally {
      loading.value = false
    }
  }

  // fetchScraps 함수를 이렇게 수정
  async function fetchScraps() {
    try {
      const response = await newsAPI.getMyScraps()
      scraps.value = response.data.results || response.data

      const scrapedIds = new Set(scraps.value.map(article => article.id))

      news.value.forEach(article => {
        article.is_scraped = scrapedIds.has(article.id)
      })

      if (recommendedNews.value?.others) {
        for (const categoryName in recommendedNews.value.others) {
          recommendedNews.value.others[categoryName].forEach(article => {
            article.is_scraped = scrapedIds.has(article.id)
          })
        }
      }

    } catch (err) {
      console.error('스크랩 목록 로드 실패:', err)
    }
  }

  // 뉴스 스크랩
  async function scrapNews(id) {
    try {
      await newsAPI.scrapNews(id)

      // 1. 메인 뉴스 업데이트
      const newsItem = news.value.find(n => n.id === id)
      if (newsItem) {
        newsItem.is_scraped = true
      }

      // 2. 현재 뉴스 업데이트
      if (currentNews.value?.id === id) {
        currentNews.value.is_scraped = true
      }

      // 3. 추천 뉴스도 업데이트
      if (recommendedNews.value?.others) {
        for (const categoryName in recommendedNews.value.others) {
          const article = recommendedNews.value.others[categoryName].find(n => n.id === id)
          if (article) {
            article.is_scraped = true
            break
          }
        }
      }

      // 4. 스크랩 목록 새로고침
      await fetchScraps()
    } catch (err) {
      error.value = err.response?.data?.message || '스크랩에 실패했습니다.'
      throw err
    }
  }

  // 뉴스 스크랩 취소
  async function unscrapNews(id) {
    try {
      await newsAPI.unscrapNews(id)

      // 1. 메인 뉴스 업데이트
      const newsItem = news.value.find(n => n.id === id)
      if (newsItem) {
        newsItem.is_scraped = false
      }

      // 2. 현재 뉴스 업데이트
      if (currentNews.value?.id === id) {
        currentNews.value.is_scraped = false
      }

      // 3. 추천 뉴스도 업데이트
      if (recommendedNews.value?.others) {
        for (const categoryName in recommendedNews.value.others) {
          const article = recommendedNews.value.others[categoryName].find(n => n.id === id)
          if (article) {
            article.is_scraped = false
            break
          }
        }
      }

      // 4. 스크랩 목록 새로고침
      await fetchScraps()
    } catch (err) {
      error.value = err.response?.data?.message || '스크랩 취소에 실패했습니다.'
      throw err
    }
  }

  // 뉴스 검색
  async function searchNews(query) {
    loading.value = true
    error.value = null

    try {
      const response = await newsAPI.searchNews(query)
      news.value = response.data.results || response.data
    } catch (err) {
      error.value = err.response?.data?.message || '검색에 실패했습니다.'
      throw err
    } finally {
      loading.value = false
    }
  }

  // 퀴즈 목록 가져오기
  async function fetchQuizzes(params = {}) {
    try {
      const response = await quizAPI.getQuizzes(params)
      quizzes.value = response.data.results || response.data
    } catch (err) {
      console.error('퀴즈 목록 로드 실패:', err)
    }
  }

  // 퀴즈 시작
  async function startQuiz(id) {
    loading.value = true
    error.value = null

    try {
      const response = await quizAPI.startQuiz(id)
      currentQuiz.value = response.data
      return response.data
    } catch (err) {
      error.value = err.response?.data?.message || '퀴즈를 시작할 수 없습니다.'
      throw err
    } finally {
      loading.value = false
    }
  }

  // 퀴즈 제출
  async function submitQuiz(id, answers) {
    loading.value = true
    error.value = null

    try {
      const response = await quizAPI.submitQuiz(id, answers)
      return response.data
    } catch (err) {
      error.value = err.response?.data?.message || '퀴즈 제출에 실패했습니다.'
      throw err
    } finally {
      loading.value = false
    }
  }

  // 퀴즈 결과 가져오기
  async function getQuizResult(id) {
    loading.value = true
    error.value = null

    try {
      const response = await quizAPI.getQuizResult(id)
      return response.data
    } catch (err) {
      error.value = err.response?.data?.message || '퀴즈 결과를 불러올 수 없습니다.'
      throw err
    } finally {
      loading.value = false
    }
  }

  // 퀴즈 재시험
  async function retryQuiz(id) {
    loading.value = true
    error.value = null

    try {
      const response = await quizAPI.retryQuiz(id)
      currentQuiz.value = response.data
      return response.data
    } catch (err) {
      error.value = err.response?.data?.message || '퀴즈를 다시 시작할 수 없습니다.'
      throw err
    } finally {
      loading.value = false
    }
  }

  // 카테고리 선택
  function selectCategory(categoryId) {
    selectedCategory.value = categoryId
  }

  // 현재 뉴스 초기화
  function clearCurrentNews() {
    currentNews.value = null
  }

  // 현재 퀴즈 초기화
  function clearCurrentQuiz() {
    currentQuiz.value = null
  }

  // 스토어 초기화
  function resetStore() {
    news.value = []
    recommendedNews.value = []
    selectedCategory.value = null
    currentNews.value = null
    scraps.value = []
    quizzes.value = []
    currentQuiz.value = null
    error.value = null
  }

  return {
    // State
    news,
    recommendedNews,
    categories,
    selectedCategory,
    currentNews,
    scraps,
    quizzes,
    currentQuiz,
    loading,
    detailLoading,
    error,

    // Getters
    filteredNews,
    todayDate,

    // Actions
    fetchCategories,
    selectCategory,
    fetchNews,
    fetchRecommended,
    fetchNewsDetail,
    fetchScraps,
    scrapNews,
    unscrapNews,
    searchNews,
    fetchQuizzes,
    startQuiz,
    submitQuiz,
    getQuizResult,
    retryQuiz,
    clearCurrentNews,
    clearCurrentQuiz,
    resetStore,
  }
})