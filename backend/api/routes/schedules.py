from fastapi import APIRouter, HTTPException
from pydantic import BaseModel
from typing import Optional
from core.supabase import get_supabase

router = APIRouter()


class ScheduleCreate(BaseModel):
    robot_id: str
    name: str
    cron_expression: str  # ex: "0 8 * * 1-5" (seg-sex às 8h)
    params: dict = {}
    is_active: bool = True
    description: Optional[str] = None


@router.get("/")
async def list_schedules():
    sb = get_supabase()
    return sb.table("schedules").select("*, robots(name, avatar, status)").order("created_at", desc=True).execute().data


@router.post("/", status_code=201)
async def create_schedule(schedule: ScheduleCreate):
    sb = get_supabase()
    result = sb.table("schedules").insert(schedule.model_dump()).execute()
    if not result.data:
        raise HTTPException(status_code=400, detail="Erro ao criar agendamento")
    # Registra no Celery Beat
    from workers.scheduler import register_schedule
    register_schedule(result.data[0])
    return result.data[0]


@router.patch("/{schedule_id}/toggle")
async def toggle_schedule(schedule_id: str):
    sb = get_supabase()
    current = sb.table("schedules").select("is_active").eq("id", schedule_id).single().execute()
    new_state = not current.data["is_active"]
    sb.table("schedules").update({"is_active": new_state}).eq("id", schedule_id).execute()
    return {"is_active": new_state}


@router.delete("/{schedule_id}", status_code=204)
async def delete_schedule(schedule_id: str):
    sb = get_supabase()
    sb.table("schedules").delete().eq("id", schedule_id).execute()
