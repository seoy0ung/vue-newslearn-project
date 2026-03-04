<!-- RegisterPage.vue -->
<template>
  <div class="auth-page">
    <div class="bg"></div>
    <div class="bg-blob blob-1"></div>
    <div class="bg-blob blob-2"></div>

    <div class="register-shell">
      <!-- LEFT: 비주얼 패널 -->
      <section class="visual">
        <div class="visual-top">
          <div class="brand-mini">
            <span class="mark">✺</span>
            <span class="name">NewsLearn</span>
          </div>
        </div>

        <div class="visual-content">
          <p class="visual-kicker">Stay smart, stay informed</p>
          <h1 class="visual-title">
            Sign up for curated news<br />
            and level up your knowledge
          </h1>

          <div class="visual-badges">
            <span class="badge">10분 요약</span>
            <span class="badge">퀴즈로 복습</span>
            <span class="badge">경험치 성장</span>
          </div>
        </div>
      </section>

      <!-- RIGHT: 폼 -->
      <section class="panel">
        <div class="panel-head">
          <h2>Create an account</h2>
          <p class="sub">
            이미 계정이 있나요?
            <router-link to="/login" class="link-primary">로그인</router-link>
          </p>
        </div>

        <div class="panel-body">
          <form class="form" @submit.prevent="handleRegister">
            <Input
              id="email"
              v-model="form.email"
              label="이메일"
              type="email"
              placeholder="example@email.com"
              required
              :error="errors.email"
            />

            <Input
              id="nickname"
              v-model="form.nickname"
              label="닉네임"
              type="text"
              placeholder="사용할 닉네임을 입력하세요"
              required
              :error="errors.nickname"
            />

            <Input
              id="password"
              v-model="form.password"
              label="비밀번호"
              type="password"
              placeholder="8자 이상 입력하세요"
              required
              :error="errors.password"
            />

            <Input
              id="password_confirm"
              v-model="form.password_confirm"
              label="비밀번호 확인"
              type="password"
              placeholder="비밀번호를 다시 입력하세요"
              required
              :error="errors.password_confirm"
            />

            <!-- 관심분야 -->
            <div class="form-group">
              <div class="row-head">
                <label class="form-label">관심 분야 <span class="req">*</span></label>
                <span class="hint">최소 1개</span>
              </div>

              <div class="chips">
                <label
                  v-for="category in categories"
                  :key="category.id"
                  class="chip"
                  :class="{ active: form.interest_categories.includes(category.id) }"
                >
                  <input
                    type="checkbox"
                    :value="category.id"
                    v-model="form.interest_categories"
                  />
                  <span>{{ category.name }}</span>
                </label>
              </div>

              <p v-if="errors.interest_categories" class="form-error">
                {{ errors.interest_categories }}
              </p>
            </div>

            <!-- 난이도 -->
            <div class="form-group">
              <div class="row-head">
                <label class="form-label">난이도 <span class="req">*</span></label>
                <span class="hint">요약 난이도</span>
              </div>

              <div class="level-grid">
                <label
                  v-for="level in difficultyLevels"
                  :key="level.value"
                  class="level"
                  :class="{ active: form.difficulty_level === level.value }"
                >
                  <input
                    type="radio"
                    :value="level.value"
                    v-model="form.difficulty_level"
                  />
                  <div class="level-inner">
                    <span class="ico">{{ level.icon }}</span>
                    <span class="nm">{{ level.label }}</span>
                    <span class="ds">{{ level.desc }}</span>
                  </div>
                </label>
              </div>

              <p v-if="errors.difficulty_level" class="form-error">
                {{ errors.difficulty_level }}
              </p>
            </div>

            <div v-if="errors.general" class="error-message">
              {{ errors.general }}
            </div>

            <Button
              variant="primary"
              size="lg"
              :loading="loading"
              class="submit-btn"
              type="submit"
            >
              Get Started
            </Button>
          </form>
        </div>

        <div class="panel-foot">
          <p class="tiny">
            계속 진행하면 서비스 이용약관 및 개인정보처리방침에 동의한 것으로 간주됩니다.
          </p>
        </div>
      </section>
    </div>
  </div>
</template>

<script setup>
import { ref, onMounted } from 'vue'
import { useRouter } from 'vue-router'
import { useAuthStore } from '@/stores/auth'
import { categoryAPI } from '@/services/api'
import Input from '@/components/common/Input.vue'
import Button from '@/components/common/Button.vue'

const router = useRouter()
const authStore = useAuthStore()

const categories = ref([])

const difficultyLevels = [
  { value: 'easy', label: '쉬움', icon: '🌱', desc: '아주 쉽게' },
  { value: 'medium', label: '보통', icon: '📚', desc: '딱 적당히' },
  { value: 'hard', label: '어려움', icon: '🎓', desc: '깊게' }
]

const form = ref({
  email: '',
  nickname: '',
  password: '',
  password_confirm: '',
  interest_categories: [],
  difficulty_level: 'medium',
  terms_agreed: true,
  privacy_agreed: true,
})

