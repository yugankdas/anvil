from __future__ import annotations

import sys
from pathlib import Path

from docx.enum.text import WD_ALIGN_PARAGRAPH
from docx.shared import Inches, Pt, RGBColor

DOCS = Path(__file__).resolve().parent
ROOT = DOCS.parent
sys.path.insert(0, str(DOCS))

from build_pentiq_deliverables import (  # noqa: E402
    BLUE_FILL,
    DARK_BLUE,
    GREEN_FILL,
    LIGHT_FILL,
    MUTED,
    RED_FILL,
    add_bottom_border,
    add_bullets,
    add_callout,
    add_key_value_table,
    add_numbered,
    set_cell_shading,
    set_cell_text,
    set_table_geometry,
    setup_document,
)


SCREENSHOT = (
    DOCS / "pentiq-fixed-dashboard-final.png",
    "Figure 1. Pentiq dashboard: governance graph, active incident, veto count, execution controls, and agent cards.",
)


def add_captioned_image(doc, path: Path, caption: str, width: float = 6.3) -> None:
    if not path.exists():
        return
    p = doc.add_paragraph()
    p.alignment = WD_ALIGN_PARAGRAPH.CENTER
    p.paragraph_format.space_before = Pt(6)
    p.paragraph_format.space_after = Pt(3)
    p.add_run().add_picture(str(path), width=Inches(width))
    cap = doc.add_paragraph(caption)
    cap.alignment = WD_ALIGN_PARAGRAPH.CENTER
    cap.paragraph_format.space_after = Pt(8)
    run = cap.runs[0]
    run.font.size = Pt(9)
    run.font.color.rgb = MUTED


def add_three_col_table(doc, headers: list[str], rows: list[tuple[str, str, str]], widths=(1.35, 2.15, 2.8)) -> None:
    table = doc.add_table(rows=1, cols=3)
    table.style = "Table Grid"
    set_table_geometry(table, list(widths))
    for idx, header in enumerate(headers):
        set_cell_shading(table.rows[0].cells[idx], LIGHT_FILL)
        set_cell_text(table.rows[0].cells[idx], header, bold=True)
    for row in rows:
        cells = table.add_row().cells
        for idx, text in enumerate(row):
            set_cell_text(cells[idx], text, bold=(idx == 0), color=DARK_BLUE if idx == 0 else None)


def add_four_col_table(doc, headers: list[str], rows: list[tuple[str, str, str, str]], widths=(1.1, 1.65, 1.75, 1.8)) -> None:
    table = doc.add_table(rows=1, cols=4)
    table.style = "Table Grid"
    set_table_geometry(table, list(widths))
    for idx, header in enumerate(headers):
        set_cell_shading(table.rows[0].cells[idx], BLUE_FILL)
        set_cell_text(table.rows[0].cells[idx], header, bold=True)
    for row in rows:
        cells = table.add_row().cells
        for idx, text in enumerate(row):
            set_cell_text(cells[idx], text, bold=(idx == 0), color=DARK_BLUE if idx == 0 else None)


def add_code_block(doc, text: str) -> None:
    table = doc.add_table(rows=1, cols=1)
    set_table_geometry(table, [6.3])
    cell = table.cell(0, 0)
    set_cell_shading(cell, "F7F7F7")
    p = cell.paragraphs[0]
    p.paragraph_format.space_after = Pt(0)
    run = p.add_run(text)
    run.font.name = "Courier New"
    run.font.size = Pt(8.5)
    run.font.color.rgb = RGBColor(30, 41, 59)


