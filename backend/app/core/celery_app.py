from celery import Celery
from celery.schedules import crontab

from app.core.config import get_settings

settings = get_settings()

celery_app = Celery(
    "atira",
    broker=settings.CELERY_BROKER_URL,
    backend=settings.CELERY_RESULT_BACKEND,
)

celery_app.conf.update(
    task_serializer="json",
    accept_content=["json"],
    result_serializer="json",
    timezone="UTC",
    enable_utc=True,
    task_acks_late=True,
    task_reject_on_worker_lost=True,
    task_default_retry_delay=60,
    task_max_retries=3,
    worker_prefetch_multiplier=1,
    task_track_started=True,
)

# ── Autodiscovery ──
celery_app.autodiscover_tasks(["app.tasks"])

# ── Beat Schedule ──
celery_app.conf.beat_schedule = {
    "collect-nvd-every-2h": {
        "task": "app.tasks.collection_tasks.collect_nvd",
        "schedule": crontab(minute=0, hour="*/2"),
        "options": {"queue": "collectors"},
    },
    "collect-nhtsa-daily": {
        "task": "app.tasks.collection_tasks.collect_nhtsa",
        "schedule": crontab(minute=0, hour=6),
        "options": {"queue": "collectors"},
    },
    "collect-github-ghsa-every-4h": {
        "task": "app.tasks.collection_tasks.collect_github_ghsa",
        "schedule": crontab(minute=0, hour="*/4"),
        "options": {"queue": "collectors"},
    },
    "collect-exploitdb-every-6h": {
        "task": "app.tasks.collection_tasks.collect_exploitdb",
        "schedule": crontab(minute=0, hour="*/6"),
        "options": {"queue": "collectors"},
    },
    "collect-cisa-kev-daily": {
        "task": "app.tasks.collection_tasks.collect_cisa_kev",
        "schedule": crontab(minute=0, hour=7),
        "options": {"queue": "collectors"},
    },
    "enrich-new-threats-hourly": {
        "task": "app.tasks.enrichment_tasks.enrich_new_threats",
        "schedule": crontab(minute=30),
        "options": {"queue": "enrichment"},
    },
}
