<template>
  <div class="mypage">
    <NavBar />

    <div class="container mypage-shell">
      <!-- 좌측: 프로필/메뉴 -->
      <aside class="side">
        <!-- 상단 타이틀 + 로그아웃(옵션) -->
        <div class="side-top">
          <div class="side-title">계정</div>
        </div>

        <!-- 프로필 카드 -->
        <div class="card profile-card">
          <div class="profile-row">
            <div class="avatar-wrapper">
              <div 
                class="avatar" 
                :class="{ 'has-image': !!user?.profile_image }"
              >
                <img 
                  v-if="user?.profile_image" 
                  :src="user.profile_image" 
                  alt="프로필 이미지" 
                  class="avatar-img"
                />
                <span v-else>{{ user?.nickname?.charAt(0) || '?' }}</span>
              </div>
              <input 
                type="file" 
                ref="fileInput" 
                hidden 
                accept="image/*"
                @change="handleFileChange"
              />
            </div>

            <div class="profile-meta">
                <div class="name-row">
                  <div class="name">{{ user?.nickname || '사용자' }}</div>
                  <button class="settings-btn-sm" @click="activeTab = 'settings'">⚙️</button>
                </div>
                <div class="email">{{ user?.email || '-' }}</div>

                <div class="level-line">
                  <span class="pill">Lv. {{ user?.level || 1 }}</span>
                  <span class="level-title">{{ user?.title || '' }}</span>
                </div>
            </div>
          </div>

          <div class="exp">
            <div class="exp-top">
              <span class="exp-label">EXP</span>
              <span class="exp-text">{{ user?.exp || 0 }} / {{ user?.next_level_exp || 100 }}</span>
            </div>
            <div class="exp-bar">
              <div class="exp-fill" :style="{ width: expPercentage + '%' }"></div>
            </div>
          </div>
        </div>

        <!-- 통계 카드들 -->
        <div class="stats">
          <div class="stat">
            <div class="stat-k">읽은 기사</div>
            <div class="stat-v">{{ user?.stats?.articles_read || 0 }}</div>
          </div>
          <div class="stat">
            <div class="stat-k">푼 퀴즈</div>
            <div class="stat-v">{{ user?.stats?.quiz_solved || 0 }}</div>
          </div>
          <div class="stat">
            <div class="stat-k">스크랩</div>
            <div class="stat-v">{{ scraps.length }}</div>
          </div>
        </div>

        <!-- 사이드 메뉴(탭) -->
        <div class="menu">
          <button
            class="menu-item"
            :class="{ active: activeTab === 'scraps' }"
            @click="activeTab = 'scraps'"
          >
            ❤️ 스크랩한 기사
          </button>

          <button
            class="menu-item"
            :class="{ active: activeTab === 'settings' }"
            @click="activeTab = 'settings'"
          >
            ⚙️ 회원정보 수정
          </button>
        </div>
      </aside>

      <!-- 우측: 콘텐츠 -->
      <main class="main">
        <header class="main-head">
          <h1 class="main-title">
            {{ user?.nickname || '사용자' }}님, 안녕하세요.
          </h1>
          <p class="main-sub">
            내 정보와 활동을 한 곳에서 확인하세요.
          </p>
        </header>

        <!-- 스크랩 탭 -->
        <section v-if="activeTab === 'scraps'" class="card main-card">
          <div class="section-head">
            <div class="section-head-left">
              <h2 class="section-title">스크랩한 기사</h2>
              <p class="section-desc">마음에 드는 기사를 모아볼 수 있어요.</p>
            </div>
            <div class="scrap-counter">
              <span class="counter-text">{{ scraps.length }}/50</span>
              <div class="counter-tooltip">
                최대 50개까지 스크랩할 수 있습니다
              </div>
            </div>
          </div>

          <!-- 1. 폴더 뷰 (기본) -->
          <div v-if="scrapViewMode === 'folders'" class="folder-view">
            <div 
              v-for="cat in categories" 
              :key="cat.id" 
              class="folder-card"
              @click="openFolder(cat.id)"
            >
              <div class="folder-icon">📁</div>
              <div class="folder-name">{{ cat.name }}</div>
              <div class="folder-count">{{ getScrapCount(cat.id) }}개</div>
            </div>
          </div>

          <!-- 2. 리스트 뷰 (폴더 클릭 시) -->
          <div v-else class="list-view">
            <!-- 리스트 헤더 (뒤로가기 + 타이틀) -->
            <div class="list-header">
                <button class="back-btn" @click="goBackToFolders">
                    <span class="icon">‹</span> 목록으로
                </button>
                <h3 class="list-title">{{ getCategoryName(selectedScrapCategory) }}</h3>
            </div>

            <div v-if="filteredScraps.length === 0" class="empty empty-filter">
                <div class="empty-title">이 폴더는 비어있습니다.</div>
            </div>

            <div v-else class="scraps-grid">
                <NewsCard
                v-for="scrap in filteredScraps"
                :key="scrap.id"
                :news="scrap"
                @click="openNewsModal(scrap.id)"
                @toggle-scrap="toggleScrap(scrap.id)"
                />
            </div>
          </div>
        </section>

        <!-- 설정 탭 -->
        <section v-if="activeTab === 'settings'" class="card main-card">
          <div class="section-head">
            <h2 class="section-title">회원정보 수정</h2>
            <p class="section-desc">닉네임, 비밀번호, 관심분야, 난이도를 변경할 수 있어요.</p>
          </div>

          <div class="settings-grid">
            <!-- 프로필 이미지 설정 -->
            <div class="setting-box">
              <div class="setting-title">프로필 이미지 설정</div>
              <div class="setting-row profile-setting-row">
                <div class="setting-avatar">
                   <!-- 우선순위: 미리보기 URL -> 현재 프로필 이미지 -> 기본값 -->
                   <img v-if="previewImage || (!markedForDeletion && user?.profile_image)" :src="previewImage || user.profile_image" class="setting-avatar-img" />
                   <span v-else class="setting-avatar-placeholder">{{ user?.nickname?.charAt(0) || '?' }}</span>
                </div>
                <div class="setting-actions">
                    <Button variant="primary" @click="saveProfileImage" :disabled="!pendingFile && !markedForDeletion">저장</Button>
                    <Button variant="primary" @click="triggerFileInput">변경</Button>
                    <Button variant="outline" @click="handleDeleteImage" :disabled="!user?.profile_image && !previewImage">삭제</Button>
                </div>
              </div>
            </div>

            <!-- 닉네임 -->
            <div class="setting-box">
              <div class="setting-title">닉네임 변경</div>
              <div class="setting-row">
                <Input v-model="forms.nickname" placeholder="새 닉네임" :error="errors.nickname" />
                <Button variant="primary" :loading="loading.nickname" @click="handleUpdateNickname">변경</Button>
              </div>
            </div>

            <!-- 비밀번호 -->
            <div class="setting-box">
              <div class="setting-title">비밀번호 변경</div>
              <div class="setting-col">
                <Input
                  v-model="forms.currentPassword"
                  type="password"
                  placeholder="현재 비밀번호"
                  :error="errors.currentPassword"
                />
                <Input
                  v-model="forms.newPassword"
                  type="password"
                  placeholder="새 비밀번호 (8자 이상)"
                  :error="errors.newPassword"
                />
                <Input
                  v-model="forms.confirmPassword"
                  type="password"
                  placeholder="새 비밀번호 확인"
                  :error="errors.confirmPassword"
                />
                <Button variant="primary" :loading="loading.password" @click="handleChangePassword">
                  변경
                </Button>
              </div>
            </div>

            <!-- 관심분야 -->
            <div class="setting-box">
              <div class="setting-title">관심분야 변경</div>

              <div class="chip-grid">
                <label
                  v-for="category in categories"
                  :key="category.id"
                  class="chip"
                  :class="{ active: forms.interests.includes(category.id) }"
                >
                  <input
                    type="checkbox"
                    :value="category.id"
                    v-model="forms.interests"
                    class="chip-input"
                  />
                  {{ category.name }}
                </label>
              </div>

              <Button variant="primary" :loading="loading.interests" @click="handleUpdateInterests">
                저장
              </Button>
            </div>

            <!-- 난이도 -->
            <div class="setting-box">
              <div class="setting-title">요약 난이도 변경</div>

              <div class="difficulty-grid">
                <label
                  v-for="level in difficultyLevels"
                  :key="level.value"
                  class="difficulty"
                  :class="{ active: forms.difficulty === level.value }"
                >
                  <input
                    type="radio"
                    :value="level.value"
                    v-model="forms.difficulty"
                    class="difficulty-input"
                  />
                  <div class="difficulty-top">
                    <span class="difficulty-icon">{{ level.icon }}</span>
                    <span class="difficulty-name">{{ level.label }}</span>
                  </div>
                  <div class="difficulty-desc">{{ level.desc }}</div>
                </label>
              </div>

              <Button variant="primary" :loading="loading.difficulty" @click="handleUpdateDifficulty">
                저장
              </Button>
            </div>

            <!-- 탈퇴 -->
            <div class="setting-box danger">
              <div class="setting-title">회원 탈퇴</div>
              <p class="danger-text">
                회원 탈퇴 시 모든 데이터가 삭제되며 복구할 수 없습니다.
              </p>

              <div v-if="isDeleting" class="delete-confirm-box">
                <p class="confirm-msg">본인 확인을 위해 비밀번호를 입력해주세요.</p>
                <Input 
                  v-model="deletePassword" 
                  type="password" 
                  placeholder="비밀번호"
                  class="delete-input"
                />
                <div class="delete-actions">
                  <Button variant="outline" @click="isDeleting = false">취소</Button>
                  <Button variant="primary" :loading="loading.delete" @click="confirmDelete">
                    탈퇴 확인
                  </Button>
                </div>
              </div>
              <Button v-else variant="outline" @click="isDeleting = true">
                회원 탈퇴
              </Button>
            </div>
          </div>
        </section>
      </main>
    </div>

    <NewsModal
      ref="newsModalRef" 
      :show="showNewsModal" 
      :news-id="selectedNewsId" 
      @close="closeNewsModal" 
      @start-quiz="openQuizModal"
      @view-original="openNewsModal"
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
import { useRouter } from 'vue-router'
import { useAuthStore } from '@/stores/auth'
import { useNewsStore } from '@/stores/news'
import { categoryAPI } from '@/services/api'
import NavBar from '@/components/layout/NavBar.vue'
import NewsCard from '@/components/news/NewsCard.vue'
import NewsModal from '@/components/news/NewsModal.vue'
import QuizModal from '@/components/quiz/QuizModal.vue'
import Input from '@/components/common/Input.vue'
import Button from '@/components/common/Button.vue'

