from celery import Celery
import os

celery_app = Celery(
    "signer",
    broker=os.getenv("CELERY_BROKER_URL", "redis://redis:6379/0"),
    backend=os.getenv("CELERY_RESULT_BACKEND", "redis://redis:6379/0"),
)

celery_app.conf.update(
    task_serializer="json",
    result_serializer="json",
    accept_content=["json"],
    timezone="UTC",
    enable_utc=True,
)

# Beat schedule (daily cleanup)
celery_app.conf.beat_schedule = {
    "cleanup-daily": {
        "task": "app.workers.tasks.task_cleanup",
        "schedule": 24 * 60 * 60,  # seconds
        "options": {"expires": 60},
    }
}