const errors = ref({
  email: '',
  nickname: '',
  password: '',
  password_confirm: '',
  interest_categories: '',
  difficulty_level: '',
  general: ''
})

const loading = ref(false)

onMounted(async () => {
  try {
    const response = await categoryAPI.getCategories()
    categories.value = response.data
  } catch (error) {
    console.error('카테고리 로드 실패:', error)
  }
})

const validateForm = () => {
  errors.value = {
    email: '',
    nickname: '',
    password: '',
    password_confirm: '',
    interest_categories: '',
    difficulty_level: '',
    general: ''
  }

  let isValid = true

  if (!form.value.email) {
    errors.value.email = '이메일을 입력해주세요.'
    isValid = false
  } else if (!/\S+@\S+\.\S+/.test(form.value.email)) {
    errors.value.email = '올바른 이메일 형식이 아닙니다.'
    isValid = false
  }

  if (!form.value.nickname) {
    errors.value.nickname = '닉네임을 입력해주세요.'
    isValid = false
  } else if (form.value.nickname.length < 2) {
    errors.value.nickname = '닉네임은 2자 이상이어야 합니다.'
    isValid = false
  }

  if (!form.value.password) {
    errors.value.password = '비밀번호를 입력해주세요.'
    isValid = false
  } else if (form.value.password.length < 8) {
    errors.value.password = '비밀번호는 8자 이상이어야 합니다.'
    isValid = false
  }

  if (form.value.password !== form.value.password_confirm) {
    errors.value.password_confirm = '비밀번호가 일치하지 않습니다.'
    isValid = false
  }

  if (form.value.interest_categories.length === 0) {
    errors.value.interest_categories = '최소 1개 이상의 관심 분야를 선택해주세요.'
    isValid = false
  }

  if (!form.value.difficulty_level) {
    errors.value.difficulty_level = '난이도를 선택해주세요.'
    isValid = false
  }

  return isValid
}

const handleRegister = async () => {
  if (!validateForm()) return
  loading.value = true

  try {
    const difficultyMap = { easy: 1, medium: 2, hard: 3 }

    await authStore.register({
      email: form.value.email,
      nickname: form.value.nickname,
      password: form.value.password,
      interests: form.value.interest_categories,
      difficulty: difficultyMap[form.value.difficulty_level] || 2,
      terms_agreed: form.value.terms_agreed,
      privacy_agreed: form.value.privacy_agreed
    })

    router.push('/')
  } catch (error) {
    console.error('회원가입 실패:', error)

    if (error.response?.data) {
      const errorData = error.response.data
      if (errorData.email) errors.value.email = errorData.email[0]
      if (errorData.nickname) errors.value.nickname = errorData.nickname[0]
      if (errorData.password) errors.value.password = errorData.password[0]
      if (!errorData.email && !errorData.nickname && !errorData.password) {
        errors.value.general = '회원가입에 실패했습니다. 다시 시도해주세요.'
      }
    } else {
      errors.value.general = '회원가입에 실패했습니다. 다시 시도해주세요.'
    }
  } finally {
    loading.value = false
  }
}
</script>

<style scoped>
.auth-page{
  min-height:100vh;
  display:grid;
  place-items:center;
  position:relative;
  overflow:hidden;
  background:#eef5ff;
  padding:24px;
}

.bg{
  position:absolute; inset:0;
  background:
    radial-gradient(1200px 700px at 18% 18%, rgba(0,107,214,.26), transparent 60%),
    radial-gradient(900px 600px at 82% 42%, rgba(10,255,230,.16), transparent 60%),
    radial-gradient(900px 600px at 50% 92%, rgba(0,65,161,.16), transparent 60%),
    var(--auth-grad);
  opacity:.24;
}

.bg-blob{
  position:absolute;
  width:560px; height:560px;
  filter: blur(46px);
  opacity:.55;
  border-radius: 40% 60% 70% 30% / 40% 40% 60% 60%;
  animation: float 9s ease-in-out infinite;
}
.blob-1{ background: linear-gradient(135deg, rgb(0,107,214), rgb(10,255,230)); }
.blob-2{ background: linear-gradient(135deg, rgb(0,65,161), rgb(0,92,184)); }


@keyframes float{
  0%,100%{ transform: translateY(0) translateX(0) scale(1); }
  50%{ transform: translateY(22px) translateX(12px) scale(1.03); }
}

.register-shell{
  position:relative;
  z-index:2;
  width: min(1080px, 100%);
  display:grid;
  grid-template-columns: 1.1fr 1fr;
  border-radius: 26px;
  overflow:hidden;
  box-shadow: 0 40px 110px rgba(2,6,23,.26);
  border: 1px solid rgba(255,255,255,.55);
  background: rgba(255,255,255,.45);
  backdrop-filter: blur(14px);
}

.visual{
  position:relative;
  padding: 26px;
    background:
    radial-gradient(700px 420px at 30% 20%, rgba(255,255,255,.22), transparent 60%),
    var(--auth-grad);
}

