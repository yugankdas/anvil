from __future__ import annotations

import json
from typing import Any

import httpx

from app.config import settings


def llm_enabled() -> bool:
    return bool(settings.ai_agent_mode == "assist" and _provider_api_key())


def web_search_enabled() -> bool:
    return bool(settings.ai_web_search and _provider_api_key())


def active_provider() -> str:
    if settings.ai_provider in {"groq", "openai"}:
        return settings.ai_provider
    if settings.groq_api_key:
        return "groq"
    if settings.openai_api_key:
        return "openai"
    return "none"


def active_model() -> str | None:
    provider = active_provider()
    if provider == "groq":
        return settings.groq_model
    if provider == "openai":
        return settings.openai_model
    return None


def _provider_api_key() -> str | None:
    provider = active_provider()
    if provider == "groq":
        return settings.groq_api_key
    if provider == "openai":
        return settings.openai_api_key
    return None


def _extract_text(response: dict[str, Any]) -> str:
    if isinstance(response.get("output_text"), str):
        return response["output_text"]
    chunks: list[str] = []
    for item in response.get("output", []):
        for content in item.get("content", []):
            text = content.get("text")
            if isinstance(text, str):
                chunks.append(text)
    return "\n".join(chunks)


def _extract_sources(response: dict[str, Any]) -> list[dict[str, Any]]:
    sources: list[dict[str, Any]] = []
    for item in response.get("output", []):
        if item.get("type") == "web_search_call":
            action = item.get("action") or {}
            for source in action.get("sources", []) or []:
                sources.append(source)
        for content in item.get("content", []) or []:
            for annotation in content.get("annotations", []) or []:
                if annotation.get("type") == "url_citation":
                    sources.append(
                        {
                            "url": annotation.get("url"),
                            "title": annotation.get("title"),
                            "start_index": annotation.get("start_index"),
                            "end_index": annotation.get("end_index"),
                        }
                    )
    deduped: dict[str, dict[str, Any]] = {}
    for source in sources:
        url = source.get("url")
        if url:
            deduped[url] = source
    return list(deduped.values())


async def incident_web_context(incident: dict[str, Any]) -> dict[str, Any] | None:
    if not web_search_enabled():
        return None
    if active_provider() == "groq":
        return await _groq_incident_web_context(incident)
    return await _openai_incident_web_context(incident)


async def _openai_incident_web_context(incident: dict[str, Any]) -> dict[str, Any] | None:
    if not settings.openai_api_key:
        return None

    query = (
        f"Find recent public context relevant to a production incident involving "
        f"{incident.get('service')} latency after deployment. Include outages, dependency status, "
        f"known payment API rollback risks, and operational runbook clues. "
        f"Service={incident.get('service')}, severity={incident.get('severity')}, "
        f"latency_ms={incident.get('latency_ms')}, symptom={incident.get('symptom')}."
    )
    payload = {
        "model": settings.openai_web_search_model,
        "tools": [{"type": "web_search", "search_context_size": "low"}],
        "tool_choice": "auto",
        "include": ["web_search_call.action.sources"],
        "input": query,
    }
    async with httpx.AsyncClient(timeout=30) as client:
        response = await client.post(
            "https://api.openai.com/v1/responses",
            headers={
                "Authorization": f"Bearer {settings.openai_api_key}",
                "Content-Type": "application/json",
            },
            json=payload,
        )
    response.raise_for_status()
    data = response.json()
    return {
        "summary": _extract_text(data),
        "sources": _extract_sources(data),
        "provider": "openai",
        "model": settings.openai_web_search_model,
    }


async def _groq_incident_web_context(incident: dict[str, Any]) -> dict[str, Any] | None:
    if not settings.groq_api_key:
        return None

    query = (
        f"Search for recent public context relevant to a production incident involving "
        f"{incident.get('service')} latency after deployment. Return concise operational context, "
        f"outage/dependency clues, and rollback-safety notes. "
        f"Service={incident.get('service')}, severity={incident.get('severity')}, "
        f"latency_ms={incident.get('latency_ms')}, symptom={incident.get('symptom')}."
    )
    payload = {
        "model": settings.groq_compound_model,
        "messages": [
            {
                "role": "system",
                "content": "You are an incident-response research assistant. Keep answers concise and cite web-derived facts when available.",
            },
            {"role": "user", "content": query},
        ],
        "citation_options": "enabled",
        "compound_custom": {"tools": {"enabled_tools": ["web_search"]}},
    }
    async with httpx.AsyncClient(timeout=30) as client:
        response = await client.post(
            f"{settings.groq_api_base}/chat/completions",
            headers={
                "Authorization": f"Bearer {settings.groq_api_key}",
                "Content-Type": "application/json",
                "Groq-Model-Version": "latest",
            },
            json=payload,
        )
    response.raise_for_status()
    data = response.json()
    message = data.get("choices", [{}])[0].get("message", {})
    return {
        "summary": message.get("content") or "",
        "sources": message.get("executed_tools") or [],
        "provider": "groq",
        "model": settings.groq_compound_model,
    }


