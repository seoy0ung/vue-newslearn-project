from celery import shared_task
from .batch_generator import generate_news_batch

@shared_task
def generate_news_batch_task():
    return generate_news_batch()
