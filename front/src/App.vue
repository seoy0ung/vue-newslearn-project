<template>
  <div id="app" class="app-shell">
    <main class="app-main">
      <RouterView />
    </main>

    <Footer />
  </div>
</template>

<script setup>
import { onMounted } from 'vue'
import { RouterView } from 'vue-router'
import { useAuthStore } from '@/stores/auth'

import Footer from '@/components/layout/Footer.vue'

const authStore = useAuthStore()

// 앱 시작 시 인증 체크
onMounted(() => {
  authStore.checkAuth()
})
</script>

<style>
@import '@/assets/main.css';

#app.app-shell {
  min-height: 100vh;
  display: flex;
  flex-direction: column;
  background: var(--gray-50);
}

.app-main {
  flex: 1;
}
</style>