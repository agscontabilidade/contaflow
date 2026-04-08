from celery import Celery
import os

REDIS_URL = os.getenv("REDIS_URL", "redis://localhost:6379/0")

celery_app = Celery(
    "contaflow",
    broker=REDIS_URL,
    backend=REDIS_URL.replace("/0", "/1"),
    include=[
        "workers.robot_runner",
        "workers.recorder",
        "workers.ai_codegen",
        "workers.scheduler",
    ],
)

celery_app.conf.update(
    task_serializer="json",
    accept_content=["json"],
    result_serializer="json",
    timezone="America/Sao_Paulo",
    enable_utc=True,
    task_acks_late=True,
    task_reject_on_worker_lost=True,
    worker_prefetch_multiplier=1,
    task_routes={
        "workers.robot_runner.*": {"queue": "robots"},
        "workers.recorder.*": {"queue": "recorder"},
        "workers.ai_codegen.*": {"queue": "codegen"},
    },
)


# Atalho para importar de outros módulos
from workers.robot_runner import execute_robot  # noqa
