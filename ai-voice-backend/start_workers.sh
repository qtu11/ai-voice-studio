#!/bin/bash
# Script để khởi động Celery workers

# Khởi động Redis (nếu chưa chạy)
redis-server --daemonize yes

# Khởi động Celery worker
celery -A celery_app worker --loglevel=info --concurrency=4 --pool=threads

# Khởi động Flower (monitoring UI) - optional
# celery -A celery_app flower --port=5555

