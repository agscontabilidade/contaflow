import asyncio
import traceback
from datetime import datetime
from celery import shared_task
from core.supabase import get_supabase
import structlog

logger = structlog.get_logger()


@shared_task(
    bind=True,
    max_retries=3,
    default_retry_delay=60,
    name="workers.robot_runner.execute_robot",
)
def execute_robot(self, robot_id: str, params: dict = {}):
    """Task principal: executa um robô e registra resultado no Supabase."""
    sb = get_supabase()

    # Busca dados do robô
    robot = sb.table("robots").select("*").eq("id", robot_id).single().execute().data
    if not robot:
        raise ValueError(f"Robô {robot_id} não encontrado")

    # Cria registro de execução
    execution = sb.table("executions").insert({
        "robot_id": robot_id,
        "status": "running",
        "params": params,
        "started_at": datetime.utcnow().isoformat(),
        "celery_task_id": self.request.id,
    }).execute().data[0]

    execution_id = execution["id"]

    # Atualiza status do robô
    sb.table("robots").update({"status": "running"}).eq("id", robot_id).execute()

    log = logger.bind(robot_id=robot_id, execution_id=execution_id)
    log.info("execucao_iniciada", robot_name=robot["name"])

    try:
        # Executa o script do robô
        result = asyncio.run(_run_robot_script(robot, execution_id, params, sb))

        # Sucesso
        sb.table("executions").update({
            "status": "success",
            "finished_at": datetime.utcnow().isoformat(),
            "result": result,
        }).eq("id", execution_id).execute()

        sb.table("robots").update({"status": "idle"}).eq("id", robot_id).execute()
        log.info("execucao_concluida", status="success")
        return {"status": "success", "execution_id": execution_id}

    except Exception as exc:
        error_msg = str(exc)
        tb = traceback.format_exc()
        log.error("execucao_falhou", error=error_msg)

        sb.table("executions").update({
            "status": "error",
            "finished_at": datetime.utcnow().isoformat(),
            "error_message": error_msg,
            "error_traceback": tb,
        }).eq("id", execution_id).execute()

        sb.table("robots").update({"status": "error"}).eq("id", robot_id).execute()

        # Retry automático para erros de sistema (não de negócio)
        if self.request.retries < self.max_retries:
            raise self.retry(exc=exc, countdown=60 * (2 ** self.request.retries))

        return {"status": "error", "execution_id": execution_id, "error": error_msg}


async def _run_robot_script(robot: dict, execution_id: str, params: dict, sb):
    """Executa o script Python do robô com Playwright."""
    from playwright.async_api import async_playwright

    script = robot.get("script")
    if not script:
        raise ValueError("Robô não possui script configurado")

    screenshots_taken = []

    async def log_step(step: str, status: str = "info", data: dict = {}):
        sb.table("execution_logs").insert({
            "execution_id": execution_id,
            "step": step,
            "status": status,
            "data": data,
            "timestamp": datetime.utcnow().isoformat(),
        }).execute()

    async with async_playwright() as p:
        browser = await p.chromium.launch(headless=True)
        context = await browser.new_context(viewport={"width": 1366, "height": 768})
        page = await context.new_page()

        # Injeta variáveis disponíveis para o script
        exec_globals = {
            "page": page,
            "context": context,
            "params": params,
            "log_step": log_step,
            "execution_id": execution_id,
        }

        await log_step("script_iniciado", "info")

        # Executa o script gerado
        exec(compile(script, "<robot_script>", "exec"), exec_globals)

        if "run" in exec_globals:
            result = await exec_globals["run"]()
        else:
            result = {"status": "completed"}

        await browser.close()
        return result
