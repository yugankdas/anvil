from __future__ import annotations

from datetime import date
from pathlib import Path

from docx import Document
from docx.enum.section import WD_SECTION
from docx.enum.table import WD_ALIGN_VERTICAL, WD_TABLE_ALIGNMENT
from docx.enum.text import WD_ALIGN_PARAGRAPH
from docx.oxml import OxmlElement
from docx.oxml.ns import qn
from docx.shared import Inches, Pt, RGBColor


ROOT = Path(__file__).resolve().parents[1]
DOCS = ROOT / "docs"
SCREENSHOT = DOCS / "pentiq-fixed-dashboard-final.png"
TODAY = date.today().strftime("%B %d, %Y")

INK = RGBColor(15, 23, 42)
BLUE = RGBColor(46, 116, 181)
DARK_BLUE = RGBColor(31, 77, 120)
MUTED = RGBColor(86, 96, 110)
LIGHT_FILL = "F2F4F7"
BLUE_FILL = "E8EEF5"
GREEN_FILL = "EAF7D5"
RED_FILL = "FCE4E4"


def set_cell_shading(cell, fill: str) -> None:
    tc_pr = cell._tc.get_or_add_tcPr()
    shd = tc_pr.find(qn("w:shd"))
    if shd is None:
        shd = OxmlElement("w:shd")
        tc_pr.append(shd)
    shd.set(qn("w:fill"), fill)


def set_cell_text(cell, text: str, bold: bool = False, color: RGBColor | None = None) -> None:
    cell.text = ""
    p = cell.paragraphs[0]
    p.paragraph_format.space_after = Pt(0)
    run = p.add_run(text)
    run.bold = bold
    if color:
        run.font.color.rgb = color


def set_table_geometry(table, widths: list[float]) -> None:
    table.alignment = WD_TABLE_ALIGNMENT.CENTER
    table.autofit = False
    for row in table.rows:
        for idx, width in enumerate(widths):
            cell = row.cells[idx]
            cell.width = Inches(width)
            cell.vertical_alignment = WD_ALIGN_VERTICAL.CENTER
            for paragraph in cell.paragraphs:
                paragraph.paragraph_format.space_after = Pt(0)
                paragraph.paragraph_format.line_spacing = 1.1


def add_bottom_border(paragraph, color: str = "2E74B5", size: str = "12") -> None:
    p_pr = paragraph._p.get_or_add_pPr()
    p_bdr = p_pr.find(qn("w:pBdr"))
    if p_bdr is None:
        p_bdr = OxmlElement("w:pBdr")
        p_pr.append(p_bdr)
    bottom = OxmlElement("w:bottom")
    bottom.set(qn("w:val"), "single")
    bottom.set(qn("w:sz"), size)
    bottom.set(qn("w:space"), "1")
    bottom.set(qn("w:color"), color)
    p_bdr.append(bottom)


