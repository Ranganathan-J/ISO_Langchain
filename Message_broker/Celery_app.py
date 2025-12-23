from celery import Celery
from celery.schedules import crontab


celery_app = Celery(
    "compliance_tasks",
    broker="redis://localhost:6379/0",
    backend="redis://localhost:6379/0"
)

celery_app.conf.update(
    task_serializer="json",
    accept_content=["json"],
    result_serializer="json",
    timezone="Asia/Kolkata",
    enable_utc=False,
)



celery_app.conf.beat_schedule = {
    "daily-expiry-check": {
        "task": "tasks.validate_and_update_compliances",
        "schedule": crontab(hour=9, minute=0),
    },
}