const router = useRouter()
const authStore = useAuthStore()
const newsStore = useNewsStore()

const activeTab = ref('scraps')
const categories = ref([])

const difficultyLevels = [
  { value: 'easy', label: '쉬움', icon: '🌱', desc: '초등학생 수준' },
  { value: 'medium', label: '보통', icon: '📚', desc: '중고등학생 수준' },
  { value: 'hard', label: '어려움', icon: '🎓', desc: '대학생/성인 수준' }
]

const forms = ref({
  nickname: '',
  currentPassword: '',
  newPassword: '',
  confirmPassword: '',
  interests: [],
  difficulty: 'medium'
})

const errors = ref({
  nickname: '',
  currentPassword: '',
  newPassword: '',
  confirmPassword: ''
})

const loading = ref({
  nickname: false,
  password: false,
  interests: false,
  difficulty: false,
  delete: false
})

const showNewsModal = ref(false)
const selectedNewsId = ref(null)
const showQuizModal = ref(false)
const selectedQuizId = ref(null)
const newsModalRef = ref(null)

const user = computed(() => authStore.user)
const scraps = computed(() => newsStore.scraps)

// 폴더/리스트 뷰 상태 관리
const scrapViewMode = ref('folders')
const selectedScrapCategory = ref(null)

const filteredScraps = computed(() => {
    if (!selectedScrapCategory.value) return []
    return scraps.value.filter(s => s.category?.id === selectedScrapCategory.value)
})

