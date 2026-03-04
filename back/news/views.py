from rest_framework import status, generics
from rest_framework.permissions import IsAuthenticated, AllowAny
from rest_framework.response import Response
from rest_framework.views import APIView
from django.db.models import Q
from django.utils import timezone
from django.conf import settings
from datetime import date
from openai import OpenAI
import json

import requests
from bs4 import BeautifulSoup

from .models import Article, Category, UserArticle
from .serializers import ArticleListSerializer, ArticleDetailSerializer
from accounts.models import ExperienceLog
from rest_framework.decorators import api_view, permission_classes
from rest_framework.response import Response
from django.shortcuts import get_object_or_404
from news.services.followup import get_followup_articles

client = OpenAI(api_key=settings.OPENAI_API_KEY)


# ============================================
# 뉴스 CRUD
# ============================================

class NewsListView(generics.ListAPIView):
    """
    뉴스 목록
    - 기본: 오늘 뉴스 (로그인 시 관심 카테고리 우선)
    - ?scope=archive : 과거 뉴스 (관심필터 X)
    - ?scope=all     : 전체 뉴스 (원하면 관심필터 적용/미적용 선택)
    - ?date=YYYY-MM-DD : 해당 날짜 뉴스 (관심필터 X)  추가 규칙
    """
    permission_classes = [AllowAny]
    serializer_class = ArticleListSerializer
    pagination_class = None

    def get_queryset(self):
        user = self.request.user
        queryset = Article.objects.select_related('category')

        target_date = self.request.query_params.get('date')
        today = timezone.localdate()
        scope = self.request.query_params.get("scope", "today")

        # 1) 날짜 필터
        if target_date:
            queryset = queryset.filter(created_at__date=target_date)
        else:
            # 2) scope 기반 날짜 정책
            if scope == "today":
                queryset = queryset.filter(created_at__date=today)
            elif scope == "archive":
                queryset = queryset.exclude(created_at__date=today)
            elif scope == "all":
                pass

        if user.is_authenticated and (not target_date) and scope == "today":
            interests = list(user.interests.values_list('category_id', flat=True))
            if interests:
                queryset = queryset.filter(category_id__in=interests)

        # 3) 카테고리 필터 (탭 선택 시)
        category = self.request.query_params.get('category')
        if category:
            queryset = queryset.filter(category__name=category)

        return queryset.order_by('-published_at')




class NewsDetailView(APIView):
    """뉴스 상세"""
    permission_classes = [AllowAny]
    
    def get(self, request, pk):
        try:
            article = Article.objects.select_related('category').get(pk=pk)
        except Article.DoesNotExist:
            return Response({'error': '기사를 찾을 수 없습니다'}, status=404)
        
        if request.user.is_authenticated:
            user_article, created = UserArticle.objects.get_or_create(
                user=request.user,
                article=article,
                defaults={'is_read': False}
            )
            
            if not user_article.is_read or created:
                user_article.is_read = True
                user_article.read_at = timezone.now()
                user_article.save()
                
                today = date.today()
                today_count = ExperienceLog.objects.filter(
                    user=request.user,
                    type='article_read',
                    created_at__date=today
                ).count()
                
                if today_count < settings.EXP_CONFIG['DAILY_ARTICLE_LIMIT']:
                    request.user.add_experience(settings.EXP_CONFIG['ARTICLE_READ'])
                    
                    ExperienceLog.objects.create(
                        user=request.user,
                        type='article_read',
                        amount=settings.EXP_CONFIG['ARTICLE_READ'],
                        description=f'기사 읽기: {article.title[:50]}',
                        metadata={'article_id': article.id}
                    )
        
        serializer = ArticleDetailSerializer(article, context={'request': request})
        return Response(serializer.data)


