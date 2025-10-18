"""
Celery configuration for background TTS processing.
"""
from celery import Celery
import os

# Redis làm message broker
redis_url = os.getenv("REDIS_URL", "redis://localhost:6379/0")

celery_app = Celery(
    "ai_voice_studio",
    broker=redis_url,
    backend=redis_url,
)

# Cấu hình Celery
celery_app.conf.update(
    task_serializer="json",
    accept_content=["json"],
    result_serializer="json",
    timezone="UTC",
    enable_utc=True,
    task_track_started=True,
    task_time_limit=3600,  # 1 giờ timeout
    task_soft_time_limit=3300,  # 55 phút soft timeout
    worker_prefetch_multiplier=1,  # Đảm bảo fairness
    worker_max_tasks_per_child=10,  # Restart worker sau 10 tasks để tránh memory leak
)

# Auto-discover tasks
celery_app.autodiscover_tasks(["app.tasks"])