// 카테고리별 개수 카운트
const getScrapCount = (categoryId) => {
    return scraps.value.filter(s => s.category?.id === categoryId).length
}

const getCategoryName = (categoryId) => {
    const cat = categories.value.find(c => c.id === categoryId)
    return cat ? cat.name : '전체'
}

const openFolder = (categoryId) => {
    selectedScrapCategory.value = categoryId
    scrapViewMode.value = 'list'
}

const goBackToFolders = () => {
    scrapViewMode.value = 'folders'
    selectedScrapCategory.value = null
}

const expPercentage = computed(() => {
  if (!user.value) return 0
  const exp = user.value.exp || 0
  const nextExp = user.value.next_level_exp || 100
  return Math.min((exp / nextExp) * 100, 100)
})

onMounted(async () => {
  await authStore.fetchProfile()
  await newsStore.fetchScraps()

  try {
    const response = await categoryAPI.getCategories()
    categories.value = response.data
  } catch (error) {
    console.error('카테고리 로드 실패:', error)
  }

  forms.value.nickname = user.value?.nickname || ''
  forms.value.interests = user.value?.interest_categories || []

  const difficultyValue = user.value?.difficulty || 2
  const difficultyMap = { 1: 'easy', 2: 'medium', 3: 'hard' }
  forms.value.difficulty = difficultyMap[difficultyValue] || 'medium'
})


