from app.workers.celery_app import celery_app
from app.services import cleanup

@celery_app.task(name="app.workers.tasks.task_cleanup")
def task_cleanup():
    cleanup.cleanup_old()
