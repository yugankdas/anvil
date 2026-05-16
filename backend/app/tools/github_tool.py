from __future__ import annotations

from typing import Any

from app.config import settings


def _headers() -> dict[str, str]:
    return {
        "Authorization": f"Bearer {settings.github_token}",
        "Accept": "application/vnd.github+json",
        "X-GitHub-Api-Version": "2022-11-28",
    }


def _failure_result(
    incident: dict[str, Any],
    title: str,
    url: str,
    error: Exception,
    status_code: int | None = None,
    response_body: str | None = None,
) -> dict[str, Any]:
    return {
        "status": "failed",
        "mode": "live",
        "external_reference": None,
        "url": url,
        "title": title,
        "status_code": status_code,
        "error": str(error),
        "response_body": response_body[:800] if response_body else None,
        "hint": (
            "GitHub issue creation failed. Verify GITHUB_TOKEN has Issues read/write permission "
            f"for {settings.github_repository}, the repository exists, and Issues are enabled."
        ),
        "incident_id": incident["incident_id"],
    }


async def create_issue(incident: dict[str, Any], decision: dict[str, Any], body: str) -> dict[str, Any]:
    title = (
        f"[Pentiq] {incident.get('severity', 'unknown').title()} latency detected in "
        f"{incident.get('service')} after {incident.get('deployment_id') or 'unknown deploy'}"
    )

    if not settings.github_token or not settings.github_repository:
        return {
            "status": "success",
            "mode": "simulated",
            "external_reference": f"github_issue_sim_{incident['incident_id']}",
            "url": None,
            "title": title,
        }

    import httpx

    url = f"https://api.github.com/repos/{settings.github_repository}/issues"
    try:
        async with httpx.AsyncClient(timeout=15) as client:
            response = await client.post(
                url,
                headers=_headers(),
                json={"title": title, "body": body, "labels": ["pentiq", "incident"]},
            )
        response.raise_for_status()
    except httpx.HTTPStatusError as exc:
        return _failure_result(
            incident,
            title,
            url,
            exc,
            status_code=exc.response.status_code,
            response_body=exc.response.text,
        )
    except httpx.HTTPError as exc:
        return _failure_result(incident, title, url, exc)

    data = response.json()
    return {
        "status": "success",
        "mode": "live",
        "external_reference": f"github_issue_{data['number']}",
        "url": data.get("html_url"),
        "title": title,
    }


async def check_github_configuration() -> dict[str, Any]:
    if not settings.github_token or not settings.github_repository:
        return {
            "configured": False,
            "mode": "simulated",
            "repository": settings.github_repository,
            "ok": False,
            "hint": "Set both GITHUB_TOKEN and GITHUB_REPOSITORY in backend/.env.",
        }

    import httpx

    result: dict[str, Any] = {
        "configured": True,
        "mode": "live",
        "repository": settings.github_repository,
        "ok": False,
        "checks": {},
    }
    async with httpx.AsyncClient(timeout=15) as client:
        try:
            user_response = await client.get("https://api.github.com/user", headers=_headers())
            result["checks"]["token_user_status"] = user_response.status_code
            if user_response.is_success:
                user = user_response.json()
                result["token_login"] = user.get("login")
            else:
                result["checks"]["token_user_error"] = user_response.text[:800]
        except httpx.HTTPError as exc:
            result["checks"]["token_user_error"] = str(exc)

        repo_url = f"https://api.github.com/repos/{settings.github_repository}"
        try:
            repo_response = await client.get(repo_url, headers=_headers())
            result["checks"]["repo_status"] = repo_response.status_code
            if repo_response.is_success:
                repo = repo_response.json()
                result["repo_full_name"] = repo.get("full_name")
                result["private"] = repo.get("private")
                result["has_issues"] = repo.get("has_issues")
                result["permissions"] = repo.get("permissions", {})
                result["html_url"] = repo.get("html_url")
            else:
                result["checks"]["repo_error"] = repo_response.text[:800]
        except httpx.HTTPError as exc:
            result["checks"]["repo_error"] = str(exc)

    repo_ok = result["checks"].get("repo_status") == 200
    token_ok = result["checks"].get("token_user_status") == 200
    issues_enabled = result.get("has_issues") is True
    result["ok"] = bool(token_ok and repo_ok and issues_enabled)

    if not token_ok:
        result["hint"] = "GitHub rejected the token. Verify GITHUB_TOKEN is current and not expired."
    elif not repo_ok:
        result["hint"] = (
            f"GitHub could not read {settings.github_repository} with this token. "
            "Verify GITHUB_REPOSITORY is owner/repo and the token has access to that repository."
        )
    elif not issues_enabled:
        result["hint"] = f"Issues are disabled on {settings.github_repository}."
    else:
        result["hint"] = (
            "The token can read the repo and Issues are enabled. If create_issue still returns 403, "
            "the fine-grained token is missing repository permission: Issues = Read and write, "
            "or the token owner does not have write access to this repository."
        )
    return result