class NewsSearchView(generics.ListAPIView):
    """뉴스 검색"""
    serializer_class = ArticleListSerializer
    permission_classes = [AllowAny]
    
    def get_queryset(self):
        query = self.request.query_params.get('q', '')
        category = self.request.query_params.get('category')
        
        queryset = Article.objects.select_related('category')
        
        if query:
            queryset = queryset.filter(
                Q(title__icontains=query) | Q(content__icontains=query)
            )
        
        if category:
            queryset = queryset.filter(category__name=category)
        
        return queryset.order_by('-published_at')[:50]




class CategoryListView(APIView):
    """카테고리 목록"""
    permission_classes = [AllowAny]
    
    def get(self, request):
        categories = Category.objects.all()
        data = [
            {
                'id': cat.id,
                'name': cat.name,
                'description': cat.description if hasattr(cat, 'description') else ''
            }
            for cat in categories
        ]
        return Response(data)
    

# news/views.py - RecommendedNewsView 수정
class RecommendedNewsView(APIView):
    """
    추천 뉴스
    - 오늘 기사만 추천
    - 로그인: 관심 카테고리 우선
    """
    permission_classes = [AllowAny]

    def get(self, request):
        user = request.user
        categories = Category.objects.all()
        today = timezone.localdate()

        def today_articles(cat, limit):
            return Article.objects.filter(
                category=cat,
                created_at__date=today
            ).order_by('-published_at')[:limit]

        # 로그인 유저
        if user.is_authenticated:
            interest_ids = user.interests.values_list('category_id', flat=True)

            interest_result = {
                cat.name: ArticleListSerializer(
                    today_articles(cat, 5), 
                    many=True,
                    context={'request': request}
                ).data
                for cat in categories.filter(id__in=interest_ids)
            }

            other_result = {
                cat.name: ArticleListSerializer(
                    today_articles(cat, 2), 
                    many=True,
                    context={'request': request}
                ).data
                for cat in categories.exclude(id__in=interest_ids)
            }

            return Response({
                "interests": interest_result,
                "others": other_result
            })

        # 비로그인 유저
        public_result = {}
        for cat in categories:
            article = today_articles(cat, 1).first()
            if article:
                public_result[cat.name] = [
                    ArticleListSerializer(
                        article,
                        context={'request': request}
                    ).data
                ]

        return Response(public_result)

# ============================================
# 스크랩
# ============================================

class ScrapView(APIView):
    """스크랩 추가/삭제"""
    permission_classes = [IsAuthenticated]
    
    def post(self, request, pk):
        try:
            article = Article.objects.get(pk=pk)
        except Article.DoesNotExist:
            return Response({'error': '기사를 찾을 수 없습니다'}, status=404)
        
        user_article, created = UserArticle.objects.get_or_create(
            user=request.user, article=article
        )
        
        if user_article.is_scraped:
            return Response({'error': '이미 스크랩한 기사입니다'}, status=400)
        
        # 현재 스크랩 개수 체크
        scrap_count = UserArticle.objects.filter(
            user=request.user,
            is_scraped=True
        ).count()

        if scrap_count >= settings.MAX_SCRAPS_PER_USER:
            return Response(
                {'message': '스크랩이 가득 찼어요!'},
                status=400
            )
        
        
        user_article.is_scraped = True
        user_article.scraped_at = timezone.now()
        user_article.save()
        
        return Response({'status': 'success', 'message': '스크랩에 추가되었습니다'})
    
    def delete(self, request, pk):
        try:
            user_article = UserArticle.objects.get(
                user=request.user, article_id=pk, is_scraped=True
            )
        except UserArticle.DoesNotExist:
            return Response({'error': '스크랩한 기사가 아닙니다'}, status=404)
        
        user_article.is_scraped = False
        user_article.scraped_at = None
        user_article.save()
        
        return Response({'status': 'success', 'message': '스크랩이 취소되었습니다'})


