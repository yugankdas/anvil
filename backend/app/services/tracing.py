from __future__ import annotations

import inspect
from collections.abc import Callable
from functools import wraps
from typing import Any, TypeVar

from app.config import settings
from app.database import connect, json_dumps, new_id, utc_now

F = TypeVar("F", bound=Callable[..., Any])

_omium_status: dict[str, Any] = {
    "enabled": False,
    "configured": False,
    "error": None,
    "events_forwarded": 0,
    "last_event_id": None,
    "last_trace_id": None,
}
_omium_event_emitter: Callable[[dict[str, Any]], Any] | None = None

SENSITIVE_KEY_FRAGMENTS = (
    "authorization",
    "api_key",
    "apikey",
    "secret",
    "token",
    "webhook",
    "password",
)


def omium_execution_id(incident_id: str | None) -> str | None:
    if not incident_id:
        return None
    return f"pentiq-{incident_id}"


def _redact_for_trace(value: Any) -> Any:
    if isinstance(value, dict):
        redacted = {}
        for key, nested in value.items():
            key_text = str(key).lower()
            if any(fragment in key_text for fragment in SENSITIVE_KEY_FRAGMENTS):
                redacted[key] = "[redacted]"
            else:
                redacted[key] = _redact_for_trace(nested)
        return redacted
    if isinstance(value, list):
        return [_redact_for_trace(item) for item in value]
    if isinstance(value, tuple):
        return tuple(_redact_for_trace(item) for item in value)
    return value


def initialize_omium() -> dict[str, Any]:
    if not settings.omium_api_key:
        _omium_status.update({"enabled": False, "configured": False, "error": "OMIUM_API_KEY not set"})
        return dict(_omium_status)
    try:
        import omium

        omium.init(
            api_key=settings.omium_api_key,
            project=settings.omium_project,
            api_base_url=settings.omium_api_url,
            auto_trace=True,
            auto_checkpoint=True,
        )
        _omium_status.update(
            {
                "enabled": True,
                "configured": True,
                "project": settings.omium_project,
                "api_url": settings.omium_api_url,
                "trace_strategy": "workflow_spans_plus_event_spans",
                "error": None,
            }
        )
    except Exception as exc:
        _omium_status.update({"enabled": False, "configured": False, "error": str(exc)})
    return dict(_omium_status)


def omium_status() -> dict[str, Any]:
    return dict(_omium_status)


def omium_check() -> dict[str, Any]:
    status = omium_status()
    status["execution_id_format"] = "pentiq-{incident_id}"
    try:
        import omium

        status["sdk_importable"] = True
        status["current_execution_id"] = omium.get_execution_id()
    except Exception as exc:
        status["sdk_importable"] = False
        status["sdk_error"] = str(exc)
    return status


def set_omium_execution(incident_id: str | None) -> str | None:
    trace_id = omium_execution_id(incident_id)
    if not trace_id or not _omium_status.get("enabled"):
        return trace_id
    try:
        import omium

        omium.set_execution_id(trace_id)
        _omium_status["last_trace_id"] = trace_id
    except Exception as exc:
        _omium_status["error"] = str(exc)
    return trace_id


def _incident_id_from_call(func: Callable[..., Any], args: tuple[Any, ...], kwargs: dict[str, Any]) -> str | None:
    try:
        bound = inspect.signature(func).bind_partial(*args, **kwargs)
    except TypeError:
        bound = None

    values: list[Any] = []
    if bound:
        values.extend(bound.arguments.values())
        if "incident_id" in bound.arguments:
            candidate = bound.arguments["incident_id"]
            return str(candidate) if candidate else None
        payload = bound.arguments.get("payload")
        if isinstance(payload, dict) and payload.get("incident_id"):
            return str(payload["incident_id"])
    values.extend(args)
    values.extend(kwargs.values())

    for value in values:
        if isinstance(value, dict) and value.get("incident_id"):
            return str(value["incident_id"])
    for value in values:
        if isinstance(value, str) and value.startswith("INC-"):
            return value
    return None


def omium_trace(
    name: str,
    span_type: str = "function",
    capture_input: bool = True,
    capture_output: bool = True,
    **attributes: Any,
) -> Callable[[F], F]:
    def decorator(func: F) -> F:
        if not settings.omium_api_key:
            return func
        try:
            from omium import trace

            traced_func = trace(
                name,
                span_type=span_type,
                capture_input=capture_input,
                capture_output=capture_output,
                **attributes,
            )(func)

            if inspect.iscoroutinefunction(func):

                @wraps(func)
                async def async_wrapper(*args: Any, **kwargs: Any) -> Any:
                    set_omium_execution(_incident_id_from_call(func, args, kwargs))
                    return await traced_func(*args, **kwargs)

                return async_wrapper  # type: ignore[return-value]

            @wraps(func)
            def sync_wrapper(*args: Any, **kwargs: Any) -> Any:
                set_omium_execution(_incident_id_from_call(func, args, kwargs))
                return traced_func(*args, **kwargs)

            return sync_wrapper  # type: ignore[return-value]
        except Exception:
            return func

    return decorator


def _get_omium_event_emitter() -> Callable[[dict[str, Any]], Any]:
    global _omium_event_emitter
    if _omium_event_emitter is not None:
        return _omium_event_emitter

    from omium import trace

    @trace(
        "pentiq.trace_event",
        span_type="event",
        capture_input=True,
        capture_output=False,
        component="local_trace_log",
    )
    def emit(payload: dict[str, Any]) -> dict[str, Any]:
        return {
            "event_id": payload.get("event_id"),
            "event_type": payload.get("event_type"),
            "actor": payload.get("actor"),
            "incident_id": payload.get("incident_id"),
        }

    _omium_event_emitter = emit
    return emit


def _emit_omium_event(event: dict[str, Any]) -> None:
    if not _omium_status.get("enabled"):
        return
    try:
        trace_id = set_omium_execution(event.get("incident_id"))
        payload = _redact_for_trace(
            {
                **event,
                "omium_trace_id": trace_id,
                "project": settings.omium_project,
            }
        )
        _get_omium_event_emitter()(payload)
        _omium_status["events_forwarded"] = int(_omium_status.get("events_forwarded") or 0) + 1
        _omium_status["last_event_id"] = event.get("event_id")
        _omium_status["last_trace_id"] = trace_id
    except Exception as exc:
        _omium_status["error"] = str(exc)


def record_event(
    event_type: str,
    actor: str,
    message: str,
    incident_id: str | None = None,
    metadata: dict[str, Any] | None = None,
) -> dict[str, Any]:
    safe_metadata = _redact_for_trace(metadata or {})
    event = {
        "event_id": new_id("EVT"),
        "incident_id": incident_id,
        "event_type": event_type,
        "actor": actor,
        "message": message,
        "metadata": {
            **safe_metadata,
            **({"omium_trace_id": omium_execution_id(incident_id)} if incident_id else {}),
        },
        "created_at": utc_now(),
    }
    with connect() as conn:
        conn.execute(
            """
            INSERT INTO trace_events (
                event_id, incident_id, event_type, actor, message, metadata_json, created_at
            )
            VALUES (?, ?, ?, ?, ?, ?, ?)
            """,
            (
                event["event_id"],
                incident_id,
                event_type,
                actor,
                message,
                json_dumps(event["metadata"]),
                event["created_at"],
            ),
        )
    _emit_omium_event(event)
    return event