const fileInput = ref(null)
const pendingFile = ref(null)
const previewImage = ref(null)
const markedForDeletion = ref(false)

const isDeleting = ref(false)
const deletePassword = ref('')

const triggerFileInput = () => {
  fileInput.value?.click()
}

const handleFileChange = (event) => {
  const file = event.target.files?.[0]
  if (!file) return

  if (file.size > 5 * 1024 * 1024) {
    alert('이미지 크기는 5MB 이하여야 합니다.')
    return
  }

  // 미리보기 생성 (업로드 X)
  pendingFile.value = file
  previewImage.value = URL.createObjectURL(file)
  markedForDeletion.value = false
  if (fileInput.value) fileInput.value.value = ''
}

const handleDeleteImage = () => {
    markedForDeletion.value = true
    pendingFile.value = null
    previewImage.value = null
}

const saveProfileImage = async () => {
    if (!pendingFile.value && !markedForDeletion.value) {
        alert('변경사항이 없습니다.')
        return
    }

    if (!confirm('프로필 이미지를 저장하시겠습니까?')) return

    const formData = new FormData()
    if (markedForDeletion.value) {
        formData.append('delete_profile_image', 'true')
    } else if (pendingFile.value) {
        formData.append('profile_image', pendingFile.value)
    }

    try {
        await authStore.updateProfile(formData)
        await authStore.fetchProfile()
        
        alert('프로필 이미지가 저장되었습니다.')
        
        // 상태 초기화
        pendingFile.value = null
        previewImage.value = null
        markedForDeletion.value = false
    } catch (error) {
        console.error('이미지 저장 실패:', error)
        alert('이미지 저장에 실패했습니다.')
    }
}

const handleUpdateNickname = async () => {
  if (!forms.value.nickname.trim()) {
    errors.value.nickname = '닉네임을 입력해주세요.'
    return
  }

  loading.value.nickname = true
  errors.value.nickname = ''

  try {
    await authStore.updateProfile({ nickname: forms.value.nickname })
    alert('닉네임이 변경되었습니다.')
    await authStore.fetchProfile()
  } catch (error) {
    console.error('닉네임 변경 에러:', error)
    errors.value.nickname =
      error.response?.data?.nickname?.[0] || '닉네임 변경에 실패했습니다.'
  } finally {
    loading.value.nickname = false
  }
}

