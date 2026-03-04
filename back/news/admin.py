from django.contrib import admin
from .models import Category, Article, UserArticle, UserInterest


@admin.register(Category)
class CategoryAdmin(admin.ModelAdmin):
    list_display = ['name', 'is_active', 'created_at']
    list_filter = ['is_active']
    search_fields = ['name', 'description']


@admin.register(Article)
class ArticleAdmin(admin.ModelAdmin):
    list_display = ['title', 'category', 'source', 'published_at', 'created_at']
    list_filter = ['category', 'created_at', 'published_at']
    search_fields = ['title', 'content', 'source']
    date_hierarchy = 'published_at'
    
    fieldsets = (
        ('기본 정보', {
            'fields': ('title', 'content', 'category', 'source', 'url', 'keywords')
        }),
        ('요약', {
            'fields': ('summary_easy', 'summary_medium', 'summary_hard'),
            'classes': ('collapse',)
        }),
        ('날짜', {
            'fields': ('published_at',)
        }),
    )


@admin.register(UserArticle)
class UserArticleAdmin(admin.ModelAdmin):
    list_display = ['user', 'article', 'is_read', 'is_scraped', 'read_at']
    list_filter = ['is_read', 'is_scraped', 'read_at']
    search_fields = ['user__email', 'user__nickname', 'article__title']
    date_hierarchy = 'read_at'


@admin.register(UserInterest)
class UserInterestAdmin(admin.ModelAdmin):
    list_display = ['user', 'category', 'created_at']
    list_filter = ['category', 'created_at']
    search_fields = ['user__email', 'user__nickname']
