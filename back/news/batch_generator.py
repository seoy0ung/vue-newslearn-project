# news/batch_generator.py

import requests
import json
import html
import re
from bs4 import BeautifulSoup
from datetime import timedelta
from email.utils import parsedate_to_datetime

from django.utils import timezone
from django.conf import settings
from openai import OpenAI

from .models import Article, Category
from quiz.utils import create_quiz_for_article



# 기본 설정

client = OpenAI(api_key=settings.OPENAI_API_KEY)
HEADERS = {"User-Agent": "Mozilla/5.0"}

DAILY_LIMIT = 5
MAX_LOOKBACK_DAYS = 3



# 카테고리 / 쿼리

CATEGORIES = {
    "IT/테크": "IT 기술 AI 테크",
    "경제/비즈니스": "경제 비즈니스 산업 기업",
    "정치/사회": "정치 사회 이슈",
    "과학/환경": "과학 환경 기후 연구",
    "국제/세계": "국제 세계 해외",
    "문화/라이프": "문화 라이프스타일 트렌드",
}

CATEGORY_SUB_QUERIES = {
    "IT/테크": ["AI", "반도체", "보안", "클라우드", "로봇", "빅테크"],
    "경제/비즈니스": ["금리", "환율", "증시", "기업 실적", "투자", "M&A"],
    "정치/사회": ["정부", "국회", "선거", "법원", "사회 이슈"],
    "과학/환경": ["기후 변화", "환경 오염", "우주", "바이오", "연구 성과"],
    "국제/세계": ["미국", "중국", "유럽", "중동", "외교"],
    "문화/라이프": ["여행", "건강", "음식", "라이프스타일", "트렌드"],
}

SPORTS_QUERY = "축구 경기 부상 이적 감독 인터뷰"
ENT_QUERY = "연예 배우 가수 아이돌 드라마 영화"



# 공통 유틸

def clean_text(text: str) -> str:
    if not text:
        return ""
    return BeautifulSoup(html.unescape(text), "html.parser").get_text(" ", strip=True)


def extract_og_image(url: str) -> str:
    try:
        res = requests.get(url, headers=HEADERS, timeout=5)
        soup = BeautifulSoup(res.text, "html.parser")
        og = soup.select_one("meta[property='og:image']")
        return og.get("content", "") if og else ""
    except Exception:
        return ""


def extract_naver_image(pc_url: str) -> str:
    try:
        res = requests.get(pc_url, headers=HEADERS, timeout=5)
        soup = BeautifulSoup(res.text, "html.parser")
        img = soup.select_one("#newsct_article img")
        return img.get("data-src") or img.get("src") if img else ""
    except Exception:
        return ""


# ==================================================
# OpenAI 요약
# ==================================================
def summarize_article(content):
    prompt = f"""
아래 뉴스 기사를 읽고 JSON 형식으로 요약해줘.

=== 기사 본문 ===
{content}

JSON 구조:
{{
    "summary_beginner": "초등학생이 이해할 수 있는 쉬운 요약",
    "summary_intermediate": "중학생 수준의 요약",
    "summary_advanced": "고등학생 이상 수준의 요약",
    "keywords": [
        {{
            "word": "어려운 전문용어나 키워드",
            "meaning": "초등학생도 이해할 수 있는 쉬운 설명",
            "difficulty": "easy/medium/hard"
        }}
    ]
}}

keywords 작성 지침:
- 기사에서 일반인이 이해하기 어려운 전문용어를 3~5개 선별
- meaning은 초등학생도 이해할 수 있게 쉽게 설명
- difficulty는 단어의 난이도
  - easy: 중학생 수준
  - medium: 고등학생 수준
  - hard: 전문용어
- 예시:
  {{
    "word": "시리즈 B",
    "meaning": "벤처기업이 사업을 확장하기 위해 받는 두 번째 단계의 투자",
    "difficulty": "medium"
  }}
"""
    try:
        res = client.chat.completions.create(
            model="gpt-4o",
            messages=[{"role": "user", "content": prompt}],
            temperature=0.2,
        )
        output = res.choices[0].message.content.strip()
        output = output.replace("```json", "").replace("```", "").strip()
        return json.loads(output)
    except Exception as e:
        print("[SUMMARY ERROR]", e)
        return None



#  스포츠 뉴스 (description 기반)

