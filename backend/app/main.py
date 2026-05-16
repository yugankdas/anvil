from __future__ import annotations

from fastapi import FastAPI
from fastapi.middleware.cors import CORSMiddleware

from app.config import settings
from app.database import init_db
from app.routes import agents, constitution, incidents, system, traces
from app.services.tracing import initialize_omium

app = FastAPI(
    title="Pentiq API",
    description="Self-governing multi-agent incident governance platform.",
    version="0.5.0",
)

app.add_middleware(
    CORSMiddleware,
    allow_origins=settings.cors_origins,
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)


@app.on_event("startup")
def startup() -> None:
    init_db()
    initialize_omium()


@app.get("/health")
def health():
    return {"status": "ok", "service": settings.app_name}


app.include_router(incidents.router)
app.include_router(agents.router)
app.include_router(constitution.router)
app.include_router(traces.router)
app.include_router(system.router)
