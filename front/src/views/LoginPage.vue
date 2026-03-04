<!-- LoginPage.vue -->
<template>
  <div class="auth-page">
    <div class="bg"></div>
    <div class="bg-blob blob-1"></div>
    <div class="bg-blob blob-2"></div>

    <div class="auth-frame">
      <div class="brand">
        <div class="brand-mark">✺</div>
        <div class="brand-text">
          <h1>NewsLearn</h1>
          <p>하루 10분으로 세상 알기</p>
        </div>
      </div>

      <div class="auth-card">
        <div class="card-head">
          <h2>Welcome back</h2>
          <p class="sub">이메일과 비밀번호를 입력해주세요</p>
        </div>

        <form class="form" @submit.prevent="handleLogin">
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
            id="password"
            v-model="form.password"
            label="비밀번호"
            type="password"
            placeholder="비밀번호를 입력하세요"
            required
            :error="errors.password"
          />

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
            로그인
          </Button>


          <div class="footer-links">
            <p>
              계정이 없으신가요?
              <router-link to="/register" class="link-primary">
                회원가입
              </router-link>
            </p>
          </div>
        </form>
      </div>
    </div>
  </div>
</template>

<script setup>
import { ref } from 'vue'
import { useRouter } from 'vue-router'
import { useAuthStore } from '@/stores/auth'
import Input from '@/components/common/Input.vue'
import Button from '@/components/common/Button.vue'

const router = useRouter()
const authStore = useAuthStore()

const form = ref({
  email: '',
  password: ''
})

const errors = ref({
  email: '',
  password: '',
  general: ''
})

const loading = ref(false)

const validateForm = () => {
  errors.value = { email: '', password: '', general: '' }
  let isValid = true

  if (!form.value.email) {
    errors.value.email = '이메일을 입력해주세요.'
    isValid = false
  } else if (!/\S+@\S+\.\S+/.test(form.value.email)) {
    errors.value.email = '올바른 이메일 형식이 아닙니다.'
    isValid = false
  }

  if (!form.value.password) {
    errors.value.password = '비밀번호를 입력해주세요.'
    isValid = false
  }

  return isValid
}

const handleLogin = async (event) => {
  
  // 폼 제출 막기 (이중 안전장치)
  event?.preventDefault()
  
  if (!validateForm()) {
    return
  }
  
  loading.value = true
  errors.value.general = ''

  try {
    await authStore.login({
      email: form.value.email,
      password: form.value.password
    })

    await new Promise(resolve => setTimeout(resolve, 100))
    router.replace('/')
    
  } catch (error) {
    console.error('❌ 로그인 에러 발생:', error)
    console.error('에러 응답:', error.response)
    
    // 비밀번호 비우기
    form.value.password = ''
    
    // 에러 메시지 설정
    if (error.response?.status === 401) {
      errors.value.general = '이메일 또는 비밀번호가 일치하지 않습니다.'
    } else if (error.response?.status === 400) {
      errors.value.general = '이메일과 비밀번호를 확인해주세요.'
    } else {
      errors.value.general = '로그인에 실패했습니다. 다시 시도해주세요.'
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
    radial-gradient(1200px 700px at 18% 18%, rgba(0,107,214,.28), transparent 60%),
    radial-gradient(900px 600px at 82% 42%, rgba(10,255,230,.18), transparent 60%),
    radial-gradient(900px 600px at 50% 92%, rgba(0,65,161,.18), transparent 60%),
    var(--auth-grad);
  opacity: .26;
}

.bg-blob{
  position:absolute;
  width:520px; height:520px;
  filter: blur(60px);
  opacity:.55;
  border-radius: 40% 60% 70% 30% / 40% 40% 60% 60%;
  animation: float 8s ease-in-out infinite;
}
.blob-1{
  background: linear-gradient(135deg, rgb(0,107,214), rgb(10,255,230));
}
.blob-2{
  background: linear-gradient(135deg, rgb(0,65,161), rgb(0,92,184));
}

@keyframes float{
  0%,100%{ transform: translateY(0) translateX(0) scale(1); }
  50%{ transform: translateY(18px) translateX(10px) scale(1.03); }
}

.auth-frame{
  position:relative;
  width:100%;
  max-width:520px;
  z-index:2;
}

.brand{
  display:flex;
  align-items:center;
  justify-content:center;
  gap:12px;
  margin-bottom:18px;
  color:#0f172a;
}
.brand-mark{
  width:44px; height:44px;
  display:grid; place-items:center;
  border-radius:14px;
  background: rgba(255,255,255,.65);
  border: 1px solid rgba(255,255,255,.7);
  box-shadow: 0 10px 30px rgba(2,6,23,.10);
  font-size:20px;
}
.brand-text h1{
  margin:0;
  font-size:20px;
  font-weight:900;
  letter-spacing:-.02em;
}
.brand-text p{
  margin:2px 0 0;
  font-size:13px;
  color: rgba(15,23,42,.65);
}

.auth-card{
  background: rgba(255,255,255,.72);
  border: 1px solid rgba(255,255,255,.65);
  backdrop-filter: blur(14px);
  border-radius: 22px;
  padding: 24px;
  box-shadow: 0 30px 80px rgba(2,6,23,.22);
}

.card-head{
  text-align:center;
  margin-bottom: 18px;
}
.card-head h2{
  margin:0;
  font-size:22px;
  font-weight:900;
  letter-spacing:-.02em;
  color:#0f172a;
}
.card-head .sub{
  margin:8px 0 0;
  font-size:13.5px;
  color: rgba(15,23,42,.60);
}

.form{ display:flex; flex-direction:column; gap:14px; }

.submit-btn{ width:100%; }

.error-message{
  padding: 10px 12px;
  border-radius: 12px;
  background: rgba(239,68,68,.10);
  color: #ef4444;
  font-size: 13px;
  text-align:center;
  border: 1px solid rgba(239,68,68,.18);
  animation: shake 0.3s ease;
}

@keyframes shake {
  0%, 100% { transform: translateX(0); }
  25% { transform: translateX(-5px); }
  75% { transform: translateX(5px); }
}


.footer-links{
  margin-top: 4px;
  text-align:center;
  font-size: 13px;
  color: rgba(15,23,42,.65);
}
.link-primary{
  margin-left: 6px;
  color: rgb(0, 107, 214);
  font-weight: 700;
}
.link-primary:hover{ 
  text-decoration: underline;
  color: rgb(0, 65, 161); 
}

.tiny{
  margin: 12px 0 0;
  text-align:center;
  font-size:12px;
  color: rgba(15,23,42,.45);
}

@media (max-width: 480px){
  .auth-card{ padding: 18px; }
}
</style>
