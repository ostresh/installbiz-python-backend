from celery import Celery

from src.config import settings


celery_app = Celery(
    "file_downloader",
    broker=settings.CELERY_BROKER_URL,
    backend=settings.CELERY_RESULT_BACKEND,
    include=["src.tasks.download"]
)


celery_app.conf.update(
    task_track_started=True,
    task_time_limit=3600,
    task_soft_time_limit=3500,
    worker_prefetch_multiplier=1,
)