def setup_document(title: str, subtitle: str, kind: str) -> Document:
    doc = Document()
    section = doc.sections[0]
    section.top_margin = Inches(1)
    section.bottom_margin = Inches(1)
    section.left_margin = Inches(1)
    section.right_margin = Inches(1)
    section.header_distance = Inches(0.492)
    section.footer_distance = Inches(0.492)

    styles = doc.styles
    normal = styles["Normal"]
    normal.font.name = "Calibri"
    normal._element.rPr.rFonts.set(qn("w:ascii"), "Calibri")
    normal._element.rPr.rFonts.set(qn("w:hAnsi"), "Calibri")
    normal.font.size = Pt(11)
    normal.font.color.rgb = INK
    normal.paragraph_format.space_after = Pt(6)
    normal.paragraph_format.line_spacing = 1.1

    styles["Title"].font.name = "Calibri"
    styles["Title"].font.size = Pt(23)
    styles["Title"].font.bold = True
    styles["Title"].font.color.rgb = INK
    styles["Title"].paragraph_format.space_after = Pt(4)

    styles["Subtitle"].font.size = Pt(13)
    styles["Subtitle"].font.color.rgb = MUTED
    styles["Subtitle"].paragraph_format.space_after = Pt(14)

    for name, size, color, before, after in [
        ("Heading 1", 16, BLUE, 16, 8),
        ("Heading 2", 13, BLUE, 12, 6),
        ("Heading 3", 12, DARK_BLUE, 8, 4),
    ]:
        style = styles[name]
        style.font.name = "Calibri"
        style._element.rPr.rFonts.set(qn("w:ascii"), "Calibri")
        style._element.rPr.rFonts.set(qn("w:hAnsi"), "Calibri")
        style.font.size = Pt(size)
        style.font.bold = True
        style.font.color.rgb = color
        style.paragraph_format.space_before = Pt(before)
        style.paragraph_format.space_after = Pt(after)
        style.paragraph_format.keep_with_next = True

    header = section.header.paragraphs[0]
    header.text = f"Pentiq | {kind}"
    header.alignment = WD_ALIGN_PARAGRAPH.RIGHT
    header.runs[0].font.size = Pt(9)
    header.runs[0].font.color.rgb = MUTED

    footer = section.footer.paragraphs[0]
    footer.text = "Pentiq - Autonomous Incident Governance Platform"
    footer.alignment = WD_ALIGN_PARAGRAPH.CENTER
    footer.runs[0].font.size = Pt(9)
    footer.runs[0].font.color.rgb = MUTED

    p = doc.add_paragraph()
    p.paragraph_format.space_before = Pt(8)
    p.paragraph_format.space_after = Pt(2)
    kicker = p.add_run(kind.upper())
    kicker.bold = True
    kicker.font.size = Pt(10)
    kicker.font.color.rgb = BLUE

    title_p = doc.add_paragraph(style="Title")
    title_p.add_run(title)
    subtitle_p = doc.add_paragraph(style="Subtitle")
    subtitle_p.add_run(subtitle)

    meta = doc.add_paragraph()
    meta.paragraph_format.space_after = Pt(12)
    for label, value in [
        ("Date", TODAY),
        ("Category", "Autonomous Multi-Agent Governance Platform"),
        ("Demo Scenario", "Payment API latency after deployment"),
        ("Status", "Hackathon-ready implementation brief"),
    ]:
        r1 = meta.add_run(f"{label}: ")
        r1.bold = True
        meta.add_run(f"{value}\n")
    add_bottom_border(meta)
    return doc


def add_callout(doc: Document, title: str, body: str, fill: str = GREEN_FILL) -> None:
    table = doc.add_table(rows=1, cols=1)
    set_table_geometry(table, [6.3])
    cell = table.cell(0, 0)
    set_cell_shading(cell, fill)
    p = cell.paragraphs[0]
    p.paragraph_format.space_after = Pt(3)
    r = p.add_run(title.upper())
    r.bold = True
    r.font.size = Pt(10)
    r.font.color.rgb = DARK_BLUE
    p2 = cell.add_paragraph()
    p2.paragraph_format.space_after = Pt(0)
    p2.add_run(body)


def add_bullets(doc: Document, items: list[str]) -> None:
    for item in items:
        p = doc.add_paragraph(style="List Bullet")
        p.paragraph_format.space_after = Pt(4)
        p.add_run(item)


def add_numbered(doc: Document, items: list[str]) -> None:
    for item in items:
        p = doc.add_paragraph(style="List Number")
        p.paragraph_format.space_after = Pt(4)
        p.add_run(item)