const handleChangePassword = async () => {
  errors.value = { currentPassword: '', newPassword: '', confirmPassword: '' }

  if (!forms.value.currentPassword) {
    errors.value.currentPassword = '현재 비밀번호를 입력해주세요.'
    return
  }
  if (!forms.value.newPassword) {
    errors.value.newPassword = '새 비밀번호를 입력해주세요.'
    return
  }
  if (forms.value.newPassword.length < 8) {
    errors.value.newPassword = '비밀번호는 8자 이상이어야 합니다.'
    return
  }
  if (forms.value.newPassword !== forms.value.confirmPassword) {
    errors.value.confirmPassword = '비밀번호가 일치하지 않습니다.'
    return
  }

  loading.value.password = true
  try {
    await authStore.changePassword({
      current_password: forms.value.currentPassword,
      new_password: forms.value.newPassword
    })

    alert('비밀번호가 변경되었습니다.')
    forms.value.currentPassword = ''
    forms.value.newPassword = ''
    forms.value.confirmPassword = ''
  } catch (error) {
    console.error('비밀번호 변경 에러:', error)
    if (error.response?.data?.error) errors.value.currentPassword = error.response.data.error
    else errors.value.currentPassword = '비밀번호 변경에 실패했습니다.'
  } finally {
    loading.value.password = false
  }
}

const handleUpdateInterests = async () => {
  if (forms.value.interests.length === 0) {
    alert('최소 1개 이상의 관심분야를 선택해주세요.')
    return
  }

  loading.value.interests = true
  try {
    await authStore.updateProfile({ interest_categories: forms.value.interests })
    alert('관심분야가 변경되었습니다.')
    await authStore.fetchProfile()
  } catch (error) {
    console.error('관심분야 변경 에러:', error)
    alert('관심분야 변경에 실패했습니다.')
  } finally {
    loading.value.interests = false
  }
}

const handleUpdateDifficulty = async () => {
  loading.value.difficulty = true
  try {
    const map = { easy: 1, medium: 2, hard: 3 }
    await authStore.updateProfile({ difficulty: map[forms.value.difficulty] || 2 })
    alert('난이도가 변경되었습니다.')
    await authStore.fetchProfile()
  } catch (error) {
    console.error('난이도 변경 에러:', error)
    alert('난이도 변경에 실패했습니다.')
  } finally {
    loading.value.difficulty = false
  }
}

const confirmDelete = async () => {
  if (!deletePassword.value) {
    alert('비밀번호를 입력해주세요.')
    return
  }

  if (!confirm('정말로 탈퇴하시겠습니까? 돌이킬 수 없습니다.')) return

  loading.value.delete = true
  try {
    await authStore.deleteAccount(deletePassword.value)
    alert('회원 탈퇴가 완료되었습니다.')
    router.push('/login')
  } catch (error) {
    console.error('회원 탈퇴 실패:', error)
    alert('회원 탈퇴에 실패했습니다. 비밀번호를 확인해주세요.')
  } finally {
    loading.value.delete = false
  }
}

const openNewsModal = (newsId) => {
  selectedNewsId.value = newsId
  showNewsModal.value = true
}

const closeNewsModal = () => {
  showNewsModal.value = false
  selectedNewsId.value = null
}

const openQuizModal = (newsData) => {
  const quiz = newsData.quizzes?.[0]
  if (quiz) {
    selectedQuizId.value = quiz.id
    showQuizModal.value = true
  } else {
    alert('이 기사에는 아직 퀴즈가 없습니다.')
  }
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
  try {
    const article = scraps.value.find(s => s.id === newsId)
    if (article?.is_scraped) await newsStore.unscrapNews(newsId)
  } catch (error) {
    console.error('스크랩 취소 실패:', error)
  }
}
</script>

<style scoped>
.mypage {
  min-height: 100vh;
  background: var(--gray-50);
}

.mypage-shell {
  display: grid;
  grid-template-columns: 340px 1fr;
  gap: 22px;
  padding-top: 100px;
  padding-bottom: 100px;
}

/* ===== 좌측 ===== */
.side {
  position: sticky;
  top: 92px;
  align-self: start;
  display: flex;
  flex-direction: column;
  gap: 14px;
}

.side-top {
  display: flex;
  align-items: center;
  justify-content: space-between;
  padding: 6px 4px;
}

.side-title {
  font-size: 1.05rem;
  font-weight: 800;
  color: var(--gray-900);
}

.side-link {
  border: none;
  background: transparent;
  cursor: pointer;
  font-weight: 700;
  color: var(--primary);
}

/* 공통 카드 */
.card {
  background: #fff;
  border: 1px solid rgba(229, 231, 235, 0.85);
  border-radius: var(--radius-2xl);
  box-shadow: var(--shadow-sm);
}

