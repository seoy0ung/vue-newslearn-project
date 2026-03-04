from django.db import models
from django.conf import settings


class Category(models.Model):
    """뉴스 카테고리"""
    
    name = models.CharField('카테고리명', max_length=50, unique=True)
    description = models.TextField('설명', blank=True)
    is_active = models.BooleanField('활성화', default=True)
    created_at = models.DateTimeField('생성일', auto_now_add=True)
    
    class Meta:
        db_table = 'categories'
        verbose_name = '카테고리'
        verbose_name_plural = '카테고리 목록'
    
    def __str__(self):
        return self.name


class UserInterest(models.Model):
    """사용자 관심 분야"""
    
    user = models.ForeignKey(
        settings.AUTH_USER_MODEL, 
        on_delete=models.CASCADE, 
        related_name='interests'
    )
    category = models.ForeignKey(
        Category, 
        on_delete=models.CASCADE, 
        related_name='interested_users'
    )
    created_at = models.DateTimeField('생성일', auto_now_add=True)
    
    class Meta:
        db_table = 'user_interests'
        unique_together = ('user', 'category')
        verbose_name = '관심 분야'
        verbose_name_plural = '관심 분야 목록'
    
    def __str__(self):
        return f"{self.user.nickname} - {self.category.name}"


class Article(models.Model):
    """뉴스 기사"""
    
    title = models.CharField('제목', max_length=500)
    content = models.TextField('내용')
    
    # 난이도별 요약
    summary_easy = models.TextField('쉬운 요약', blank=True)
    summary_medium = models.TextField('보통 요약', blank=True)
    summary_hard = models.TextField('어려운 요약', blank=True)
    
    category = models.ForeignKey(
        Category, 
        on_delete=models.RESTRICT, 
        related_name='articles'
    )
    
    source = models.CharField('출처', max_length=100, blank=True)
    url = models.URLField('원문 링크', max_length=1000, blank=True)
    image_url = models.URLField(
        '대표 이미지',
        max_length=1000,
        blank=True
    )

    keywords = models.JSONField('키워드', null=True, blank=True)
    
    published_at = models.DateTimeField('발행일', null=True, blank=True)
    created_at = models.DateTimeField('수집일', auto_now_add=True)
    
    class Meta:
        db_table = 'articles'
        ordering = ['-published_at']
        verbose_name = '기사'
        verbose_name_plural = '기사 목록'
        indexes = [
            models.Index(fields=['category']),
            models.Index(fields=['-published_at']),
            models.Index(fields=['-created_at']),
        ]
    
    def __str__(self):
        return self.title
    
    def get_summary_by_difficulty(self, difficulty):
        """난이도에 맞는 요약 반환"""
        if difficulty == 1:
            return self.summary_easy or self.summary_medium or self.content[:200]
        elif difficulty == 2:
            return self.summary_medium or self.content[:300]
        elif difficulty == 3:
            return self.summary_hard or self.content[:400]
        return self.summary_medium


class UserArticle(models.Model):
    """사용자-기사 관계 (읽음/스크랩)"""
    
    user = models.ForeignKey(
        settings.AUTH_USER_MODEL, 
        on_delete=models.CASCADE, 
        related_name='user_articles'
    )
    article = models.ForeignKey(
        Article, 
        on_delete=models.CASCADE, 
        related_name='user_records'
    )
    
    is_read = models.BooleanField('읽음 여부', default=False)
    is_scraped = models.BooleanField('스크랩 여부', default=False)
    
    read_at = models.DateTimeField('읽은 시각', null=True, blank=True)
    scraped_at = models.DateTimeField('스크랩 시각', null=True, blank=True)
    
    class Meta:
        db_table = 'user_articles'
        unique_together = ('user', 'article')
        indexes = [
            models.Index(fields=['user', 'is_read']),
            models.Index(fields=['user', 'is_scraped']),
        ]
        verbose_name = '사용자 기사'
        verbose_name_plural = '사용자 기사 목록'
    
    def __str__(self):
        return f"{self.user.nickname} - {self.article.title[:30]}"
