from collections import Counter
from django.utils import timezone
from django.db.models import Q

from news.models import Article

# =========================================================
# 1️⃣ (소량 수동) 항상 의미가 약한 공통 키워드
# =========================================================
MANUAL_EXCLUDE = {
    # 범용/추상
    "경제", "시장", "산업", "기업", "사회", "기술", "이슈",
    "발표", "확대", "강화", "관련", "문제", "계획", "전망",
    "이번", "이후", "뉴스", "기사",

    # 네 카테고리에서 자주 겹치는 단어
    "비즈니스", "정치", "환경", "세계", "해외",
    "라이프", "트렌드", "문화",
}

# =========================================================
# 2️⃣ (자동) 규칙 기반 필터
# =========================================================
def rule_based_filter(words):
    """
    형태만 보고 의미 없는 키워드 제거
    """
    result = []

    for w in words:
        if not w:
            continue

        w = w.strip()

        # 너무 짧은 단어
        if len(w) < 2:
            continue

        # 숫자/날짜 포함
        if any(ch.isdigit() for ch in w):
            continue

        # 의미 약한 접미사
        if w.endswith(("적", "화", "성", "관련", "문제", "등")):
            continue

        result.append(w)

    return result


# =========================================================
# 3️⃣ (자동) 빈도 기반 필터
# =========================================================
def get_common_keywords(days=7, threshold=10):
    """
    최근 N일 동안 너무 많이 등장한 키워드는 자동 제외
    """
    since = timezone.now() - timezone.timedelta(days=days)
    qs = Article.objects.filter(published_at__gte=since)

    counter = Counter()

    for article in qs:
        for k in article.keywords or []:
            word = k.get("word")
            if word:
                counter[word] += 1

    # threshold 이상 등장한 키워드는 의미 약하다고 판단
    return {
        word for word, cnt in counter.items()
        if cnt >= threshold
    }


# =========================================================
# 4️⃣ 혼합 방식 키워드 정제
# =========================================================
def refine_keywords(raw_keywords):
    """
    혼합 방식 키워드 필터링
    (규칙 기반 → 빈도 기반 → 수동 제외)
    """
    # 원본 키워드 word만 추출
    words = [
        k.get("word")
        for k in (raw_keywords or [])
        if k.get("word")
    ]

    # 1️⃣ 규칙 기반
    words = rule_based_filter(words)

    # 2️⃣ 빈도 기반
    common = get_common_keywords(days=7, threshold=10)
    words = [w for w in words if w not in common]

    # 3️⃣ 수동 제외
    words = [w for w in words if w not in MANUAL_EXCLUDE]

    # 중복 제거 (순서 유지)
    seen = set()
    refined = []
    for w in words:
        if w not in seen:
            seen.add(w)
            refined.append(w)

    return refined


# =========================================================
# 5️⃣ 후속 기사 추천 (카테고리 우선)
# =========================================================
def get_followup_articles(article, limit=3):
    """
    후속 기사 추천 로직

    1️⃣ 같은 카테고리 + 키워드
    2️⃣ 다른 카테고리 + 키워드
    3️⃣ fallback: 같은 카테고리 최신 기사
    """

    if not article:
        return []

    base_qs = Article.objects.exclude(id=article.id)

    # ==============================
    # 키워드 기반 추천
    # ==============================
    keywords = refine_keywords(article.keywords)
    results = []

    if keywords:
        q = Q()
        for word in keywords:
            q |= Q(keywords__icontains=word)

        # 1️⃣ 같은 카테고리
        same_cat = base_qs.filter(
            category=article.category
        ).filter(q)

        if article.published_at:
            same_cat = same_cat.filter(
                published_at__gte=article.published_at
            )

        same_cat = list(same_cat.order_by("-published_at"))

        results.extend(same_cat[:limit])

        # 2️⃣ 부족하면 다른 카테고리
        if len(results) < limit:
            remain = limit - len(results)
            other_cat = base_qs.exclude(
                category=article.category
            ).filter(q)

            if article.published_at:
                other_cat = other_cat.filter(
                    published_at__gte=article.published_at
                )

            other_cat = list(other_cat.order_by("-published_at")[:remain])
            results.extend(other_cat)

    # ==============================
    # 3️⃣ fallback: 같은 카테고리 최신 기사
    # ==============================
    if not results:
        fallback = Article.objects.filter(
            category=article.category
        ).exclude(id=article.id).order_by("-published_at")[:limit]

        return list(fallback)

    return results[:limit]

# =========================================================
# 6️⃣ 선행 기사 찾기 (역방향)
# =========================================================
def get_previous_article(article):
    """
    이 기사가 어떤 기사의 후속인지 찾기
    
    Returns:
        Article 객체 또는 None
    """
    if not article:
        return None
    
    # 키워드 정제
    keywords = refine_keywords(article.keywords)
    
    if len(keywords) < 2:
        return None
    
    # 7일 이내, 같은 카테고리의 이전 기사
    week_ago = article.published_at - timezone.timedelta(days=7)
    
    previous_articles = Article.objects.filter(
        category=article.category,
        published_at__gte=week_ago,
        published_at__lt=article.published_at
    ).exclude(id=article.id).order_by('-published_at')
    
    # 공통 키워드 2개 이상인 가장 최근 기사 찾기
    for prev in previous_articles:
        if not prev.keywords:
            continue
        
        prev_keywords = set(refine_keywords(prev.keywords))
        current_keywords = set(keywords)
        
        # 공통 키워드
        common = current_keywords & prev_keywords
        
        if len(common) >= 2:
            return prev  # 첫 번째 매칭 기사 반환
    
    return None