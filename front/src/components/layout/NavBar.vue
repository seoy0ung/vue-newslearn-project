<template>
  <header class="navbar-wrap">
    <nav class="navbar">
      <div class="container">
        <div class="nav-content">
          <!-- 로고 -->
          <router-link to="/" class="brand-link">
            <img src="/logo2.png" alt="NewsLearn" class="logo-img" />
          </router-link>

          <!-- 검색바 -->
          <div v-if="showNavSearch" class="search-container">
            <input
              v-model="searchQuery"
              type="text"
              class="search-input"
              placeholder="뉴스 검색..."
              @keyup.enter="handleSearch"
            />
            <button class="search-btn" @click="handleSearch">🔍</button>
          </div>

          <!-- 액션 -->
          <div class="nav-actions">
            
            
            <template v-if="authStore.isAuthenticated">
              <router-link to="/past-news" class="nav-link">지난 뉴스</router-link>
              <router-link to="/mypage" class="nav-link">마이페이지</router-link>
              <Button variant="outline" size="sm" @click="handleLogout">로그아웃</Button>
            </template>
            <template v-else>
              <router-link to="/login" class="nav-link">로그인</router-link>
              <router-link to="/register">
                <Button variant="primary" size="sm">회원가입</Button>
              </router-link>
            </template>
          </div>
        </div>
      </div>
    </nav>

    <div class="navbar-glow" aria-hidden="true"></div>
  </header>
</template>



<script setup>
import { ref, computed } from 'vue'
import { useRouter, useRoute } from 'vue-router'
import { useAuthStore } from '@/stores/auth'
import Button from '@/components/common/Button.vue'

const router = useRouter()
const route = useRoute()
const authStore = useAuthStore()

const searchQuery = ref('')

const showNavSearch = computed(() => route.path !== '/') 
// 라우트 name이 home이 아니면 검색 보여줌

const handleSearch = () => {
  const query = searchQuery.value.trim()
  if (!query) return
  const url = `https://search.naver.com/search.naver?where=news&query=${encodeURIComponent(query)}`
  window.open(url, '_blank')
  searchQuery.value = ''
}

const handleLogout = async () => {
  await authStore.logout()
  router.push('/').then(() => window.location.reload())
}
</script>


<style scoped>
.navbar-wrap {
  position: sticky;
  top: 0;
  z-index: 100;
  background: transparent;
}

.navbar {
  position: relative;
  z-index: 2;

  background: #fff;
  border-bottom: 1px solid rgba(229, 231, 235, 0.85);
  box-shadow: 0 1px 0 rgba(15, 23, 42, 0.03);
  padding: 10px 0;
  backdrop-filter: blur(14px);
  -webkit-backdrop-filter: blur(14px);

  isolation: isolate;
}

.navbar-glow {
  position: absolute;
  left: 0;
  right: 0;
  top: 100%;
  height: 25px;
  z-index: 1;
  pointer-events: none;

  /* 차분한 남색~민트 톤 */
  background: linear-gradient(
    90deg,
    rgb(0, 65, 161) 0%,
    rgb(0, 107, 214) 35%,
    rgb(10, 255, 230) 70%,
    rgb(0, 92, 184) 100%
  );

  filter: blur(18px);
  opacity: 0.9;
  transform: translateY(-6px); /* 경계에 딱 붙게 조정 */

  -webkit-mask-image: linear-gradient(to bottom, rgba(0,0,0,1), rgba(0,0,0,0));
  mask-image: linear-gradient(to bottom, rgba(0,0,0,1), rgba(0,0,0,0));
}


.nav-content {
  display: flex;
  align-items: center;
  gap: var(--spacing-lg);
}

.logo {
  font-size: 1.15rem;
  font-weight: 800;
  color: var(--gray-900);
  letter-spacing: -0.02em;
  white-space: nowrap;
}

.logo-dot {
  color: var(--primary);
  font-weight: 900;
}

.search-container {
  flex: 1;
  max-width: 560px;
  display: flex;
  gap: 10px;
  align-items: center;
}

.search-input {
  flex: 1;
  padding: 0.68rem 0.95rem;
  border: 1px solid rgba(229, 231, 235, 1);
  border-radius: var(--radius-full);
  font-size: 0.95rem;
  transition: box-shadow var(--transition-base), border-color var(--transition-base), background var(--transition-base);
  background: rgba(248, 250, 252, 0.9);
}

.search-input:focus {
  outline: none;
  border-color: rgba(37, 99, 235, 0.55);
  box-shadow: 0 0 0 4px rgba(37, 99, 235, 0.12);
  background: white;
}

.search-btn {
  width: 42px;
  height: 42px;
  border-radius: var(--radius-full);
  border: 1px solid rgba(229, 231, 235, 1);
  background: white;
  cursor: pointer;
  transition: transform var(--transition-base), box-shadow var(--transition-base), border-color var(--transition-base), background var(--transition-base);
  display: flex;
  align-items: center;
  justify-content: center;
  box-shadow: var(--shadow-sm);
}

.search-btn:hover {
  transform: translateY(-1px);
  box-shadow: var(--shadow-md);
  border-color: rgba(37, 99, 235, 0.22);
  background: rgba(37, 99, 235, 0.05);
}

.nav-actions {
  margin-left: auto;
  display: flex;
  align-items: center;
  gap: 12px;
  white-space: nowrap;
}

.nav-link {
  color: var(--gray-700);
  font-weight: 600;
  transition: color var(--transition-base);
  padding-right: 10px;
}

.nav-link:hover {
  color: var(--primary);
}

@media (max-width: 768px) {
  .nav-content {
    flex-wrap: wrap;
    gap: 10px;
  }
  .logo-img {
    height: 28px;
  }
}
.brand-link {
  text-decoration: none;
  display: flex;
  align-items: center;
}

.logo-img {
  height: 24px;
  width: auto;
}

</style>