/* 프로필 카드 */
.profile-card {
  padding: 16px;
}

.profile-row {
  display: flex;
  gap: 12px;
  align-items: center;
  margin-bottom: 14px;
}

.avatar {
  width: 54px;
  height: 54px;
  border-radius: var(--radius-full);
  background: var(--primary-gradient);
  color: white;
  display: grid;
  place-items: center;
  font-weight: 900;
  font-size: 1.25rem;
}

.profile-meta .name {
  font-weight: 900;
  color: var(--gray-900);
  letter-spacing: -0.02em;
}

.profile-meta .email {
  font-size: 0.9rem;
  color: var(--gray-600);
  margin-top: 2px;
}

.level-line {
  display: flex;
  align-items: center;
  gap: 8px;
  margin-top: 10px;
}

.pill {
  display: inline-flex;
  align-items: center;
  padding: 0.25rem 0.7rem;
  border-radius: var(--radius-full);
  background: rgba(37, 99, 235, 0.08);
  color: var(--primary-dark);
  font-weight: 800;
  font-size: 0.85rem;
}

.level-title {
  font-size: 0.9rem;
  color: var(--gray-700);
  font-weight: 700;
}

.exp-top {
  display: flex;
  justify-content: space-between;
  align-items: center;
  font-size: 0.85rem;
  color: var(--gray-600);
  margin-bottom: 8px;
}

.exp-bar {
  height: 10px;
  background: var(--gray-200);
  border-radius: var(--radius-full);
  overflow: hidden;
}

.exp-fill {
  height: 100%;
  background: var(--primary-gradient);
  transition: width var(--transition-slow);
}

/* 통계 */
.stats {
  display: grid;
  grid-template-columns: repeat(3, 1fr);
  gap: 10px;
}

.stat {
  padding: 12px;
  border-radius: var(--radius-xl);
  background: white;
  border: 1px solid rgba(229, 231, 235, 0.85);
}

.stat-k {
  font-size: 0.82rem;
  color: var(--gray-600);
  font-weight: 700;
}

.stat-v {
  margin-top: 6px;
  font-size: 1.2rem;
  font-weight: 900;
  color: var(--gray-900);
}

/* 메뉴 */
.menu {
  display: flex;
  flex-direction: column;
  gap: 8px;
}

.menu-item {
  width: 100%;
  text-align: left;
  padding: 12px 12px;
  border-radius: var(--radius-xl);
  border: 1px solid rgba(229, 231, 235, 0.85);
  background: #fff;
  cursor: pointer;
  font-weight: 800;
  color: var(--gray-800);
  transition: transform var(--transition-base), box-shadow var(--transition-base), border-color var(--transition-base);
}

.menu-item:hover {
  transform: translateY(-1px);
  box-shadow: var(--shadow-sm);
  border-color: rgba(37, 99, 235, 0.22);
}

.menu-item.active {
  background: rgba(37, 99, 235, 0.08);
  border-color: rgba(37, 99, 235, 0.25);
  color: var(--primary-dark);
}

/* ===== 우측 ===== */
.main {
  display: flex;
  flex-direction: column;
  gap: 14px;
}

.main-head {
  padding: 10px 2px 6px;
}

.main-title {
  font-size: 2rem;
  font-weight: 900;
  color: var(--gray-900);
  letter-spacing: -0.03em;
}

.main-sub {
  margin-top: 6px;
  color: var(--gray-600);
  font-weight: 600;
}

.main-card {
  padding: 18px;
}

.section-head {
  margin-bottom: 14px;
}

.section-title {
  font-size: 1.2rem;
  font-weight: 900;
  color: var(--gray-900);
}

.section-desc {
  margin-top: 6px;
  color: var(--gray-600);
  font-size: 0.92rem;
}


/* 폴더 그리드 뷰 */
.folder-view {
    display: grid;
    grid-template-columns: repeat(auto-fill, minmax(130px, 1fr));
    gap: 16px;
    padding: 10px 0;
}

