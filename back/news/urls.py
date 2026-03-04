from django.urls import path
from . import views


app_name = 'news'

urlpatterns = [
    # 카테고리
    path('categories/', views.CategoryListView.as_view(), name='categories'),

    path("recommend/", views.RecommendedNewsView.as_view(), name="recommend"),
    # 뉴스 생성 *배치*
    path('generate/batch/', views.NewsGenerateBatchView.as_view(), name='news-generate-batch'),
    path("discovery/random/", views.discovery_random_articles, name="discovery_random"),

    # 뉴스 API
    path('', views.NewsListView.as_view(), name='news_list'),
    path('recommended/', views.RecommendedNewsView.as_view(), name='recommended'),
    path('<int:pk>/', views.NewsDetailView.as_view(), name='news_detail'),
    path('search/', views.NewsSearchView.as_view(), name='news_search'),
    path('<int:pk>/scrap/', views.ScrapView.as_view(), name='scrap'),
    path('<int:article_id>/keyword/<str:keyword>/', views.KeywordView.as_view(), name='keyword'),  # keywords → keyword
    
    # 사용자 관련
    path('user/scraps/', views.ScrapListView.as_view(), name='scrap_list'),
]