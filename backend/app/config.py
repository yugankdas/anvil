from __future__ import annotations

import os
from pathlib import Path

try:
    from dotenv import load_dotenv
except ImportError:  # pragma: no cover - dependency may be absent in constrained environments
    load_dotenv = None


BACKEND_DIR = Path(__file__).resolve().parents[1]
PROJECT_ROOT = BACKEND_DIR.parent

if load_dotenv:
    backend_env = BACKEND_DIR / ".env"
    root_env = PROJECT_ROOT / ".env"
    load_dotenv(backend_env if backend_env.exists() else root_env, override=False)


class Settings:
    app_name = "Pentiq"
    database_path = Path(os.getenv("PENTIQ_DB_PATH", "pentiq.db"))
    reports_dir = Path(os.getenv("PENTIQ_REPORTS_DIR", "reports"))
    github_token = os.getenv("GITHUB_TOKEN")
    github_repository = os.getenv("GITHUB_REPOSITORY")
    discord_webhook_url = os.getenv("DISCORD_WEBHOOK_URL")
    slack_webhook_url = os.getenv("SLACK_WEBHOOK_URL")
    groq_api_key = os.getenv("GROQ_API_KEY")
    groq_api_base = os.getenv("GROQ_API_BASE", "https://api.groq.com/openai/v1")
    groq_model = os.getenv("GROQ_MODEL", "openai/gpt-oss-20b")
    groq_compound_model = os.getenv("GROQ_COMPOUND_MODEL", "groq/compound-mini")
    groq_structured_strict = os.getenv("GROQ_STRUCTURED_STRICT", "true").lower() == "true"
    openai_api_key = os.getenv("OPENAI_API_KEY")
    openai_model = os.getenv("OPENAI_MODEL", "gpt-4.1-mini")
    openai_web_search_model = os.getenv("OPENAI_WEB_SEARCH_MODEL", "gpt-4.1-mini")
    ai_provider = os.getenv(
        "AI_PROVIDER",
        "groq" if os.getenv("GROQ_API_KEY") else "openai" if os.getenv("OPENAI_API_KEY") else "none",
    ).lower()
    ai_agent_mode = os.getenv("AI_AGENT_MODE", os.getenv("OPENAI_AGENT_MODE", "deterministic"))
    ai_web_search = os.getenv(
        "AI_WEB_SEARCH",
        os.getenv("GROQ_WEB_SEARCH", os.getenv("OPENAI_WEB_SEARCH", "false")),
    ).lower() == "true"
    omium_api_key = os.getenv("OMIUM_API_KEY")
    omium_api_url = os.getenv("OMIUM_API_URL", "https://api.omium.ai")
    omium_project = os.getenv("OMIUM_PROJECT", "pentiq")
    cors_origins = os.getenv(
        "CORS_ORIGINS",
        "http://localhost:3000,http://127.0.0.1:3000",
    ).split(",")


settings = Settings()
