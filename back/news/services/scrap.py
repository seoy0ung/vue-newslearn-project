# news/services/scrap.py
from django.utils import timezone
from django.conf import settings
from news.models import UserArticle

def scrap_article(user, article):
    count = UserArticle.objects.filter(
        user=user,
        is_scraped=True
    ).count()

    if count >= settings.MAX_SCRAPS_PER_USER:
        return False, "SCRAP_LIMIT_EXCEEDED"

    ua, created = UserArticle.objects.get_or_create(
        user=user,
        article=article
    )

    if ua.is_scraped:
        return False, "ALREADY_SCRAPED"

    ua.is_scraped = True
    ua.scraped_at = timezone.now()
    ua.save(update_fields=["is_scraped", "scraped_at"])

    return True, "SCRAP_CREATED"