def add_key_value_table(doc: Document, rows: list[tuple[str, str]], widths=(1.75, 4.55)) -> None:
    table = doc.add_table(rows=1, cols=2)
    table.style = "Table Grid"
    set_table_geometry(table, list(widths))
    hdr = table.rows[0].cells
    set_cell_shading(hdr[0], LIGHT_FILL)
    set_cell_shading(hdr[1], LIGHT_FILL)
    set_cell_text(hdr[0], "Item", bold=True)
    set_cell_text(hdr[1], "Detail", bold=True)
    for label, value in rows:
        cells = table.add_row().cells
        set_cell_text(cells[0], label, bold=True, color=DARK_BLUE)
        set_cell_text(cells[1], value)


def add_feature_table(doc: Document) -> None:
    rows = [
        ("V1", "Core runtime", "Webhook, five agents, SQLite lifecycle, trace events, dashboard data."),
        ("V2", "Governance layer", "Weighted votes, trust scores, vetoes, authority multipliers, rule evaluation."),
        ("V3", "Autonomous execution", "Approved tool actions, GitHub issues, webhook alerts, async jobs, reports."),
        ("V4", "Institutional memory", "Outcomes, trust updates, memory records, constitutional mutation, improved second run."),
        ("V5", "Demo and observability", "Void UI, governance graph, traces, integrations status, documentation and script."),
    ]
    table = doc.add_table(rows=1, cols=3)
    table.style = "Table Grid"
    set_table_geometry(table, [0.65, 1.45, 4.2])
    for idx, text in enumerate(["Version", "Capability", "Implemented behavior"]):
        set_cell_shading(table.rows[0].cells[idx], LIGHT_FILL)
        set_cell_text(table.rows[0].cells[idx], text, bold=True)
    for version, capability, behavior in rows:
        cells = table.add_row().cells
        set_cell_text(cells[0], version, bold=True, color=DARK_BLUE)
        set_cell_text(cells[1], capability, bold=True)
        set_cell_text(cells[2], behavior)


def add_agents_table(doc: Document) -> None:
    rows = [
        ("Planner", "Proposes operational path and workflow.", "Speed and throughput.", "May push rollback too aggressively."),
        ("Risk", "Predicts failure modes and issues dissent.", "Prevent unsafe automation.", "Can veto rollback when risk is high."),
        ("Reliability", "Evaluates stability and dependency safety.", "Preserve reproducibility.", "Can force safe-actions-only."),
        ("Governance", "Calculates votes, authority, rules, and final decision.", "Institutional accountability.", "Can mutate rules after outcomes."),
        ("Executor", "Performs only approved side effects.", "Traceable action.", "Records failures instead of crashing workflow."),
    ]
    table = doc.add_table(rows=1, cols=4)
    table.style = "Table Grid"
    set_table_geometry(table, [1.1, 2.0, 1.5, 1.7])
    for idx, text in enumerate(["Agent", "Role", "Incentive", "Control"]):
        set_cell_shading(table.rows[0].cells[idx], BLUE_FILL)
        set_cell_text(table.rows[0].cells[idx], text, bold=True)
    for row in rows:
        cells = table.add_row().cells
        for idx, text in enumerate(row):
            set_cell_text(cells[idx], text, bold=(idx == 0), color=DARK_BLUE if idx == 0 else None)


def add_screen_flow_table(doc: Document) -> None:
    rows = [
        ("Dashboard", "Open the main dashboard. Show system badges, active incident, governance graph, and agent cards.", "Judges see the whole institution at once."),
        ("Trigger INC-142", "Click Trigger INC-142 or run the webhook command. Watch the incident appear.", "Proves webhook-driven autonomy."),
        ("Governance Graph", "Point to Planner, Risk, Reliability, Governance, Executor flow.", "Makes disagreement visible."),
        ("Agent Cards", "Show Risk and Reliability vetoes, confidence, authority bars.", "Proves agents have conflicting priorities."),
        ("Active Incident Panel", "Show diagnostics_first and rollback blocked.", "Proves disagreement changed execution."),
        ("Execute", "Click Execute. Open Tool Actions and Report sections.", "Proves governed side effects."),
        ("Traces", "Navigate to Traces. Filter mentally by incident event sequence.", "Proves observability and causal chain."),
        ("Learn", "Return to Dashboard and click Learn. Show trust shifts and constitution version.", "Proves institutional memory."),
        ("Second Run", "Click Second Run. Compare authority and learned rule trigger.", "Proves the system changes future behavior."),
    ]
    table = doc.add_table(rows=1, cols=3)
    table.style = "Table Grid"
    set_table_geometry(table, [1.35, 3.2, 1.75])
    for idx, text in enumerate(["Screen / Action", "How to navigate", "Demo impact"]):
        set_cell_shading(table.rows[0].cells[idx], LIGHT_FILL)
        set_cell_text(table.rows[0].cells[idx], text, bold=True)
    for screen, how, impact in rows:
        cells = table.add_row().cells
        set_cell_text(cells[0], screen, bold=True, color=DARK_BLUE)
        set_cell_text(cells[1], how)
        set_cell_text(cells[2], impact)