def generate_sports_news():
    category, _ = Category.objects.get_or_create(name="스포츠")
    today = timezone.localdate()

    needed = DAILY_LIMIT - Article.objects.filter(
        category=category, created_at__date=today
    ).count()
    if needed <= 0:
        return []

    res = requests.get(
        "https://openapi.naver.com/v1/search/news.json",
        headers={
            "X-Naver-Client-Id": settings.NAVER_CLIENT_ID,
            "X-Naver-Client-Secret": settings.NAVER_CLIENT_SECRET,
        },
        params={"query": SPORTS_QUERY, "display": 30, "sort": "date"},
        timeout=5,
    ).json()

    ids = []
    for item in res.get("items", []):
        if needed <= 0:
            break

        link = item.get("link", "")
        if not link.startswith("https://m.sports.naver.com"):
            continue

        if Article.objects.filter(url=link).exists():
            continue

        article = Article.objects.create(
            title=clean_text(item["title"]),
            content=clean_text(item.get("description")),
            image_url=extract_og_image(link),
            url=link,
            category=category,
            published_at=timezone.now(),
        )
        ids.append(article.id)
        needed -= 1

    return ids



# 🎤 연예 뉴스 (description 기반)

def generate_ent_news():
    category, _ = Category.objects.get_or_create(name="연예")
    today = timezone.localdate()

    needed = DAILY_LIMIT - Article.objects.filter(
        category=category, created_at__date=today
    ).count()
    if needed <= 0:
        return []

    res = requests.get(
        "https://openapi.naver.com/v1/search/news.json",
        headers={
            "X-Naver-Client-Id": settings.NAVER_CLIENT_ID,
            "X-Naver-Client-Secret": settings.NAVER_CLIENT_SECRET,
        },
        params={"query": ENT_QUERY, "display": 30, "sort": "date"},
        timeout=5,
    ).json()

    ids = []
    for item in res.get("items", []):
        if needed <= 0:
            break

        link = item.get("link", "")
        if not (
            link.startswith("https://entertain.naver.com")
            or link.startswith("https://m.entertain.naver.com")
        ):
            continue

        if Article.objects.filter(url=link).exists():
            continue

        article = Article.objects.create(
            title=clean_text(item["title"]),
            content=clean_text(item.get("description")),
            image_url=extract_og_image(link),
            url=link,
            category=category,
            published_at=timezone.now(),
        )
        ids.append(article.id)
        needed -= 1

    return ids



# 일반 뉴스 

def generate_general_news():
    from .views import extract_naver_article, convert_mobile_to_pc

    ids = []
    today = timezone.localdate()

    for name, base_query in CATEGORIES.items():
        category, _ = Category.objects.get_or_create(name=name)

        needed = DAILY_LIMIT - Article.objects.filter(
            category=category, created_at__date=today
        ).count()
        if needed <= 0:
            continue

        for sub in CATEGORY_SUB_QUERIES.get(name, []):
            if needed <= 0:
                break

            query = f"{base_query} {sub}"

            res = requests.get(
                "https://openapi.naver.com/v1/search/news.json",
                headers={
                    "X-Naver-Client-Id": settings.NAVER_CLIENT_ID,
                    "X-Naver-Client-Secret": settings.NAVER_CLIENT_SECRET,
                },
                params={"query": query, "display": 100, "sort": "date"},
                timeout=5,
            ).json()

            for item in res.get("items", []):
                if needed <= 0:
                    break

                pub_date = parsedate_to_datetime(item.get("pubDate"))
                if pub_date < timezone.now() - timedelta(days=MAX_LOOKBACK_DAYS):
                    continue

                pc_url = convert_mobile_to_pc(item.get("link")).split("?")[0]
                if Article.objects.filter(url=pc_url).exists():
                    continue

                content = extract_naver_article(pc_url)
                if not content or len(content) < 80:
                    continue

                parsed = summarize_article(content)
                if not parsed:
                    continue

                article = Article.objects.create(
                    title=clean_text(item["title"]),
                    content=content,
                    summary_easy=parsed["summary_beginner"],
                    summary_medium=parsed["summary_intermediate"],
                    summary_hard=parsed["summary_advanced"],
                    keywords=parsed["keywords"],
                    image_url=extract_naver_image(pc_url),
                    url=pc_url,
                    category=category,
                    published_at=pub_date,
                )

                #  퀴즈 생성 
                if parsed.get("summary_beginner"):
                    try:
                        create_quiz_for_article(article, num_questions=3)
                    except Exception as e:
                        print("퀴즈 생성 실패:", e)

                ids.append(article.id)
                needed -= 1
                break  # 서브쿼리당 1개

    return ids



#  배치 엔트리

def generate_news_batch():
    ids = []
    ids += generate_sports_news()
    ids += generate_ent_news()
    ids += generate_general_news()
    return ids

