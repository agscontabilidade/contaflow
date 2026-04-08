from fastapi import APIRouter, HTTPException, Depends
from typing import List
from api.models.robot import RobotCreate, RobotUpdate, RobotResponse
from core.supabase import get_supabase

router = APIRouter()


@router.get("/", response_model=List[dict])
async def list_robots():
    sb = get_supabase()
    result = sb.table("robots").select("*").order("created_at", desc=True).execute()
    return result.data


@router.post("/", response_model=dict, status_code=201)
async def create_robot(robot: RobotCreate):
    sb = get_supabase()
    data = robot.model_dump()
    result = sb.table("robots").insert(data).execute()
    if not result.data:
        raise HTTPException(status_code=400, detail="Erro ao criar robô")
    return result.data[0]


@router.get("/{robot_id}", response_model=dict)
async def get_robot(robot_id: str):
    sb = get_supabase()
    result = sb.table("robots").select("*").eq("id", robot_id).single().execute()
    if not result.data:
        raise HTTPException(status_code=404, detail="Robô não encontrado")
    return result.data


@router.patch("/{robot_id}", response_model=dict)
async def update_robot(robot_id: str, robot: RobotUpdate):
    sb = get_supabase()
    data = {k: v for k, v in robot.model_dump().items() if v is not None}
    result = sb.table("robots").update(data).eq("id", robot_id).execute()
    if not result.data:
        raise HTTPException(status_code=404, detail="Robô não encontrado")
    return result.data[0]


@router.delete("/{robot_id}", status_code=204)
async def delete_robot(robot_id: str):
    sb = get_supabase()
    sb.table("robots").delete().eq("id", robot_id).execute()


@router.post("/{robot_id}/run")
async def run_robot_now(robot_id: str, params: dict = {}):
    from workers.celery_app import execute_robot
    task = execute_robot.delay(robot_id, params)
    return {"task_id": task.id, "status": "queued"}