def build_project_document() -> Path:
    doc = setup_document(
        "Pentiq: Autonomous Incident Governance Platform",
        "A self-governing multi-agent system for safer operational decisions.",
        "Project Document",
    )
    add_callout(
        doc,
        "Core thesis",
        "Pentiq does not just ask what an agent should do next. It asks who should be trusted to decide, under what rules, and how those rules should evolve after outcomes.",
    )

    doc.add_heading("Executive Summary", level=1)
    doc.add_paragraph(
        "Pentiq is an autonomous incident governance platform designed for operational environments where unsafe automation can make failures worse. Instead of letting one agent choose and execute an action, Pentiq routes an incident through specialized institutional agents with different incentives, authority weights, veto privileges, trace logging, and memory."
    )
    doc.add_paragraph(
        "The demo centers on a high-severity payment-api latency incident after a deployment. Planner initially pushes rollback, Risk dissents, Reliability requires a safety gate, Governance blocks rollback and authorizes diagnostics-first execution, and Executor performs only the approved side effects."
    )

    doc.add_heading("Product Identity", level=1)
    add_key_value_table(
        doc,
        [
            ("Product category", "Autonomous Multi-Agent Governance Platform"),
            ("Hackathon vertical", "Autonomous Incident Governance Platform"),
            ("Tagline", "Self-governing AI for operational decisions."),
            ("Primary user", "Operations, SRE, platform, incident response, and AI governance teams."),
            ("Primary outcome", "Traceable, accountable, adaptive automation for operational decisions."),
        ],
    )

    doc.add_heading("Problem", level=1)
    add_bullets(
        doc,
        [
            "Incident automation often optimizes for speed without enough accountability.",
            "A single agent can miss dependency risks, rollback blast radius, or policy constraints.",
            "Tool calls create real side effects, so governance needs to happen before execution.",
            "Post-incident learning is usually manual, slow, and not reflected in future agent authority.",
        ]
    )

    doc.add_heading("Solution Architecture", level=1)
    doc.add_paragraph(
        "Pentiq models automation as an institution. Every incident is stored, evaluated by five agents, governed by weighted authority and rules, executed through approved tools, and later used to update memory and constitutional policy."
    )
    add_agents_table(doc)

    doc.add_heading("Workflow", level=2)
    add_numbered(
        doc,
        [
            "Incident webhook arrives with service, severity, latency, deployment, and symptom data.",
            "Planner proposes an operational path, often optimizing for fast recovery.",
            "Risk evaluates likely failure modes and may issue predictive dissent.",
            "Reliability evaluates system stability and dependency safety.",
            "Governance applies rules, trust scores, context multipliers, vetoes, and weighted votes.",
            "Executor performs only the approved action surface through tool calls.",
            "Outcome evaluation updates trust, memory, and constitutional rules.",
            "A second similar incident behaves differently because institutional state changed.",
        ]
    )

    doc.add_heading("Implemented Version Coverage", level=1)
    add_feature_table(doc)

    doc.add_heading("User Interface", level=1)
    doc.add_paragraph(
        "The frontend uses a dark neo-brutalist institutional dashboard style: black background, bone-white typography, acid-green decision surfaces, red veto indicators, sharp borders, and Space Grotesk / JetBrains Mono typography."
    )
    if SCREENSHOT.exists():
        p = doc.add_paragraph()
        p.alignment = WD_ALIGN_PARAGRAPH.CENTER
        run = p.add_run()
        run.add_picture(str(SCREENSHOT), width=Inches(6.3))
        caption = doc.add_paragraph("Figure 1. Pentiq dashboard showing governance graph, active incident, vetoes, and execution controls.")
        caption.alignment = WD_ALIGN_PARAGRAPH.CENTER
        caption.runs[0].font.size = Pt(9)
        caption.runs[0].font.color.rgb = MUTED

    doc.add_heading("Screens to Navigate for an Impactful Demo", level=1)
    add_screen_flow_table(doc)

    doc.add_heading("Backend API Surface", level=1)
    add_key_value_table(
        doc,
        [
            ("POST /webhook/incident", "Receives incident payload and runs the five-agent governance workflow."),
            ("GET /incidents", "Lists incidents stored in SQLite."),
            ("GET /incidents/{id}", "Returns full lifecycle: incident, agents, governance, tools, report, traces, jobs."),
            ("GET /incidents/{id}/governance", "Returns votes, vetoes, authority, rules, and final decision."),
            ("POST /incidents/{id}/execute", "Runs approved tool actions and report generation."),
            ("POST /incidents/{id}/execute-async", "Queues execution through FastAPI background tasks."),
            ("POST /incidents/{id}/outcome", "Records outcome, updates trust, writes memory, and may amend constitution."),
            ("GET /agents/state", "Shows trust scores, authority weights, context multipliers, veto powers."),
            ("GET /constitution", "Shows active and historical rules."),
            ("GET /traces", "Shows trace events across incidents."),
            ("GET /integrations/status", "Shows GitHub, webhook, Groq/OpenAI, and Omium configuration status."),
        ],
    )

    doc.add_heading("Data and Governance Model", level=1)
    add_bullets(
        doc,
        [
            "Incidents are persisted with status, payload JSON, timestamps, and lifecycle state.",
            "Agent outputs are stored independently so judges can inspect every institutional position.",
            "Governance decisions store weighted votes, vetoes, authority calculations, and rule triggers.",
            "Tool actions store success or failure, mode, external reference, response details, and trace event.",
            "Memory records preserve the outcome pattern, decision, result, and lesson.",
            "Constitution rules are versioned, active or rolled back, and created by system seed or governance agent.",
        ]
    )

    doc.add_heading("Live Integrations", level=1)
    add_key_value_table(
        doc,
        [
            ("Groq", "Optional reasoning enhancement and web-context lookup when AI_AGENT_MODE=assist and AI_WEB_SEARCH=true."),
            ("GitHub", "Creates incident issues when GITHUB_TOKEN and GITHUB_REPOSITORY are configured."),
            ("Discord / Slack", "Sends incident governance alerts when a webhook URL is configured."),
            ("Omium", "Initializes workflow spans and sanitized event spans when OMIUM_API_KEY is configured."),
            ("Fallback behavior", "Missing integrations simulate success. Failed live tool calls are stored as failed actions instead of crashing execution."),
        ],
    )

    doc.add_heading("Environment Placement", level=1)
    add_callout(
        doc,
        "Where .env goes",
        "Place backend secrets in backend/.env. The backend loads that file automatically. Frontend-only variables such as NEXT_PUBLIC_API_BASE_URL belong in frontend/.env.local if an override is needed.",
        fill=BLUE_FILL,
    )

    doc.add_heading("Demo Readiness and Known Caveats", level=1)
    add_bullets(
        doc,
        [
            "The local simulated path validates the full governance story even without external keys.",
            "For live GitHub issue creation, the token must have issue read/write access to the configured repository and Issues must be enabled.",
            "Live Discord or Slack requires a valid incoming webhook URL.",
            "Groq-enhanced agent text is optional; deterministic outputs preserve the demo even if the LLM is disabled.",
            "Omium dashboard visibility depends on a valid Omium API key and project configuration.",
        ]
    )

    doc.add_heading("Closing Pitch", level=1)
    add_callout(
        doc,
        "Final line",
        "Pentiq does not just automate incident response. It learns how to govern automation itself.",
        fill=GREEN_FILL,
    )

    path = DOCS / "Pentiq_Comprehensive_Project_Document.docx"
    doc.save(path)
    return path