.folder-card {
    background: white;
    border: 1px solid var(--gray-200);
    border-radius: var(--radius-xl);
    padding: 20px 10px;
    display: flex;
    flex-direction: column;
    align-items: center;
    cursor: pointer;
    transition: all 0.2s;
}

.folder-card:hover {
    transform: translateY(-2px);
    box-shadow: var(--shadow-sm);
    border-color: var(--primary-light);
}

.folder-icon {
    font-size: 2.5rem;
    margin-bottom: 10px;
}

.folder-name {
    font-weight: 800;
    font-size: 1rem;
    color: var(--gray-900);
    margin-bottom: 4px;
}

.folder-count {
    font-size: 0.85rem;
    color: var(--gray-500);
    font-weight: 600;
}

/* 리스트 뷰 헤더 */
.list-header {
    display: flex;
    align-items: center;
    gap: 12px;
    margin-bottom: 20px;
    padding-bottom: 12px;
    border-bottom: 1px solid var(--gray-200);
}

.back-btn {
    background: transparent;
    border: none;
    font-size: 0.95rem;
    font-weight: 700;
    color: var(--gray-600);
    cursor: pointer;
    display: flex;
    align-items: center;
    gap: 4px;
    padding: 4px 8px;
    border-radius: var(--radius-md);
}

.back-btn:hover {
    background: var(--gray-100);
    color: var(--gray-900);
}

.back-btn .icon {
    font-size: 1.2rem;
    line-height: 1;
}

.list-title {
    font-size: 1.2rem;
    font-weight: 900;
    color: var(--gray-900);
}

/* 스크랩 필터 사용 안함, 스타일 유지 or 삭제 */
.filter-section {
    margin-bottom: 20px;
}

.empty-filter {
    padding: 60px 0;
    color: var(--gray-500);
    text-align: center;
    font-weight: 600;
}

/* 스크랩 그리드 */
.scraps-grid {
  display: grid;
  grid-template-columns: repeat(auto-fill, minmax(280px, 1fr));
  gap: 14px;
}

/* empty */
.empty {
  padding: 34px 12px;
  text-align: center;
}
.empty-icon {
  font-size: 2.6rem;
}
.empty-title {
  margin-top: 10px;
  font-weight: 900;
  font-size: 1.15rem;
  color: var(--gray-900);
}
.empty-desc {
  margin: 8px 0 18px;
  color: var(--gray-600);
  font-weight: 600;
}

/* 설정 */
.settings-grid {
  display: grid;
  grid-template-columns: 1fr;
  gap: 14px;
}

.setting-box {
  border: 1px solid rgba(229, 231, 235, 0.85);
  border-radius: var(--radius-2xl);
  padding: 14px;
  background: white;
}

.setting-title {
  font-weight: 900;
  color: var(--gray-900);
  margin-bottom: 10px;
}

.setting-row {
  display: flex;
  gap: 10px;
  align-items: flex-start;
}

.setting-col {
  display: flex;
  flex-direction: column;
  gap: 10px;
}

/* 프로필 이미지 설정 */
.profile-setting-row {
  align-items: flex-end;
}

.setting-avatar {
    width: 120px;
    height: 120px;
    border-radius: 50%;
    overflow: hidden;
    background: var(--primary-gradient);
    display: flex;
    align-items: center;
    justify-content: center;
    border: 1px solid var(--gray-300);
}

.setting-avatar-img {
    width: 100%;
    height: 100%;
    object-fit: cover;
}

.setting-avatar-placeholder {
    font-size: 1.8rem;
    font-weight: 700;
    color: white;
}

.setting-actions {
    display: flex;
    gap: 8px;
}

/* 칩 */
.chip-grid {
  display: grid;
  grid-template-columns: repeat(auto-fill, minmax(140px, 1fr));
  gap: 10px;
  margin-bottom: 12px;
}

.chip {
  display: flex;
  align-items: center;
  justify-content: center;
  gap: 8px;
  padding: 10px 12px;
  border-radius: var(--radius-full);
  border: 1px solid rgba(229, 231, 235, 0.95);
  background: #fff;
  cursor: pointer;
  font-weight: 800;
  color: var(--gray-800);
  user-select: none;
}

.chip.active {
  background: rgba(37, 99, 235, 0.08);
  border-color: rgba(37, 99, 235, 0.25);
  color: var(--primary-dark);
}