def build_detailed_report() -> Path:
    doc = setup_document(
        "Pentiq: Detailed Project Report",
        "Architecture, implementation, governance model, integrations, demo flow, and validation notes.",
        "Detailed Project Report",
    )
    add_callout(
        doc,
        "One-sentence product thesis",
        "Pentiq is a self-governing multi-agent incident platform that turns AI disagreement into enforceable execution constraints, then learns from outcomes to update future authority and rules.",
        fill=GREEN_FILL,
    )

    doc.add_heading("1. Executive Overview", level=1)
    doc.add_paragraph(
        "Pentiq is built around the idea that autonomous operational systems should behave less like one-off chatbots and more like accountable institutions. The platform receives production incident webhooks, routes them through five specialized agents, calculates a governance decision, performs approved side effects, records traces, and updates institutional memory after the outcome."
    )
    doc.add_paragraph(
        "The strongest demo story is a payment-api latency spike after deployment. The Planner Agent proposes rollback because it optimizes for fast recovery. The Risk Agent dissents because payment rollback can affect billing and reconciliation paths. The Reliability Agent requires dependency checks because the system is unstable. Governance calculates weighted authority, applies active rules, honors vetoes, and changes the Executor path to diagnostics_first."
    )

    doc.add_heading("2. Problem and Opportunity", level=1)
    add_bullets(
        doc,
        [
            "Modern incident response increasingly involves automation, but naive automation can amplify outages by acting before dependency risk is understood.",
            "Single-agent systems create an accountability gap: it is hard to see why an action was chosen, who objected, and whether objections mattered.",
            "Operational side effects such as GitHub tickets, Slack/Discord alerts, rollback commands, or webhook dispatches need pre-execution policy checks.",
            "Post-incident lessons often remain in docs or human memory instead of changing the system's future authority model.",
        ],
    )
    add_callout(
        doc,
        "What Pentiq proves",
        "The demo proves that an autonomous system can reason, govern, act, remember, and adapt without hiding the causal chain.",
        fill=BLUE_FILL,
    )

    doc.add_heading("3. Product Identity", level=1)
    add_key_value_table(
        doc,
        [
            ("Project name", "Pentiq"),
            ("Product category", "Autonomous Multi-Agent Governance Platform"),
            ("Hackathon vertical", "Autonomous Incident Governance Platform"),
            ("Core tagline", "Self-governing AI for operational decisions."),
            ("Primary buyer/user", "SRE, platform engineering, incident response, AI safety, and operations governance teams."),
            ("Primary promise", "Make autonomous operational actions accountable, traceable, and self-improving."),
            ("Differentiator", "Agent disagreement materially changes execution, and outcome learning mutates future governance rules."),
        ],
    )

    doc.add_heading("4. Hackathon Alignment", level=1)
    add_three_col_table(
        doc,
        ["Capability", "Where it appears", "Why it matters"],
        [
            ("Multi-agent", "Planner, Risk, Reliability, Governance, Executor", "Each agent has a distinct institutional role and incentive."),
            ("Autonomy", "Webhook triggers full workflow", "No continuous human prompting is needed for the core path."),
            ("Long-running", "Async execution jobs and outcome loops", "Supports delayed work and post-incident learning."),
            ("Deep reasoning", "Risk, reliability, authority, veto, and rules", "The system evaluates safety, not just task completion."),
            ("Tool calling", "GitHub issue, webhook alert, report generation", "Execution creates observable side effects."),
            ("Web search", "Optional Groq Compound or OpenAI context lookup", "Can enrich incident reasoning with live context."),
            ("Observability", "Trace events and Omium hooks", "Every step is auditable."),
            ("Adaptation", "Memory, trust updates, constitution mutation", "Future behavior changes after outcomes."),
        ],
    )

    doc.add_heading("5. Demo Scenario", level=1)
    add_code_block(
        doc,
        '{\n'
        '  "incident_id": "INC-142",\n'
        '  "service": "payment-api",\n'
        '  "severity": "high",\n'
        '  "symptom": "latency spike after deployment",\n'
        '  "latency_ms": 950,\n'
        '  "deployment_id": "deploy_142"\n'
        '}',
    )
    add_numbered(
        doc,
        [
            "Incident webhook arrives.",
            "Planner proposes rollback_now for fast recovery.",
            "Risk dissents and requests a veto because rollback can affect billing dependencies.",
            "Reliability requires safety checks before destructive changes.",
            "Governance applies weighted authority, trust scores, active rules, and vetoes.",
            "Executor receives diagnostics_first instead of rollback_now.",
            "Tool actions run, report is generated, and traces are stored.",
            "Outcome learning updates trust and activates a new constitutional rule.",
            "A second similar incident behaves more cautiously because the institution changed.",
        ],
    )

    doc.add_heading("6. System Architecture", level=1)
    add_three_col_table(
        doc,
        ["Layer", "Main files", "Responsibility"],
        [
            ("API routes", "backend/app/routes/*.py", "Expose incidents, governance, agents, constitution, traces, integrations, and jobs."),
            ("Agents", "backend/app/agents/*.py", "Return structured JSON positions, confidence, votes, veto requests, and summaries."),
            ("Orchestrator", "services/orchestrator.py", "Coordinates webhook processing, agent execution, governance storage, tools, reports, and lifecycle reads."),
            ("Governance engine", "governance/engine.py", "Calculates weighted votes, authority, triggered rules, vetoes, and final decision."),
            ("Trust and memory", "governance/trust.py, services/memory.py", "Updates trust scores, records outcomes, and writes institutional memory."),
            ("Constitution", "governance/constitution.py", "Seeds rules, creates amendments, rolls back versions, and exposes active rules."),
            ("Tool layer", "tools/github_tool.py, webhook_tool.py, report_tool.py", "Creates issues, sends alerts, and writes markdown incident reports."),
            ("Tracing", "services/tracing.py", "Stores local trace events and emits sanitized Omium workflow/event spans when configured."),
            ("Persistence", "database.py + SQLite", "Stores incidents, outputs, jobs, governance decisions, tool actions, reports, outcomes, memory, and rules."),
        ],
    )

    doc.add_heading("7. Agent Design", level=1)
    add_four_col_table(
        doc,
        ["Agent", "Primary incentive", "Output fields", "Demo behavior"],
        [
            ("Planner", "Speed and throughput", "proposed_action, workflow, vote", "Pushes rollback_now for high-latency post-deploy incidents."),
            ("Risk", "Prevent unsafe automation", "risk_level, failure_probability, dissent, veto_request", "Blocks immediate rollback due to billing dependency risk."),
            ("Reliability", "Preserve stable execution", "stability_score, dependency_warning, approval_recommendation", "Requires reliability gate and safe-actions-only mode."),
            ("Governance", "Institutional accountability", "decision, rules_triggered, next_step", "Changes execution path after dissent and rules."),
            ("Executor", "Approved side effects", "execution_plan, approved_action, required_approval", "Runs only governance-approved work."),
        ],
    )

    doc.add_heading("8. Governance Engine Details", level=1)
    doc.add_paragraph(
        "The governance engine calculates authority from trust score, base authority weight, and incident-specific context multipliers. Risk gets more influence during high-severity incidents. Reliability gets more influence during high-latency instability. Planner authority is reduced for high-severity cases because speed is useful but not sufficient."
    )
    add_key_value_table(
        doc,
        [
            ("Rule 1", "If severity is high, Risk Agent must evaluate before execution."),
            ("Rule 2", "If latency exceeds 800ms, Reliability Agent approval is required."),
            ("Rule 3", "If Risk failure probability exceeds 0.70, rollback is blocked."),
            ("Rule 4", "If Reliability stability score is below 0.60, only safe actions are allowed."),
            ("Veto effect", "Risk and Reliability vetoes can block rollback or destructive actions."),
            ("Final decision", "diagnostics_first wins when rollback is blocked or safe-actions-only is active."),
        ],
    )

    doc.add_heading("9. Execution and Tool Use", level=1)
    doc.add_paragraph(
        "Execution only happens after Governance returns execution_allowed=true. The tool layer is intentionally fault-tolerant: live integration failures are stored as failed tool actions, traced, and included in the report rather than crashing the request."
    )
    add_three_col_table(
        doc,
        ["Tool", "Live mode", "Fallback / failure behavior"],
        [
            ("GitHub", "Creates an issue in GITHUB_REPOSITORY.", "Missing keys simulate success. HTTP errors become failed tool actions with status code and hint."),
            ("Discord / Slack", "Posts an incident alert to the configured webhook.", "Missing URL simulates success. Bad URL or HTTP error becomes a failed action."),
            ("Report", "Writes markdown report to reports directory.", "Always local; includes incident, agents, votes, vetoes, tools, and next step."),
        ],
    )

    doc.add_heading("10. Institutional Memory and Constitutional Mutation", level=1)
    add_bullets(
        doc,
        [
            "Outcome submission records the final result, recovery time, lesson, correct agents, and incorrect agents.",
            "Correct agents gain trust; incorrect agents lose trust. Risk gains +0.08 for a correct warning, Reliability gains +0.06 for a confirmed gate, and Planner loses -0.04 when speed-oriented advice contributed to failure.",
            "A memory record captures the pattern, decision, outcome, and lesson.",
            "Governance can propose a new active constitutional rule. For high-severity latency incidents above 800ms, Reliability approval before rollback becomes mandatory.",
            "The second run demonstrates changed behavior through stronger Risk/Reliability authority and an active learned rule.",
        ],
    )

    doc.add_heading("11. Frontend Experience", level=1)
    doc.add_paragraph(
        "The UI is designed as a governance control room rather than a chatbot. It prioritizes scanability, strong status surfaces, traceable decisions, and visible agent disagreement."
    )
    add_captioned_image(doc, SCREENSHOT[0], SCREENSHOT[1])

    doc.add_heading("12. Screen Navigation Plan", level=1)
    add_three_col_table(
        doc,
        ["Screen", "What to show", "Judge takeaway"],
        [
            ("Dashboard", "Status badges, active incident, graph, agent cards, action buttons.", "The institution is visible at a glance."),
            ("Governance graph", "Planner -> Risk/Reliability -> Governance -> Executor.", "Decision-making is structured, not a chat transcript."),
            ("Agent cards", "Planner rollback, Risk veto, Reliability gate, Governance decision, Executor approved action.", "Conflicting incentives are real."),
            ("Tool Actions / Report", "GitHub/webhook/report status after Execute.", "The system acts and records outcomes."),
            ("Traces", "Webhook, agent, vote, veto, tool, outcome, rule events.", "Every step is auditable."),
            ("Constitution", "Active rules and versions.", "Rules evolve after learning."),
            ("Agents", "Trust scores and authority.", "Correct agents gain influence."),
            ("Memory", "Previous incident lesson.", "The system remembers institutional lessons."),
        ],
    )

    doc.add_heading("13. API Reference", level=1)
    add_key_value_table(
        doc,
        [
            ("POST /webhook/incident", "Create or update an incident and run the full agent/governance workflow."),
            ("GET /incidents", "List all incidents."),
            ("GET /incidents/{incident_id}", "Return full lifecycle: incident, agents, governance, tool actions, report, traces, and jobs."),
            ("GET /incidents/{incident_id}/governance", "Return weighted votes, authority, vetoes, rules, and final decision."),
            ("POST /incidents/{incident_id}/execute", "Execute the approved action and store tool results."),
            ("POST /incidents/{incident_id}/execute-async", "Queue execution as a background job."),
            ("GET /incidents/{incident_id}/actions", "Return tool-call history."),
            ("GET /incidents/{incident_id}/report", "Return markdown incident report."),
            ("POST /incidents/{incident_id}/outcome", "Record outcome, update trust, write memory, and propose amendment."),
            ("GET /memory/incidents", "Return institutional memory records."),
            ("GET /constitution", "Return active and historical constitution rules."),
            ("POST /constitution/amend", "Create an active rule."),
            ("POST /constitution/rollback", "Roll back to a previous constitution version."),
            ("GET /traces", "Return global trace feed."),
            ("GET /integrations/status", "Return live/simulated status for GitHub, Discord, Slack, LLM, web search, Groq, OpenAI, and Omium."),
        ],
    )

    doc.add_heading("14. Data Model", level=1)
    add_three_col_table(
        doc,
        ["Table", "What it stores", "Why it matters"],
        [
            ("incidents", "Incident payload, status, timestamps.", "Lifecycle anchor."),
            ("agent_outputs", "Every agent JSON output.", "Traceable institutional positions."),
            ("governance_decisions", "Votes, vetoes, authority, rules, final decision.", "Why execution changed."),
            ("tool_actions", "Tool, action, status, external reference, result JSON.", "Side-effect audit trail."),
            ("reports", "Generated markdown and path.", "Portable incident summary."),
            ("execution_jobs", "Async job status and result.", "Long-running workflow surface."),
            ("outcomes", "Submitted outcome JSON.", "Learning input."),
            ("memory_records", "Pattern, decision, result, lesson.", "Institutional memory."),
            ("constitution_rules", "Versioned rules and statuses.", "Governance mutation history."),
            ("trace_events", "Every meaningful event.", "Observability and Omium narrative."),
        ],
    )

    doc.add_heading("15. Environment and Integrations", level=1)
    add_callout(
        doc,
        "Where to place secrets",
        "Backend secrets belong in backend/.env. Frontend-only variables such as NEXT_PUBLIC_API_BASE_URL belong in frontend/.env.local when needed.",
        fill=BLUE_FILL,
    )
    add_key_value_table(
        doc,
        [
            ("GROQ_API_KEY", "Enables Groq-assisted agent text and optional web-context lookup."),
            ("GITHUB_TOKEN", "Creates live GitHub issues. Needs Issues read/write access for the target repository."),
            ("GITHUB_REPOSITORY", "owner/repo target for issue creation."),
            ("DISCORD_WEBHOOK_URL / SLACK_WEBHOOK_URL", "Sends live incident alerts."),
            ("OMIUM_API_KEY", "Initializes Omium workflow spans and event-level trace forwarding."),
            ("PENTIQ_DB_PATH", "SQLite database path."),
            ("PENTIQ_REPORTS_DIR", "Generated markdown report directory."),
        ],
    )

    doc.add_heading("16. Validation Summary", level=1)
    add_bullets(
        doc,
        [
            "Backend compile check passed with python compileall.",
            "Isolated backend workflow audit passed across webhook, agents, governance, execution, async jobs, actions, report, traces, outcome, memory, amendment, and second run.",
            "A live GitHub 403 edge was found and fixed so failed GitHub issue creation no longer crashes execution.",
            "Frontend build passed earlier after the responsive overflow fix.",
            "Responsive sweep previously checked major pages at desktop, tablet, and mobile widths with zero horizontal scroll failures.",
        ],
    )

    doc.add_heading("17. Limitations and Future Work", level=1)
    add_bullets(
        doc,
        [
            "GitHub live issue creation depends on token permissions and repository issue settings.",
            "Omium dashboard visibility depends on real key and project setup.",
            "Current async execution uses FastAPI background tasks for hackathon speed; production deployment should use a durable queue such as Celery, RQ, or a workflow engine.",
            "Rollback itself is intentionally not destructive in the demo. A production version should integrate with deployment tooling behind stricter approval policies.",
            "Additional future agents could represent Security, Cost, Customer Impact, and Compliance.",
        ],
    )

    doc.add_heading("18. Final Pitch", level=1)
    add_callout(
        doc,
        "Closing pitch",
        "Most autonomous agents only ask: what should I do next? Pentiq asks: who should be trusted to decide, under what rules, and how should those rules evolve after the outcome?",
        fill=GREEN_FILL,
    )

    output = DOCS / "Pentiq_Detailed_Project_Report.docx"
    doc.save(output)
    return output


