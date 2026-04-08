from celery import shared_task
from celery.schedules import crontab
from core.supabase import get_supabase


def register_schedule(schedule: dict):
    """Registra um agendamento no Celery Beat via Redis (redbeat)."""
    from workers.celery_app import celery_app
    from redbeat import RedBeatSchedulerEntry

    cron = schedule["cron_expression"].split()
    # cron: minute hour day month day_of_week
    entry = RedBeatSchedulerEntry(
        name=f"schedule:{schedule['id']}",
        task="workers.robot_runner.execute_robot",
        schedule=crontab(
            minute=cron[0],
            hour=cron[1],
            day_of_month=cron[2],
            month_of_year=cron[3],
            day_of_week=cron[4],
        ),
        args=[schedule["robot_id"], schedule.get("params", {})],
        app=celery_app,
    )
    entry.save()


def unregister_schedule(schedule_id: str):
    from workers.celery_app import celery_app
    from redbeat import RedBeatSchedulerEntry
    try:
        entry = RedBeatSchedulerEntry.from_key(f"redbeat:schedule:{schedule_id}", app=celery_app)
        entry.delete()
    except Exception:
        pass


@shared_task(name="workers.scheduler.sync_schedules")
def sync_schedules():
    """Sincroniza todos os agendamentos ativos do banco com o Celery Beat."""
    sb = get_supabase()
    schedules = sb.table("schedules").select("*").eq("is_active", True).execute().data
    for schedule in schedules:
        register_schedule(schedule)
