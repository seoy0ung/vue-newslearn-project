<template>
  <div class="category-tabs">
    <nav class="tabs-inline" aria-label="카테고리">
      <!-- 전체 보기 (추가) -->
      <button
        class="tab-link"
        :class="{ active: !selectedCategory }"
        type="button"
        @click="selectCategory(null)"
      >
        전체
      </button>
      <span class="sep">|</span>

      <template v-for="(category, idx) in displayCategories" :key="category.id">
        <button
          class="tab-link"
          :class="{ active: selectedCategory === category.id }"
          type="button"
          @click="selectCategory(category.id)"
        >
          {{ category.name }}
        </button>
        <span v-if="idx !== displayCategories.length - 1" class="sep">|</span>
      </template>
    </nav>
  </div>
</template>


<script setup>
import { computed } from 'vue'
import { useNewsStore } from '@/stores/news'
import { useAuthStore } from '@/stores/auth'

const props = defineProps({
  embedded: { type: Boolean, default: false },
  modelValue: { type: [Number, String], default: undefined },
  showAll: { type: Boolean, default: false }
})

const emit = defineEmits(['update:modelValue'])

const newsStore = useNewsStore()
const authStore = useAuthStore()

const categories = computed(() => newsStore.categories)

// v-model이 있으면 그것을, 없으면 store 값을 사용
const selectedCategory = computed(() => {
    return props.modelValue !== undefined ? props.modelValue : newsStore.selectedCategory
})

const displayCategories = computed(() => {
  if (props.showAll) {
    // 전체 카테고리 표시
    return newsStore.categories
  } else {
    // 관심분야만 표시
    const interestIds = authStore.user?.interest_categories || []
    return newsStore.categories.filter(cat => interestIds.includes(cat.id))
  }
})

const selectCategory = (categoryId) => {
  if (props.modelValue !== undefined) {
    emit('update:modelValue', categoryId)
  } else {
    newsStore.selectCategory(categoryId)
  }
}
</script>


<style scoped>
.category-tabs {
  background: transparent;
}

/* 한 줄 텍스트 탭 */
.tabs-inline {
  display: flex;
  flex-wrap: wrap;
  align-items: center;
  gap: 10px;
}

/* 버튼 기본 스타일 제거 -> 텍스트처럼 */
.tab-link {
  all: unset;
  cursor: pointer;
  font-size: 0.95rem;
  font-weight: 700;
  color: var(--gray-400);
  letter-spacing: -0.01em;
  line-height: 1.2;
}

/* 구분자 */
.sep {
  margin-left: 10px;
  color: var(--gray-200);
  font-weight: 600;
}

/* 활성 탭 */
.tab-link.active {
  color: var(--gray-900);
}

/* hover */
.tab-link:hover {
  color: var(--gray-900);
}
</style>