class ScrapListView(generics.ListAPIView):
    """내 스크랩 목록"""
    serializer_class = ArticleListSerializer
    permission_classes = [IsAuthenticated]
    pagination_class = None
    
    def get_queryset(self):
        user_articles = UserArticle.objects.filter(
            user=self.request.user, is_scraped=True
        ).select_related('article', 'article__category').order_by('-scraped_at')
        
        return [ua.article for ua in user_articles]


# ============================================
# 키워드
# ============================================

class KeywordView(APIView):
    """키워드 설명 (AI)"""
    permission_classes = [AllowAny]

    def get(self, request, article_id, keyword):
        try:
            article = Article.objects.get(pk=article_id)
        except Article.DoesNotExist:
            return Response({'error': '기사를 찾을 수 없습니다'}, status=404)

        keywords = article.keywords or []
        keyword_words = [k.get('word') for k in keywords]
        
        if keyword not in keyword_words:
            return Response({'error': '해당 키워드가 기사에 없습니다'}, status=404)

        prompt = f"""
아래 기사를 참고하여 키워드 '{keyword}'를 초등학생도 이해할 수 있게 설명해줘.

기사: {article.content[:800]}

JSON 형식:
{{"definition": "", "example": ""}}
"""

        try:
            ai_res = client.chat.completions.create(
                model="gpt-4o-mini",
                messages=[{"role": "user", "content": prompt}],
                temperature=0.2,
            )
            output = ai_res.choices[0].message.content.strip()
            output = output.replace("```json", "").replace("```", "").strip()
            parsed = json.loads(output)

            return Response({
                "keyword": keyword,
                "definition": parsed.get("definition", ""),
                "example": parsed.get("example", "")
            })
        except Exception as e:
            return Response({"error": "설명 생성 실패"}, status=500)

# ============================================
# 헬퍼 함수 (batch_generator에서 사용)
# ============================================

def convert_mobile_to_pc(url):
    """모바일 URL → PC URL 변환"""
    try:
        if "m." in url and "naver.com/article" in url:
            parts = url.split("/")
            oid = parts[-2]
            aid = parts[-1]
            return f"https://entertain.naver.com/read?oid={oid}&aid={aid}"
    except:
        pass
    return url


def extract_naver_article(url):
    """네이버 뉴스 본문 크롤링"""
    res = requests.get(url, headers={"User-Agent": "Mozilla/5.0"}, timeout=7)
    soup = BeautifulSoup(res.text, "html.parser")
    
    naver_selectors = [
        "#dic_area",
        ".newsct_article",
        "#articeBody",
        ".article_body",
        "#articleBodyContents",
    ]
    
    for sel in naver_selectors:
        area = soup.select_one(sel)
        if area:
            return area.get_text(" ", strip=True)
    
    return ""

# ============================================
# 개발/테스트 (배포 시 제거)
# ============================================

if settings.DEBUG:
    from .tasks import generate_news_batch_task
    
    class NewsGenerateBatchView(APIView):
        """배치 뉴스 생성 (Celery)"""
        permission_classes = [AllowAny]

        def get(self, request):
            task = generate_news_batch_task.delay()
            return Response({
                "message": "배치 작업 실행 중",
                "task_id": task.id
            })


@api_view(["GET"])
@permission_classes([IsAuthenticated])
def article_followups(request, pk):
    article = get_object_or_404(Article, pk=pk)
    followups = get_followup_articles(article, limit=3)
    serializer = ArticleListSerializer(followups, many=True)
    return Response(serializer.data)

from news.services.discovery import get_random_discovery_articles


@api_view(["GET"])
@permission_classes([IsAuthenticated])
def discovery_random_articles(request):
    user_interests = request.user.interests.values_list('category__name', flat=True)
    excluded_categories = list(user_interests)
    
    # 관심분야 제외한 랜덤 기사
    articles = get_random_discovery_articles(
        excluded_categories,
        limit=5
    )

    serializer = ArticleListSerializer(articles, many=True)
    return Response(serializer.data)
