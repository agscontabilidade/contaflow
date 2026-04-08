from celery import shared_task
from core.supabase import get_supabase
import asyncio


@shared_task(name="workers.recorder.launch_recording_browser")
def launch_recording_browser(session_id: str, target_url: str):
    """Lança browser Playwright com captura de ações para gravação de robô."""
    asyncio.run(_record(session_id, target_url))


async def _record(session_id: str, target_url: str):
    from playwright.async_api import async_playwright
    sb = get_supabase()
    recorded_actions = []

    async with async_playwright() as p:
        browser = await p.chromium.launch(headless=False)  # Visível para o gestor
        context = await browser.new_context(viewport={"width": 1366, "height": 768})
        page = await context.new_page()

        # Injeta listener JavaScript para capturar ações
        await page.add_init_script("""
            window.__contaflow_actions = [];
            window.__contaflow_recording = true;

            document.addEventListener('click', (e) => {
                if (!window.__contaflow_recording) return;
                const el = e.target;
                window.__contaflow_actions.push({
                    type: 'click',
                    tag: el.tagName,
                    text: el.innerText?.slice(0, 100),
                    id: el.id,
                    name: el.name,
                    className: el.className?.slice(0, 100),
                    timestamp: Date.now(),
                });
            }, true);

            document.addEventListener('input', (e) => {
                if (!window.__contaflow_recording) return;
                const el = e.target;
                window.__contaflow_actions.push({
                    type: 'input',
                    tag: el.tagName,
                    id: el.id,
                    name: el.name,
                    value: el.type === 'password' ? '[SENHA]' : el.value,
                    timestamp: Date.now(),
                });
            }, true);
        """)

        await page.goto(target_url, wait_until="networkidle")

        # Aguarda sinal de parar (a sessão muda para "stopping" no Supabase)
        while True:
            await asyncio.sleep(2)
            session = sb.table("recording_sessions").select("status").eq("id", session_id).single().execute()
            if session.data.get("status") in ("processing", "stopping"):
                break

        # Coleta ações registradas
        actions = await page.evaluate("window.__contaflow_actions")
        current_url = page.url

        await browser.close()

        # Salva as ações capturadas
        sb.table("recording_sessions").update({
            "recorded_actions": actions,
            "final_url": current_url,
        }).eq("id", session_id).execute()
