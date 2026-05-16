from __future__ import annotations

from typing import Any

from app.config import settings


async def _post_webhook(
    client: Any,
    destination: str,
    url: str,
    payload: dict[str, str],
) -> dict[str, Any]:
    import httpx

    try:
        response = await client.post(url, json=payload)
        response.raise_for_status()
        return {
            "destination": destination,
            "status": "success",
            "status_code": response.status_code,
        }
    except httpx.HTTPStatusError as exc:
        return {
            "destination": destination,
            "status": "failed",
            "status_code": exc.response.status_code,
            "error": str(exc),
            "response_body": exc.response.text[:800],
        }
    except httpx.HTTPError as exc:
        return {
            "destination": destination,
            "status": "failed",
            "error": str(exc),
        }


async def send_alert(incident: dict[str, Any], decision: dict[str, Any]) -> dict[str, Any]:
    message = (
        "Pentiq Incident Governance Alert\n\n"
        f"Service: {incident.get('service')}\n"
        f"Severity: {str(incident.get('severity', '')).upper()}\n"
        f"Latency: {incident.get('latency_ms')}ms\n"
        f"Decision: {decision.get('decision')}\n"
        f"Trace: {incident.get('incident_id')}"
    )

    destinations: list[tuple[str, str, dict[str, str]]] = []
    if settings.discord_webhook_url:
        destinations.append(("discord", settings.discord_webhook_url, {"content": message}))
    if settings.slack_webhook_url:
        destinations.append(("slack", settings.slack_webhook_url, {"text": message}))

    if not destinations:
        return {
            "status": "success",
            "mode": "simulated",
            "external_reference": f"alert_sim_{incident['incident_id']}",
            "message": message,
        }

    import httpx

    async with httpx.AsyncClient(timeout=15) as client:
        deliveries = [
            await _post_webhook(client, destination, url, payload)
            for destination, url, payload in destinations
        ]

    failures = [delivery for delivery in deliveries if delivery["status"] != "success"]
    status = "success" if not failures else "partial_failed" if len(failures) < len(deliveries) else "failed"

    return {
        "status": status,
        "mode": "live",
        "external_reference": f"webhook_alert_{incident['incident_id']}" if status == "success" else None,
        "message": message,
        "deliveries": deliveries,
        "hint": (
            None
            if status == "success"
            else "One or more webhook alerts failed. Verify the Discord and Slack webhook URLs are active and accept incoming posts."
        ),
    }
