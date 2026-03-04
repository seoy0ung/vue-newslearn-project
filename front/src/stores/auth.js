import { defineStore } from 'pinia'
import { ref, computed } from 'vue'
import { authAPI } from '@/services/api'

export const useAuthStore = defineStore('auth', () => {
  // State
  const user = ref(null)
  const loading = ref(false)
  const error = ref(null)

  // Getters
  const isAuthenticated = computed(() => !!user.value)
  const userLevel = computed(() => user.value?.level || 1)
  const userTitle = computed(() => user.value?.title || '새싹 기자')
  const userExperience = computed(() => user.value?.experience || 0)

  // Actions

  // 로그인
  async function login(credentials) {
    loading.value = true
    error.value = null

    try {
      const response = await authAPI.login(credentials)
      const { access, refresh, user: userData } = response.data

      // 토큰 저장
      localStorage.setItem('access_token', access)
      localStorage.setItem('refresh_token', refresh)

      // 사용자 정보 저장
      user.value = userData

      return true
    } catch (err) {
      console.error('❌ 로그인 에러:', err)
      error.value = err.response?.data?.message || '로그인에 실패했습니다.'
      throw err
    } finally {
      loading.value = false
    }
  }

  // 회원가입
  async function register(data) {
    loading.value = true
    error.value = null

    try {
      const response = await authAPI.register(data)
      const { access, refresh, user: userData } = response.data

      // 토큰 저장
      localStorage.setItem('access_token', access)
      localStorage.setItem('refresh_token', refresh)

      // 사용자 정보 저장
      user.value = userData

      return true
    } catch (err) {
      error.value = err.response?.data?.message || '회원가입에 실패했습니다.'
      throw err
    } finally {
      loading.value = false
    }
  }

  // 로그아웃
  async function logout() {
    try {
      await authAPI.logout()
    } catch (error) {
      console.error('로그아웃 요청 실패:', error)
    } finally {
      // 토큰 삭제 확인!
      localStorage.removeItem('access_token')
      localStorage.removeItem('refresh_token')

      user.value = null
    }
  }

  // 프로필 가져오기
  async function fetchProfile() {
    loading.value = true
    error.value = null

    try {
      const response = await authAPI.getProfile()

      user.value = response.data
      return true
    } catch (err) {
      error.value = err.response?.data?.message || '프로필을 불러오는데 실패했습니다.'
      // 토큰이 유효하지 않으면 로그아웃
      if (err.response?.status === 401) {
        await logout()
      }
      return false
    } finally {
      loading.value = false
    }
  }

  // 프로필 업데이트
  async function updateProfile(data) {
    loading.value = true
    error.value = null

    try {
      const response = await authAPI.updateProfile(data)
      user.value = response.data
      return true
    } catch (err) {
      error.value = err.response?.data?.message || '프로필 업데이트에 실패했습니다.'
      throw err
    } finally {
      loading.value = false
    }
  }

  // 비밀번호 변경
  async function changePassword(data) {
    loading.value = true
    error.value = null

    try {
      await authAPI.changePassword(data)
      return true
    } catch (err) {
      error.value = err.response?.data?.message || '비밀번호 변경에 실패했습니다.'
      throw err
    } finally {
      loading.value = false
    }
  }

  // 회원 탈퇴
  async function deleteAccount(password) {
    loading.value = true
    error.value = null

    try {
      await authAPI.deleteAccount(password)
      await logout()
      return true
    } catch (err) {
      error.value = err.response?.data?.message || '회원 탈퇴에 실패했습니다.'
      throw err
    } finally {
      loading.value = false
    }
  }

  // 앱 시작 시 토큰으로 자동 로그인 체크
  async function checkAuth() {
    const token = localStorage.getItem('access_token')
    if (token) {
      try {
        await fetchProfile()
      } catch (err) {
        console.error('자동 로그인 실패:', err)
      }
    }
  }

  return {
    // State
    user,
    loading,
    error,

    // Getters
    isAuthenticated,
    userLevel,
    userTitle,
    userExperience,

    // Actions
    login,
    register,
    logout,
    fetchProfile,
    updateProfile,
    changePassword,
    deleteAccount,
    checkAuth,
  }
})