def build_three_minute_demo_doc() -> Path:
    doc = setup_document(
        "Pentiq 3-Minute Demo Script",
        "A compact run of show for judges: trigger, govern, act, learn, improve.",
        "3-Minute Demo Script",
    )
    add_callout(
        doc,
        "Demo promise",
        "In three minutes, prove that disagreement changes execution and learning changes the next decision.",
        fill=GREEN_FILL,
    )

    doc.add_heading("Pre-Demo Setup", level=1)
    add_bullets(
        doc,
        [
            "Backend running on localhost:8000 and frontend on localhost:3000.",
            "Dashboard open before recording starts.",
            "Use a fresh incident ID if live tool actions need to run again.",
            "Optional: keep GitHub, Discord/Slack, and Omium tabs ready if showing live side effects.",
        ],
    )

    doc.add_heading("Three-Minute Script", level=1)
    add_three_col_table(
        doc,
        ["Time", "Screen", "Narration and action"],
        [
            ("0:00-0:20", "Dashboard", "Autonomous incident response can be dangerous when one agent acts too quickly. Pentiq makes AI agents govern one another before operational side effects happen."),
            ("0:20-0:45", "Trigger INC-142", "Click Trigger INC-142. Show payment-api, high severity, 950ms latency, and deploy_142. This webhook starts the autonomous workflow."),
            ("0:45-1:25", "Governance graph + agent cards", "Planner proposes rollback. Risk dissents. Reliability requires a safety gate. Governance weighs authority, rules, and vetoes. Point to diagnostics_first and rollback blocked."),
            ("1:25-1:55", "Execute + Tool Actions", "Click Execute. Show GitHub/webhook/report actions. If a live tool fails, show it is recorded as a failed tool action rather than crashing the workflow."),
            ("1:55-2:30", "Learn + Constitution", "Click Learn. Explain outcome feedback: Risk and Reliability were correct, Planner was too aggressive. Show trust changes and new constitutional rule."),
            ("2:30-3:00", "Second Run + close", "Click Second Run. Show the learned rule triggering and safer behavior. Close: Pentiq does not just automate incident response; it learns how to govern automation itself."),
        ],
    )

    doc.add_heading("Fast Navigation Checklist", level=1)
    add_numbered(
        doc,
        [
            "Dashboard: start with status badges and governance graph visible.",
            "Click Trigger INC-142.",
            "Point to Risk veto and Reliability gate.",
            "Point to Governance Decision: diagnostics_first.",
            "Click Execute and show Tool Actions / Report.",
            "Click Learn and show trust or constitution updates.",
            "Click Second Run and show learned rule / safer weighted vote.",
            "End on the closing line.",
        ],
    )

    doc.add_heading("Do Not Linger On", level=1)
    add_bullets(
        doc,
        [
            "Long JSON payloads. Mention them only as webhook proof.",
            "Every API endpoint. The report can hold the details.",
            "Styling details unless judges ask. The core win is governance.",
            "Debugging live integration permissions. Frame failures as traceable tool outcomes and continue.",
        ],
    )

    doc.add_heading("Backup Commands", level=1)
    add_code_block(
        doc,
        "curl http://localhost:8000/integrations/status\n\n"
        "curl -X POST http://localhost:8000/webhook/incident \\\n"
        "  -H \"Content-Type: application/json\" \\\n"
        "  -d '{\"incident_id\":\"INC-142\",\"service\":\"payment-api\",\"severity\":\"high\",\"symptom\":\"latency spike after deployment\",\"latency_ms\":950,\"deployment_id\":\"deploy_142\"}'\n\n"
        "curl -X POST http://localhost:8000/incidents/INC-142/execute",
    )

    output = DOCS / "Pentiq_3_Minute_Demo_Script.docx"
    doc.save(output)
    return output


