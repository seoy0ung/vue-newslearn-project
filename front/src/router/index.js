import { createRouter, createWebHistory } from 'vue-router'
import { useAuthStore } from '@/stores/auth'

const router = createRouter({
  history: createWebHistory(import.meta.env.BASE_URL),
  routes: [
    {
      path: '/',
      name: 'home',
      component: () => import('@/views/HomePage.vue'),
      meta: { requiresAuth: false }
    },
    {
      path: '/login',
      name: 'login',
      component: () => import('@/views/LoginPage.vue'),
      meta: { requiresAuth: false, guestOnly: true }
    },
    {
      path: '/register',
      name: 'register',
      component: () => import('@/views/RegisterPage.vue'),
      meta: { requiresAuth: false, guestOnly: true }
    },
    {
      path: '/mypage',
      name: 'mypage',
      component: () => import('@/views/MyPage.vue'),
      meta: { requiresAuth: true }
    },
    {
        path: '/past-news',
        name: 'past-news',
        component: () => import('@/views/PastNewsPage.vue'),
        meta: { requiresAuth: false }
    },
    {
      path: '/:pathMatch(.*)*',
      name: 'notfound',
      redirect: '/'
    }
  ]
})

// 네비게이션 가드
router.beforeEach((to, from, next) => {
  const authStore = useAuthStore()
  
  // localStorage 토큰도 체크!
  const hasToken = !!localStorage.getItem('access_token')
  const isAuthenticated = authStore.isAuthenticated || hasToken

  // 인증이 필요한 페이지
  if (to.meta.requiresAuth && !isAuthenticated) {
    next({ name: 'login', query: { redirect: to.fullPath } })
    return
  }

  // 게스트 전용 페이지 (로그인/회원가입)
  if (to.meta.guestOnly && isAuthenticated) {
    next({ name: 'home' })
    return
  }

  next()
})

export default router