async def enhance_agent_output(
    agent: str,
    incident: dict[str, Any],
    base_output: dict[str, Any],
    context: dict[str, Any] | None = None,
) -> dict[str, Any]:
    if not llm_enabled():
        return base_output

    schema = {
        "type": "object",
        "additionalProperties": False,
        "properties": {
            "position": {"type": "string"},
            "confidence": {"type": "number", "minimum": 0, "maximum": 1},
            "reasoning_summary": {"type": "string"},
            "llm_notes": {"type": "array", "items": {"type": "string"}},
        },
        "required": ["position", "confidence", "reasoning_summary", "llm_notes"],
    }
    prompt = {
        "agent": agent,
        "instruction": (
            "Improve the clarity and operational specificity of this agent output. "
            "Do not change governance-critical fields such as vote, veto_request, proposed_action, "
            "failure_probability, or stability_score."
        ),
        "incident": incident,
        "base_output": base_output,
        "external_context": context or {},
    }
    if active_provider() == "groq":
        return await _groq_enhance_agent_output(agent, base_output, schema, prompt)
    return await _openai_enhance_agent_output(agent, base_output, schema, prompt)


async def _openai_enhance_agent_output(
    agent: str,
    base_output: dict[str, Any],
    schema: dict[str, Any],
    prompt: dict[str, Any],
) -> dict[str, Any]:
    if not settings.openai_api_key:
        return base_output

    payload = {
        "model": settings.openai_model,
        "input": json.dumps(prompt, ensure_ascii=False),
        "text": {
            "format": {
                "type": "json_schema",
                "name": f"{agent}_agent_output_patch",
                "schema": schema,
                "strict": True,
            }
        },
    }
    async with httpx.AsyncClient(timeout=30) as client:
        response = await client.post(
            "https://api.openai.com/v1/responses",
            headers={
                "Authorization": f"Bearer {settings.openai_api_key}",
                "Content-Type": "application/json",
            },
            json=payload,
        )
    response.raise_for_status()
    data = response.json()
    patch_text = _extract_text(data)
    patch = json.loads(patch_text)

    enhanced = dict(base_output)
    for key in ("position", "confidence", "reasoning_summary", "llm_notes"):
        enhanced[key] = patch[key]
    enhanced["llm_enhanced"] = True
    enhanced["llm_model"] = settings.openai_model
    enhanced["llm_provider"] = "openai"
    return enhanced


async def _groq_enhance_agent_output(
    agent: str,
    base_output: dict[str, Any],
    schema: dict[str, Any],
    prompt: dict[str, Any],
) -> dict[str, Any]:
    if not settings.groq_api_key:
        return base_output

    payload = {
        "model": settings.groq_model,
        "messages": [
            {
                "role": "system",
                "content": (
                    "You improve incident-governance agent outputs. Return only JSON that matches "
                    "the requested schema. Preserve all governance-critical decisions from the input."
                ),
            },
            {"role": "user", "content": json.dumps(prompt, ensure_ascii=False)},
        ],
        "response_format": {
            "type": "json_schema",
            "json_schema": {
                "name": f"{agent}_agent_output_patch",
                "strict": settings.groq_structured_strict,
                "schema": schema,
            },
        },
    }
    async with httpx.AsyncClient(timeout=30) as client:
        response = await client.post(
            f"{settings.groq_api_base}/chat/completions",
            headers={
                "Authorization": f"Bearer {settings.groq_api_key}",
                "Content-Type": "application/json",
            },
            json=payload,
        )
    response.raise_for_status()
    data = response.json()
    content = data.get("choices", [{}])[0].get("message", {}).get("content") or "{}"
    patch = json.loads(content)

    enhanced = dict(base_output)
    for key in ("position", "confidence", "reasoning_summary", "llm_notes"):
        enhanced[key] = patch[key]
    enhanced["llm_enhanced"] = True
    enhanced["llm_model"] = settings.groq_model
    enhanced["llm_provider"] = "groq"
    return enhanced
