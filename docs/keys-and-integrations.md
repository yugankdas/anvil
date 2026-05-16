# Keys and Integrations

Pentiq can run completely locally without external keys. Missing integrations fall back to simulated-success mode so the demo still shows the full governance path.

Place backend keys in:

```bash
backend/.env
```

The backend reads `backend/.env` automatically. Keep frontend-only variables, such as `NEXT_PUBLIC_API_BASE_URL`, in `frontend/.env.local` if you need to override them.

## GitHub

Required for live issue creation:

```bash
GITHUB_TOKEN=ghp_xxx
GITHUB_REPOSITORY=owner/repo
```

The token needs permission to create issues in the target repository.

## Discord or Slack

Use one or both:

```bash
DISCORD_WEBHOOK_URL=https://discord.com/api/webhooks/...
SLACK_WEBHOOK_URL=https://hooks.slack.com/services/...
```

Pentiq sends the incident governance alert after execution is approved.

## Groq

Recommended for this project:

```bash
AI_PROVIDER=groq
AI_AGENT_MODE=assist
AI_WEB_SEARCH=true
GROQ_API_KEY=gsk_xxx
GROQ_API_BASE=https://api.groq.com/openai/v1
GROQ_MODEL=openai/gpt-oss-20b
GROQ_COMPOUND_MODEL=groq/compound-mini
GROQ_STRUCTURED_STRICT=true
```

Pentiq uses Groq Chat Completions for agent reasoning assistance. The default `openai/gpt-oss-20b` model is chosen because Groq documents strict JSON Schema structured outputs for GPT-OSS models. If you switch to a different Groq model, set `GROQ_STRUCTURED_STRICT=false` if strict structured outputs are unsupported.

For live incident context lookup, Pentiq uses Groq Compound with built-in web search when `AI_WEB_SEARCH=true`.

## OpenAI

Optional for agent reasoning assistance and web search context:

```bash
AI_PROVIDER=openai
AI_AGENT_MODE=assist
AI_WEB_SEARCH=true
OPENAI_API_KEY=sk_xxx
OPENAI_MODEL=gpt-4.1-mini
OPENAI_WEB_SEARCH_MODEL=gpt-4.1-mini
```

`AI_AGENT_MODE=deterministic` keeps all agents fully local and rule-based.

## Omium

Optional for live tracing:

```bash
OMIUM_API_KEY=omium_xxx
OMIUM_API_URL=https://api.omium.ai
OMIUM_PROJECT=pentiq
```

The backend initializes Omium at startup, wraps the main incident workflow, execution workflow, and async job runner with trace decorators, and forwards every local trace event as a sanitized Omium event span. Incident traces use stable execution IDs like `pentiq-INC-142`.

## Verify Status

```bash
curl http://localhost:8000/integrations/status
curl http://localhost:8000/integrations/omium/check
curl http://localhost:8000/integrations/github/check
```
