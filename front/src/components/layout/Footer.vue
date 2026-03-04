<template>
  <footer class="footer">
    <div class="container footer-inner">
      <div class="footer-left">
        <div class="footer-brand">NewsLearn</div>

        <nav class="footer-links" aria-label="footer links">
          <a href="#" class="footer-link">이용약관</a>
          <span class="dot">|</span>
          <a href="#" class="footer-link">개인정보처리방침</a>
          <span class="dot">|</span>
          <a href="#" class="footer-link">문의</a>
        </nav>

        <p class="footer-copy">
          COPYRIGHT © {{ new Date().getFullYear() }} NewsLearn. ALL RIGHTS RESERVED.
        </p>
      </div>

      <!-- (옵션) 오른쪽에 작은 문구 -->
      <div class="footer-right">
        <span class="footer-mini">뉴스 요약 · 퀴즈 학습 서비스</span>
      </div>
    </div>
  </footer>
</template>

<style scoped>
.footer {
  margin-top: 0;
  padding: 22px 0;
  background: #fff;
  border-top: 1px solid rgba(229, 231, 235, 0.9);
}



.footer-inner {
  display: flex;
  align-items: center;
  justify-content: space-between;
  gap: 18px;
}

.footer-brand {
  font-weight: 900;
  color: var(--gray-900);
  letter-spacing: -0.02em;
  margin-bottom: 8px;
}

.footer-links {
  display: flex;
  align-items: center;
  gap: 10px;
  margin-bottom: 8px;
  flex-wrap: wrap;
}

.footer-link {
  color: var(--gray-600);
  font-weight: 700;
  font-size: 0.92rem;
  text-decoration: none;
  transition: color var(--transition-base);
}

.footer-link:hover {
  color: var(--primary);
}

.dot {
  color: var(--gray-300);
  font-weight: 800;
}

.footer-copy {
  margin: 0;
  color: var(--gray-500);
  font-size: 0.85rem;
  font-weight: 600;
}

.footer-right {
  color: var(--gray-500);
  font-weight: 700;
  font-size: 0.9rem;
  white-space: nowrap;
}

@media (max-width: 768px) {
  .footer-inner {
    flex-direction: column;
    align-items: flex-start;
  }
  .footer-right {
    white-space: normal;
  }
}
</style>