def build_demo_script() -> Path:
    doc = setup_document(
        "Pentiq Demo Script",
        "Five-minute run of show and screen navigation guide.",
        "Demo Script",
    )
    add_callout(
        doc,
        "Demo objective",
        "Make judges see that agent disagreement materially changes execution, and that the system learns after the outcome.",
        fill=GREEN_FILL,
    )

    doc.add_heading("Before You Start", level=1)
    add_bullets(
        doc,
        [
            "Run the backend and frontend.",
            "Open the dashboard at http://localhost:3000.",
            "Check /integrations/status if using live GitHub, Discord, Slack, Groq, or Omium.",
            "Use a fresh incident ID if you want live tool calls to run again.",
            "Have GitHub or Discord/Slack open in another tab if you are showing live side effects.",
        ]
    )

    doc.add_heading("Five-Minute Script", level=1)
    segments = [
        ("0:00-0:30", "Problem", "Autonomous systems should not blindly execute operational actions. In incident response, unsafe automation can make failures worse. Pentiq governs autonomous decisions through specialized agents, authority, vetoes, memory, and evolving rules."),
        ("0:30-1:00", "Trigger", "On the Dashboard, click Trigger INC-142 or fire the webhook command. Show payment-api, high severity, latency 950ms, and deploy_142."),
        ("1:00-2:00", "Agent governance", "Show Planner proposing rollback, Risk dissenting, Reliability requiring a safety gate, and Governance calculating diagnostics_first. Point at the graph and agent cards."),
        ("2:00-3:00", "Execution", "Click Execute. Show rollback blocked, diagnostics required first, tool actions recorded, and the incident report generated."),
        ("3:00-4:00", "Learning", "Click Learn. Explain that the outcome shows delayed recovery, Risk was correct, Reliability was correct, and Planner was too aggressive. Show trust changes and constitution version change."),
        ("4:00-5:00", "Improved second run", "Click Second Run. Show Reliability approval is required earlier, Risk carries more weight, the learned rule appears, and the decision remains safer."),
    ]
    table = doc.add_table(rows=1, cols=3)
    table.style = "Table Grid"
    set_table_geometry(table, [1.0, 1.3, 4.0])
    for idx, text in enumerate(["Time", "Beat", "What to say / show"]):
        set_cell_shading(table.rows[0].cells[idx], LIGHT_FILL)
        set_cell_text(table.rows[0].cells[idx], text, bold=True)
    for time, beat, script in segments:
        cells = table.add_row().cells
        set_cell_text(cells[0], time, bold=True, color=DARK_BLUE)
        set_cell_text(cells[1], beat, bold=True)
        set_cell_text(cells[2], script)

    doc.add_heading("Screen Navigation Path", level=1)
    add_numbered(
        doc,
        [
            "Dashboard: start here. Show system status, active incident, governance graph, action buttons, and agent cards.",
            "Trigger INC-142: create the incident from the dashboard button or webhook command.",
            "Governance graph: explain the institutional roles and point out Risk and Reliability constraints.",
            "Agent cards: zoom in verbally on Planner, Risk, Reliability, Governance, and Executor outputs.",
            "Active Incident panel: show decision diagnostics_first and rollback blocked.",
            "Execute button: run approved side effects.",
            "Tool Actions and Report: show GitHub/webhook/report statuses. If GitHub fails live, frame it as traceable tool failure handling rather than silent automation failure.",
            "Traces page: show webhook_received, agent_completed, governance_decision, tool_call_completed or tool_call_failed, report_generated, outcome_evaluated, constitution_amended.",
            "Dashboard Learn button: submit the outcome simulation.",
            "Constitution page: show active rule version and amendment history.",
            "Agents page: show trust changes and authority shifts.",
            "Second Run button: trigger INC-143 and compare behavior.",
        ]
    )

    doc.add_heading("Commands", level=1)
    add_key_value_table(
        doc,
        [
            ("Health", "curl http://localhost:8000/health"),
            ("Integration status", "curl http://localhost:8000/integrations/status"),
            ("Trigger incident", "POST /webhook/incident with INC-142 payment-api payload."),
            ("Execute", "curl -X POST http://localhost:8000/incidents/INC-142/execute"),
            ("Outcome", "POST /incidents/INC-142/outcome with partial_failure and agents_correct risk/reliability."),
            ("Second run", "POST /webhook/incident with INC-143 and latency 910ms."),
        ],
    )

    doc.add_heading("Fallback Lines", level=1)
    add_bullets(
        doc,
        [
            "If GitHub returns a permission error: Pentiq records the failed tool action, preserves the audit trail, and still generates the report. That is the point of governed automation.",
            "If Groq is disabled: deterministic agents still run, because governance-critical behavior is local and reproducible.",
            "If Omium is not visible: use the Traces page to show the same causal chain locally.",
        ]
    )

    doc.add_heading("Closing", level=1)
    add_callout(
        doc,
        "Closing line",
        "Most autonomous agents ask: what should I do next? Pentiq asks: who should be trusted to decide, under what rules, and how should those rules evolve after the outcome?",
        fill=GREEN_FILL,
    )

    path = DOCS / "Pentiq_Demo_Script.docx"
    doc.save(path)
    return path


