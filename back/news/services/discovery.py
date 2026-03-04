# news/services/discovery.py
import random
from news.models import Article
from django.utils import timezone
from datetime import timedelta

def get_random_discovery_articles(excluded_categories, limit=5):
    """
    관심 카테고리를 제외한 '발견용 뉴스' 추천
    - 최근 7일 기사만
    - 최신 기사 위주 + 랜덤성
    """

    recent_days = 7
    cutoff = timezone.now() - timedelta(days=recent_days)

    qs = (
        Article.objects
        .exclude(category__name__in=excluded_categories)
        .filter(published_at__gte=cutoff)
        .order_by("-published_at")[:50]   # 최신 50개 중
    )

    articles = list(qs)
    random.shuffle(articles)

    return articles[:limit]
