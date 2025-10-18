@echo off
REM Script để khởi động Celery workers trên Windows

REM Khởi động Redis (nếu chưa chạy)
REM redis-server --service-start

REM Khởi động Celery worker
celery -A celery_app worker --loglevel=info --concurrency=4 --pool=threads

REM Khởi động Flower (monitoring UI) - optional
REM start cmd /k "celery -A celery_app flower --port=5555"

