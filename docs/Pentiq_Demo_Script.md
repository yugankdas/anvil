# Pentiq Demo Script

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
