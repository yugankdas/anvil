from __future__ import annotations

from fastapi import APIRouter

from app.config import settings
from app.services.llm import active_model, active_provider, llm_enabled, web_search_enabled
from app.services.tracing import omium_check, omium_status
from app.tools.github_tool import check_github_configuration

router = APIRouter()


@router.get("/integrations/status")
def integration_status():
    return {
        "github": {
            "configured": bool(settings.github_token and settings.github_repository),
            "mode": "live" if settings.github_token and settings.github_repository else "simulated",
            "repository": settings.github_repository,
        },
        "discord": {
            "configured": bool(settings.discord_webhook_url),
            "mode": "live" if settings.discord_webhook_url else "simulated",
        },
        "slack": {
            "configured": bool(settings.slack_webhook_url),
            "mode": "live" if settings.slack_webhook_url else "simulated",
        },
        "llm_agents": {
            "configured": bool(settings.groq_api_key or settings.openai_api_key),
            "enabled": llm_enabled(),
            "provider": active_provider(),
            "mode": settings.ai_agent_mode,
            "model": active_model(),
        },
        "web_search": {
            "configured": bool(settings.groq_api_key or settings.openai_api_key),
            "enabled": web_search_enabled(),
            "provider": active_provider(),
            "model": settings.groq_compound_model if active_provider() == "groq" else settings.openai_web_search_model,
        },
        "groq": {
            "configured": bool(settings.groq_api_key),
            "enabled": active_provider() == "groq" and bool(settings.groq_api_key),
            "model": settings.groq_model,
            "compound_model": settings.groq_compound_model,
        },
        "openai": {
            "configured": bool(settings.openai_api_key),
            "enabled": active_provider() == "openai" and bool(settings.openai_api_key),
            "model": settings.openai_model,
        },
        "omium": omium_status(),
    }


@router.get("/integrations/github/check")
async def github_check():
    return await check_github_configuration()


@router.get("/integrations/omium/check")
def check_omium():
    return omium_check()