.visual-top{
  display:flex;
  justify-content:flex-start;
}
.brand-mini{
  display:flex; align-items:center; gap:10px;
  color:white;
  font-weight:800;
}
.brand-mini .mark{
  width:36px; height:36px;
  border-radius: 14px;
  display:grid; place-items:center;
  background: rgba(255,255,255,.18);
  border: 1px solid rgba(255,255,255,.25);
}
.brand-mini .name{
  letter-spacing:-.02em;
}

.visual-content{
  height: calc(100% - 40px);
  display:flex;
  flex-direction:column;
  justify-content:flex-end;
  padding: 10px 6px 6px;
  color:white;
}
.visual-kicker{
  margin:0 0 10px;
  font-size:14px;
  opacity:.85;
}
.visual-title{
  margin:0 0 14px;
  font-size:34px;
  line-height:1.15;
  letter-spacing:-.02em;
  font-weight:900;
  text-shadow: 0 18px 60px rgba(0,0,0,.18);
}
.visual-badges{
  display:flex; gap:10px; flex-wrap:wrap;
}
.badge{
  font-size:12.5px;
  padding: 8px 10px;
  border-radius: 999px;
  background: rgba(255,255,255,.18);
  border: 1px solid rgba(255,255,255,.22);
}

.panel{
  background: rgba(255,255,255,.72);
  display:flex;
  flex-direction:column;
  min-height: 620px;
}
.panel-head{
  padding: 26px 26px 12px;
}
.panel-head h2{
  margin:0;
  font-size:24px;
  font-weight:900;
  letter-spacing:-.02em;
  color:#0f172a;
}
.panel-head .sub{
  margin:8px 0 0;
  font-size:13px;
  color: rgba(15,23,42,.60);
}
.link-primary{
  margin-left:6px;
  color: rgb(0,107,214);
  font-weight:800;
}
.link-primary:hover{ 
  text-decoration: underline;
  color: rgb(0,65,161); 
}

.panel-body{
  padding: 10px 26px 16px;
  overflow:auto;
  max-height: 560px;
}
.form{ display:flex; flex-direction:column; gap:14px; }

.form-group{
  margin-top: 2px;
  padding-top: 6px;
}

.row-head{
  display:flex;
  align-items:baseline;
  justify-content:space-between;
  margin-bottom: 10px;
}
.form-label{
  font-weight:800;
  color:#0f172a;
}
.req{ color:#ef4444; margin-left:4px; }
.hint{
  font-size:12px;
  color: rgba(15,23,42,.50);
}

.chips{
  display:flex;
  flex-wrap:wrap;
  gap:10px;
}
.chip{
  display:inline-flex;
  align-items:center;
  gap:8px;
  padding: 10px 12px;
  border-radius: 999px;
  border: 1px solid rgba(15,23,42,.12);
  background: rgba(255,255,255,.75);
  cursor:pointer;
  user-select:none;
  transition: .18s ease;
}
.chip input{ display:none; }
.chip span{
  font-size:13px;
  font-weight:700;
  color: rgba(15,23,42,.75);
}
.chip.active{
  border-color: rgba(0,107,214,.40);
  background: rgba(0,107,214,.10);
}
.chip.active span{ color: rgb(0,65,161); }

.level-grid{
  display:grid;
  grid-template-columns: repeat(3, 1fr);
  gap:10px;
}
.level{
  border-radius: 16px;
  border: 1px solid rgba(15,23,42,.12);
  background: rgba(255,255,255,.75);
  cursor:pointer;
  transition: .18s ease;
  padding: 12px 10px;
  text-align:center;
}
.level input{ display:none; }
.level:hover{
  transform: translateY(-2px);
  box-shadow: 0 14px 40px rgba(2,6,23,.10);
}

.level.active{
  border-color: rgba(0,107,214,.40);
  background: rgba(0,107,214,.10);
}
.level-inner{ display:flex; flex-direction:column; gap:4px; }
.ico{ font-size:22px; }
.nm{ font-weight:900; color:#0f172a; font-size:14px; }
.ds{ font-size:11.5px; color: rgba(15,23,42,.55); }

.form-error{
  margin-top: 8px;
  font-size: 12.5px;
  color:#ef4444;
}

.error-message{
  padding: 10px 12px;
  border-radius: 12px;
  background: rgba(239,68,68,.10);
  color: #ef4444;
  font-size: 13px;
  text-align:center;
  border: 1px solid rgba(239,68,68,.18);
}

.submit-btn{ width:100%; margin-top: 2px; }

.panel-foot{
  padding: 12px 26px 18px;
  border-top: 1px solid rgba(15,23,42,.06);
}
.tiny{
  margin:0;
  font-size:12px;
  color: rgba(15,23,42,.45);
}

@media (max-width: 980px){
  .register-shell{ grid-template-columns: 1fr; }
  .visual{ min-height: 240px; }
  .panel{ min-height: auto; }
  .panel-body{ max-height: 60vh; }
  .level-grid{ grid-template-columns: 1fr; }
}
</style>