.chip-input {
  display: none;
}

/* 난이도 */
.difficulty-grid {
  display: grid;
  grid-template-columns: repeat(3, 1fr);
  gap: 10px;
  margin-bottom: 12px;
}

.difficulty {
  border: 1px solid rgba(229, 231, 235, 0.95);
  border-radius: var(--radius-2xl);
  padding: 12px;
  cursor: pointer;
  background: #fff;
}

.difficulty.active {
  background: rgba(37, 99, 235, 0.08);
  border-color: rgba(37, 99, 235, 0.25);
}

.difficulty-input {
  display: none;
}

.difficulty-top {
  display: flex;
  align-items: center;
  gap: 8px;
  font-weight: 900;
  color: var(--gray-900);
}

.difficulty-icon {
  font-size: 1.25rem;
}

.difficulty-desc {
  margin-top: 6px;
  font-size: 0.85rem;
  color: var(--gray-600);
  font-weight: 600;
}

.danger {
  border-color: rgba(239, 68, 68, 0.35);
  background: rgba(239, 68, 68, 0.04);
}

.danger-text {
  color: var(--gray-700);
  margin-bottom: 12px;
  font-weight: 600;
}

/* 반응형 */
@media (max-width: 1024px) {
  .mypage-shell {
    grid-template-columns: 1fr;
  }
  .side {
    position: static;
  }
  .difficulty-grid {
    grid-template-columns: 1fr;
  }
}

.section-head {
  display: flex;
  justify-content: space-between;
  align-items: flex-start;
  margin-bottom: 16px;
}

.section-head-left {
  flex: 1;
}

.scrap-counter {
  position: relative;
  padding: 8px 14px;
  background: var(--gray-100);
  border-radius: var(--radius-full);
  flex-shrink: 0;
  cursor: help;
  transition: background var(--transition-base);
}


.counter-text {
  font-size: 0.95rem;
  font-weight: 700;
  color: var(--gray-500);
}

.avatar-wrapper {
  position: relative;
  margin-right: 18px;
}

.avatar {
  width: 72px;
  height: 72px;
  border-radius: 50%;
  background: var(--primary-gradient);
  display: flex;
  align-items: center;
  justify-content: center;
  font-size: 2rem;
  font-weight: 700;
  color: white;
  overflow: hidden;
  position: relative;
  border: 2px solid white;
  box-shadow: 0 0 0 1px var(--gray-200);
}

.avatar-img {
  width: 100%;
  height: 100%;
  object-fit: cover;
}

.profile-meta {
  flex: 1;
  display: flex;
  flex-direction: column;
  justify-content: center;
}

.name-row {
  display: flex;
  align-items: center;
  gap: 8px;
  margin-bottom: 2px;
}

.settings-btn-sm {
  background: transparent;
  border: none;
  font-size: 1rem;
  cursor: pointer;
  opacity: 0.4;
  transition: opacity 0.2s;
  padding: 0;
  line-height: 1;
}

.settings-btn-sm:hover {
  opacity: 1;
}

.counter-tooltip {
  position: absolute;
  bottom: calc(100% + 8px);
  right: 0;
  padding: 10px 12px;
  background: rgba(0, 0, 0, 0.9);
  color: white;
  border-radius: var(--radius-lg);
  font-size: 0.85rem;
  white-space: nowrap;
  opacity: 0;
  visibility: hidden;
  transition: all 0.2s ease;
  pointer-events: none;
  z-index: 10;
}

.scrap-counter:hover .counter-tooltip {
  opacity: 1;
  visibility: visible;
  bottom: calc(100% + 12px);
}

.delete-confirm-box {
  background: #fff5f5;
  border: 1px solid #fed7d7;
  padding: 16px;
  border-radius: var(--radius-lg);
  margin-top: 12px;
}

.confirm-msg {
  font-size: 0.95rem;
  color: #c53030;
  margin-bottom: 12px;
  font-weight: 500;
}

.delete-input {
  margin-bottom: 12px;
}

.delete-actions {
  display: flex;
  justify-content: flex-end;
  gap: 8px;
}
</style>
