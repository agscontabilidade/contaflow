from fastapi import APIRouter, HTTPException
from pydantic import BaseModel
from typing import Optional
from core.supabase import get_supabase

router = APIRouter()


class RecordingSession(BaseModel):
    robot_id: Optional[str] = None
    target_url: str
    robot_name: str = "Novo Robô"


class RecordingActions(BaseModel):
    session_id: str
    actions: list  # Lista de ações capturadas pelo Playwright codegen
    screenshots: list = []


@router.post("/start")
async def start_recording(session: RecordingSession):
    """Inicia uma sessão de gravação — lança browser Playwright em modo codegen."""
    sb = get_supabase()
    result = sb.table("recording_sessions").insert({
        "target_url": session.target_url,
        "robot_name": session.robot_name,
        "robot_id": session.robot_id,
        "status": "recording",
    }).execute()
    session_id = result.data[0]["id"]

    # Lança o worker que abre o browser
    from workers.recorder import launch_recording_browser
    launch_recording_browser.delay(session_id, session.target_url)

    return {"session_id": session_id, "status": "recording"}


@router.post("/stop/{session_id}")
async def stop_recording(session_id: str):
    """Para a gravação e inicia geração de código com IA."""
    sb = get_supabase()
    sb.table("recording_sessions").update({"status": "processing"}).eq("id", session_id).execute()

    from workers.ai_codegen import generate_robot_code
    task = generate_robot_code.delay(session_id)
    return {"status": "processing", "task_id": task.id}


@router.get("/{session_id}/result")
async def get_recording_result(session_id: str):
    """Retorna o código gerado pela IA após processamento."""
    sb = get_supabase()
    result = sb.table("recording_sessions").select("*").eq("id", session_id).single().execute()
    if not result.data:
        raise HTTPException(status_code=404, detail="Sessão não encontrada")
    return result.data
