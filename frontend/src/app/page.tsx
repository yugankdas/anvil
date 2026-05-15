"use client";

import { useEffect, useState } from "react";
import { MainLayout } from "@/components/layout/MainLayout";
import { AgentCard } from "@/components/agents/AgentCard";
import { GovernancePanel } from "@/components/governance/GovernancePanel";
import { TracePanel } from "@/components/trace/TracePanel";
import { TimelinePanel } from "@/components/timeline/TimelinePanel";
import { IncidentSubmit } from "@/components/incidents/IncidentSubmit";
import { getAgentsState } from "@/lib/api";
import { useWebSocket } from "@/hooks/useWebSocket";
import { AgentState } from "@/types";

import { GovernanceGraph } from "@/components/governance/GovernanceGraph";

export default function Home() {
  const { connected, realtimeOutputs, realtimeEvents, activeAgents, incidentStatus } = useWebSocket();
  const [agents, setAgents] = useState<AgentState[]>([]);

  useEffect(() => {
    // Initial fetch
    getAgentsState().then(setAgents).catch(console.error);
  }, []);

  // Merge realtime states into agent list
  const displayAgents = agents.map(agent => ({
    ...agent,
    status: activeAgents[agent.name] || agent.status
  }));

  const leftPanel = (
    <>
      <div className="flex flex-col gap-2">
        {displayAgents.map(agent => (
          <AgentCard key={agent.name} agent={agent} />
        ))}
      </div>
      <IncidentSubmit />
    </>
  );

  const centerPanel = (
    <div className="flex flex-col h-full w-full">
      <div className="h-1/2 border-b border-border relative">
        <GovernanceGraph activeAgents={activeAgents} />
      </div>
      <div className="h-1/2 relative">
        <GovernancePanel outputs={realtimeOutputs} />
      </div>
    </div>
  );

  const rightPanel = (
    <TracePanel events={realtimeEvents} />
  );

  const bottomPanel = (
    <TimelinePanel events={realtimeEvents} />
  );

  return (
    <MainLayout 
      leftPanel={leftPanel}
      centerPanel={centerPanel}
      rightPanel={rightPanel}
      bottomPanel={bottomPanel}
      incidentId={realtimeEvents[0]?.incident_id || null}
    />
  );
}
