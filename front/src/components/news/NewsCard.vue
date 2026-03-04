<!-- NewsCard.vue -->
<template>
  <div
    class="news-card"
    :class="{ 'is-read': news.is_read }"
    @click="$emit('click')"
  >
    <!-- 읽음 표시 -->
    <div v-if="news.is_read" class="read-badge">
      읽음
    </div>

    <!-- 이미지 -->
    <div class="news-image">
      <img
        v-if="news.image_url"
        :src="news.image_url"
        :alt="news.title"
        @error="handleImageError"
      />
      <div v-else class="image-placeholder">📰</div>

      <!-- 카테고리 -->
      <span v-if="showCategoryBadge" class="category-badge">
        {{ news.category?.name || '기타' }}
      </span>

      <!-- 후속기사 배지 (간단하게!) -->
      <span v-if="news.follow_up_of" class="follow-up-badge">
        🔄 후속기사
      </span>

      <!-- 스크랩 -->
      <button
        v-if="showScrapButton"
        class="scrap-btn"
        :class="{ active: news.is_scraped }"
        @click.stop="$emit('toggle-scrap')"
        aria-label="스크랩"
      >
        <span class="scrap-icon">{{ news.is_scraped ? '❤️' : '🤍' }}</span>
      </button>
    </div>

    <!-- 내용 -->
    <div class="news-content">
      <h3 class="news-title">{{ news.title }}</h3>
      <p class="news-description">
        {{ truncateText(getSummary(news), 30) }}
      </p>
    </div>
  </div>
</template>

<script setup>
import { computed } from 'vue'
import { useAuthStore } from '@/stores/auth'

defineEmits(['click', 'toggle-scrap'])

const props = defineProps({
  news: { type: Object, required: true },
  showCategoryBadge: { type: Boolean, default: true }, // 추가!
})

const authStore = useAuthStore()
const showScrapButton = computed(() => authStore.isAuthenticated)

const getSummary = (news) => news.summary_medium || news.summary_easy || news.content || ''

const truncateText = (text, maxLength) => {
  if (!text) return ''
  if (text.length <= maxLength) return text
  return text.substring(0, maxLength) + '...'
}


const handleImageError = (e) => {
  e.target.style.display = 'none'
}


</script>

<style scoped>
.news-card {
  position: relative;
  background: var(--surface);
  border-radius: var(--radius-2xl);
  overflow: hidden;
  border: 1px solid rgba(229, 231, 235, 0.85);
  box-shadow: var(--shadow-sm);
  cursor: pointer;
  transition: transform var(--transition-base), box-shadow var(--transition-base), border-color var(--transition-base);
  height: 100%;
  display: flex;
  flex-direction: column;
}

.news-card:hover {
  transform: translateY(-2px);
  box-shadow: var(--shadow-md);
  border-color: rgba(37, 99, 235, 0.18);
}

.news-image {
  position: relative;
  width: 100%;
  height: 150px;
  overflow: hidden;
  background: var(--gray-100);
}

.news-image img {
  width: 100%;
  height: 100%;
  object-fit: cover;
  transition: transform var(--transition-slow);
}

.news-card:hover .news-image img {
  transform: scale(1.03);
}

.image-placeholder {
  width: 100%;
  height: 100%;
  display: flex;
  align-items: center;
  justify-content: center;
  font-size: 3rem;
  background: linear-gradient(135deg, var(--gray-100) 0%, var(--gray-200) 100%);
}

.category-badge {
  position: absolute;
  top: 12px;
  left: 12px;
  padding: 6px 10px;
  background: rgba(255, 255, 255, 0.92);
  backdrop-filter: blur(10px);
  border-radius: var(--radius-full);
  font-size: 0.75rem;
  font-weight: 700;
  color: var(--primary-dark);
  border: 1px solid rgba(229, 231, 235, 0.8);
}

.scrap-btn {
  position: absolute;
  top: 10px;
  right: 10px;
  width: 38px;
  height: 38px;
  background: rgba(255, 255, 255, 0.92);
  backdrop-filter: blur(10px);
  border: 1px solid rgba(229, 231, 235, 0.85);
  border-radius: var(--radius-full);
  cursor: pointer;
  transition: transform var(--transition-base), box-shadow var(--transition-base), background var(--transition-base);
  display: flex;
  align-items: center;
  justify-content: center;
  box-shadow: var(--shadow-sm);
  z-index: 20;
}

.scrap-btn:hover {
  transform: scale(1.04);
  box-shadow: var(--shadow-md);
}

.scrap-icon {
  font-size: 1.05rem;
  line-height: 1;
}

.news-content {
  padding: 16px 16px 14px;
  flex: 1;
  display: flex;
  flex-direction: column;
  gap: 10px;
}

.news-title {
  font-size: 1.05rem;
  font-weight: 700;
  color: var(--gray-900);
  line-height: 1.35;
  margin: 0;
  display: -webkit-box;
  -webkit-line-clamp: 2;
  -webkit-box-orient: vertical;
  overflow: hidden;
}

.news-description {
  font-size: 0.92rem;
  color: var(--gray-600);
  line-height: 1.55;
  margin: 0;
  flex: 1;
}

.news-footer {
  display: flex;
  align-items: center;
  justify-content: space-between;
  padding-top: 12px;
  border-top: 1px solid rgba(229, 231, 235, 0.7);
}

.news-date,
.news-source {
  font-size: 0.8rem;
  color: var(--gray-500);
}

.news-source {
  font-weight: 600;
}

.news-card.is-read {
  
}

/* 이미지 img 태그에만 opacity! */
.news-card.is-read .news-image img,
.news-card.is-read .image-placeholder {
  opacity: 0.5;
}

/* 텍스트 영역만 opacity! */
.news-card.is-read .news-content {
  opacity: 0.5;
}

/* 카테고리 배지도 흐리게! */
.news-card.is-read .category-badge {
  opacity: 0.5;
}


.read-badge {
  position: absolute;
  top: 12px;
  left: 12px;
  z-index: 10;
  background: rgba(15, 23, 42, 0.78);
  color: white;
  padding: 4px 10px;
  border-radius: var(--radius-full);
  font-size: 0.72rem;
  font-weight: 700;
  letter-spacing: -0.01em;
}

@media (max-width: 768px) {
  .news-image { height: 140px; }
  .news-title { font-size: 1rem; }
  .news-description { font-size: 0.88rem; }
}

.follow-up-badge {
  position: absolute;
  bottom: 12px;
  left: 12px;
  padding: 5px 10px;
  background: rgba(16, 185, 129, 0.92);
  backdrop-filter: blur(10px);
  border-radius: var(--radius-full);
  font-size: 0.72rem;
  font-weight: 700;
  color: white;
  border: 1px solid rgba(255, 255, 255, 0.3);
  z-index: 10;
}
</style>