def write_markdown_script() -> Path:
    path = DOCS / "Pentiq_Demo_Script.md"
    path.write_text(
        """# Pentiq Demo Script

## Objective
Show that agent disagreement changes execution, then show the system learning from outcome feedback.

## Five-Minute Run

### 0:00-0:30 - Problem
Autonomous systems should not blindly execute operational actions. In incident response, unsafe automation can make failures worse. Pentiq governs autonomous decisions through specialized agents, authority, vetoes, memory, and evolving rules.

### 0:30-1:00 - Trigger
Open the Dashboard. Click **Trigger INC-142** or fire the webhook. Show payment-api, high severity, 950ms latency, and deploy_142.

### 1:00-2:00 - Agent Governance
Show Planner proposing rollback, Risk dissenting, Reliability requiring a safety gate, and Governance calculating diagnostics_first.

### 2:00-3:00 - Execution
Click **Execute**. Show rollback blocked, diagnostics required first, tool actions recorded, and incident report generated.

### 3:00-4:00 - Learning
Click **Learn**. Show Risk trust increasing, Reliability trust increasing, Planner trust decreasing, and the constitution version changing.

### 4:00-5:00 - Improved Second Run
Click **Second Run**. Show the learned rule triggering, Risk carrying more authority, and the safer path being selected.

## Screen Navigation
1. Dashboard
2. Trigger INC-142
3. Governance Graph
4. Agent Cards
5. Active Incident
6. Execute
7. Tool Actions and Report
8. Traces
9. Learn
10. Constitution
11. Agents
12. Second Run

## Closing Line
Pentiq does not just automate incident response. It learns how to govern automation itself.
""",
        encoding="utf-8",
    )
    return path


if __name__ == "__main__":
    project = build_project_document()
    script = build_demo_script()
    md_script = write_markdown_script()
    print(project)
    print(script)
    print(md_script)
