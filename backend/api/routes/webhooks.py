from fastapi import APIRouter, HTTPException, Request
from pydantic import BaseModel
from core.supabase import get_supabase

router = APIRouter()


class WebhookCreate(BaseModel):
    robot_id: str
    name: str
    description: str = ""


@router.get("/")
async def list_webhooks():
    sb = get_supabase()
    return sb.table("webhooks").select("*, robots(name)").execute().data


@router.post("/", status_code=201)
async def create_webhook(webhook: WebhookCreate):
    import secrets
    sb = get_supabase()
    token = secrets.token_urlsafe(32)
    data = {**webhook.model_dump(), "token": token}
    result = sb.table("webhooks").insert(data).execute()
    return result.data[0]


@router.post("/receive/{token}")
async def receive_webhook(token: str, request: Request):
    """Endpoint público que plataformas externas chamam para disparar robôs."""
    sb = get_supabase()
    webhook = sb.table("webhooks").select("*, robots(id, status)").eq("token", token).eq("is_active", True).single().execute()
    if not webhook.data:
        raise HTTPException(status_code=404, detail="Webhook não encontrado ou inativo")

    payload = await request.json()
    robot_id = webhook.data["robot_id"]

    # Registra o evento recebido
    sb.table("webhook_events").insert({
        "webhook_id": webhook.data["id"],
        "robot_id": robot_id,
        "payload": payload,
    }).execute()

    # Dispara o robô com o payload como parâmetros
    from workers.celery_app import execute_robot
    task = execute_robot.delay(robot_id, payload)
    return {"status": "accepted", "task_id": task.id}
