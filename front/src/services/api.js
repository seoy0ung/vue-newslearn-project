// API 호출
import axios from 'axios'

// Axios 인스턴스 생성
const api = axios.create({
  baseURL: 'http://localhost:8000/api',
  timeout: 10000,
  headers: {
    'Content-Type': 'application/json',
  }
})

// 요청 인터셉터 - 토큰 자동 추가
api.interceptors.request.use(
  (config) => {
    const token = localStorage.getItem('access_token')
    if (token) {
      config.headers.Authorization = `Bearer ${token}`
    }
    return config
  },
  (error) => {
    return Promise.reject(error)
  }
)

// 응답 인터셉터 - 토큰 만료 처리
// Response interceptor
api.interceptors.response.use(
  (response) => response,
  async (error) => {
    const originalRequest = error.config

    // 로그인/회원가입/refresh 요청은 interceptor 제외
    const excludedUrls = ['/auth/login/', '/auth/register/', '/auth/token/refresh/']
    const isExcluded = excludedUrls.some(url => originalRequest.url?.includes(url))

    if (isExcluded) {
      return Promise.reject(error)
    }

    // 401 에러 & 재시도 아직 안 함
    if (error.response?.status === 401 && !originalRequest._retry) {
      originalRequest._retry = true

      try {
        const refreshToken = localStorage.getItem('refresh_token')

        if (!refreshToken) {
          throw new Error('No refresh token')
        }

        // 토큰 갱신
        const response = await axios.post(
          `${API_BASE_URL}/auth/token/refresh/`,
          { refresh: refreshToken }
        )

        const { access } = response.data
        localStorage.setItem('access_token', access)

        // 원래 요청 재시도
        originalRequest.headers.Authorization = `Bearer ${access}`
        return api(originalRequest)

      } catch (refreshError) {
        // Refresh 실패 → 로그아웃
        localStorage.removeItem('access_token')
        localStorage.removeItem('refresh_token')

        // 로그인 페이지가 아닐 때만 리다이렉트!
        if (window.location.pathname !== '/login') {
          window.location.href = '/login'
        }

        return Promise.reject(refreshError)
      }
    }

    return Promise.reject(error)
  }
)

// ============================================
// 인증 API
// ============================================

export const authAPI = {
  // 회원가입
  register: (data) => api.post('/auth/register/', data),

  // 로그인
  login: (credentials) => api.post('/auth/login/', credentials),

  // 로그아웃
  logout: () => api.post('/auth/logout/'),

  // 내 프로필 조회
  getProfile: () => api.get('/auth/user/profile/'),

  // 프로필 수정
  updateProfile: (data) => api.patch('/auth/user/profile/', data, {
    headers: {
      'Content-Type': data instanceof FormData ? undefined : 'application/json'
    }
  }),

  // 비밀번호 변경
  changePassword: (data) => api.patch('/auth/user/password/', data),

  // 회원 탈퇴
  deleteAccount: (password) => api.delete('/auth/user/delete/', { data: { password } }),
}

// ============================================
// 뉴스 API
// ============================================

export const newsAPI = {
  // 뉴스 목록 (맞춤 피드)
  getNews: (params) => api.get('/news/', { params }),

  // 뉴스 상세
  getNewsDetail: (id) => api.get(`/news/${id}/`),

  getRecommended: () => api.get('/news/recommended/'),

  // 뉴스 스크랩
  scrapNews: (id) => api.post(`/news/${id}/scrap/`),

  // 뉴스 스크랩 취소
  unscrapNews: (id) => api.delete(`/news/${id}/scrap/`),

  // 내 스크랩 목록
  getMyScraps: () => api.get('/news/user/scraps/'),

  // 뉴스 검색
  searchNews: (query) => api.get('/news/', { params: { search: query } }),
}

// ============================================
// 퀴즈 API
// ============================================

export const quizAPI = {
  // 퀴즈 목록
  getQuizzes: (params) => api.get('/quizzes/', { params }),

  // 퀴즈 시작 (문제 가져오기)
  startQuiz: (id) => api.get(`/quizzes/${id}/`),

  // 퀴즈 제출
  submitQuiz: (id, answers) => api.post(`/quizzes/${id}/submit/`, { answers }),

  // 퀴즈 결과 조회
  getQuizResult: (id) => api.get(`/quizzes/${id}/result/`),

  // 퀴즈 재시험
  retryQuiz: (id) => api.post(`/quizzes/${id}/retry/`),
}

// ============================================
// 카테고리 API
// ============================================

export const categoryAPI = {
  // 카테고리 목록
  getCategories: () => api.get('/news/categories/'),
}

export default api