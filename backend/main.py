from fastapi import FastAPI
from fastapi.middleware.cors import CORSMiddleware
from contextlib import asynccontextmanager

from core.config import settings
from api.routes import robots, executions, schedules, webhooks, recordings, libraries


@asynccontextmanager
async def lifespan(app: FastAPI):
    print(f"🚀 {settings.APP_NAME} v{settings.APP_VERSION} iniciando...")
    yield
    print("🛑 Servidor encerrado.")


app = FastAPI(
    title=settings.APP_NAME,
    version=settings.APP_VERSION,
    docs_url="/api/docs",
    redoc_url="/api/redoc",
    lifespan=lifespan,
)

app.add_middleware(
    CORSMiddleware,
    allow_origins=["http://localhost:3000"],
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

# Rotas
app.include_router(robots.router, prefix="/api/robots", tags=["Robôs"])
app.include_router(executions.router, prefix="/api/executions", tags=["Execuções"])
app.include_router(schedules.router, prefix="/api/schedules", tags=["Agendamentos"])
app.include_router(webhooks.router, prefix="/api/webhooks", tags=["Webhooks"])
app.include_router(recordings.router, prefix="/api/recordings", tags=["Gravações"])
app.include_router(libraries.router, prefix="/api/libraries", tags=["Bibliotecas"])


@app.get("/api/health")
async def health():
    return {"status": "ok", "version": settings.APP_VERSION}
