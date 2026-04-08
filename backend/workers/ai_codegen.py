from celery import shared_task
from core.supabase import get_supabase
from core.config import settings
import anthropic


CODEGEN_PROMPT = """Você é um especialista em automação RPA com Playwright para Python.

Recebeu uma gravação de ações de um usuário em um site. Converta essas ações em um script Python limpo e profissional usando Playwright async.

REGRAS OBRIGATÓRIAS:
1. Use APENAS seletores estáveis: role, text, label, data-testid, CSS semântico. Nunca use coordenadas.
2. Substitua todos os time.sleep() por await page.wait_for_selector() ou await page.wait_for_load_state()
3. Se detectar CAPTCHA (reCAPTCHA, hCaptcha, imagem), adicione código CapSolver automático
4. Adicione try/except em cada passo crítico com log_step() de erro
5. Parâmetros que variam por execução devem vir do dict `params` (ex: params["cpf"], params["senha"])
6. O script deve ter uma função `async def run()` que é o ponto de entrada
7. Use await log_step("nome_do_passo", "info") no início de cada etapa
8. Comentários em português explicando cada bloco

TEMPLATE DE CAPTCHA (use quando detectar):
```python
import capsolver
capsolver.api_key = params.get("capsolver_key", "")
solution = capsolver.solve({
    "type": "ReCaptchaV2TaskProxyless",
    "websiteURL": page.url,
    "websiteKey": "SITE_KEY_AQUI",
})
await page.evaluate(f"document.getElementById('g-recaptcha-response').innerHTML = '{solution[\"gRecaptchaResponse\"]}'")
```

Ações gravadas:
{actions}

URL inicial: {url}

Gere APENAS o código Python, sem explicações antes ou depois. O código deve começar com os imports.
"""


@shared_task(name="workers.ai_codegen.generate_robot_code")
def generate_robot_code(session_id: str):
    """Usa Claude API para transformar gravação em código Playwright limpo."""
    sb = get_supabase()

    # Busca dados da sessão de gravação
    session = sb.table("recording_sessions").select("*").eq("id", session_id).single().execute().data
    if not session:
        raise ValueError(f"Sessão {session_id} não encontrada")

    actions = session.get("recorded_actions", [])
    target_url = session.get("target_url", "")

    # Formata as ações para o prompt
    actions_text = "\n".join([
        f"{i+1}. {a.get('type', 'action')}: {a.get('selector', '')} = {a.get('value', '')}"
        for i, a in enumerate(actions)
    ])

    # Chama Claude API
    client = anthropic.Anthropic(api_key=settings.ANTHROPIC_API_KEY)

    message = client.messages.create(
        model="claude-sonnet-4-6",
        max_tokens=4096,
        messages=[{
            "role": "user",
            "content": CODEGEN_PROMPT.format(
                actions=actions_text,
                url=target_url,
            )
        }]
    )

    generated_code = message.content[0].text

    # Salva o código gerado
    sb.table("recording_sessions").update({
        "status": "completed",
        "generated_code": generated_code,
    }).eq("id", session_id).execute()

    # Se tem robot_id, atualiza o script do robô
    if session.get("robot_id"):
        sb.table("robots").update({
            "script": generated_code,
        }).eq("id", session["robot_id"]).execute()

    return {"status": "completed", "session_id": session_id}