def write_three_minute_markdown() -> Path:
    output = DOCS / "Pentiq_3_Minute_Demo_Script.md"
    output.write_text(
        """# Pentiq 3-Minute Demo Script

## Goal
Prove two things fast: agent disagreement changes execution, and outcome learning changes the next decision.

## Run Of Show

### 0:00-0:20 - Problem
Autonomous incident response can be dangerous when one agent acts too quickly. Pentiq makes AI agents govern one another before operational side effects happen.

### 0:20-0:45 - Trigger
On the Dashboard, click **Trigger INC-142**. Show payment-api, high severity, 950ms latency, and deploy_142.

### 0:45-1:25 - Governance
Show the graph and agent cards. Planner proposes rollback. Risk dissents. Reliability requires a safety gate. Governance weighs authority, rules, and vetoes. Point to **diagnostics_first** and **rollback blocked**.

### 1:25-1:55 - Execution
Click **Execute**. Show tool actions and report generation. If GitHub fails live, say: Pentiq records the failed tool action instead of hiding or crashing the workflow.

### 1:55-2:30 - Learning
Click **Learn**. Show Risk and Reliability trust increasing, Planner trust decreasing, and a new constitutional rule becoming active.

### 2:30-3:00 - Second Run
Click **Second Run**. Show the learned rule triggering and the safer path being selected.

## Closing Line
Pentiq does not just automate incident response. It learns how to govern automation itself.
""",
        encoding="utf-8",
    )
    return output


if __name__ == "__main__":
    print(build_detailed_report())
    print(build_three_minute_demo_doc())
    print(write_three_minute_markdown())
