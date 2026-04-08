from fastapi import APIRouter, Query
from typing import Optional
from core.supabase import get_supabase

router = APIRouter()


@router.get("/")
async def list_executions(
    robot_id: Optional[str] = None,
    status: Optional[str] = None,
    limit: int = Query(50, le=200),
):
    sb = get_supabase()
    query = sb.table("executions").select("*, robots(name, avatar)").order("started_at", desc=True).limit(limit)
    if robot_id:
        query = query.eq("robot_id", robot_id)
    if status:
        query = query.eq("status", status)
    return query.execute().data


@router.get("/{execution_id}")
async def get_execution(execution_id: str):
    sb = get_supabase()
    return sb.table("executions").select("*").eq("id", execution_id).single().execute().data


@router.get("/{execution_id}/logs")
async def get_execution_logs(execution_id: str):
    sb = get_supabase()
    return sb.table("execution_logs").select("*").eq("execution_id", execution_id).order("timestamp").execute().data


@router.get("/{execution_id}/screenshots")
async def get_execution_screenshots(execution_id: str):
    sb = get_supabase()
    return sb.table("execution_screenshots").select("*").eq("execution_id", execution_id).order("taken_at").execute().data
