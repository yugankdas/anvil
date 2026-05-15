"use client";

import { useEffect, useState } from "react";
import { AgentState, AgentOutput, TraceEvent } from "@/types";

export function useWebSocket() {
  const [connected, setConnected] = useState(false);
  const [realtimeOutputs, setRealtimeOutputs] = useState<AgentOutput[]>([]);
  const [realtimeEvents, setRealtimeEvents] = useState<TraceEvent[]>([]);
  const [activeAgents, setActiveAgents] = useState<Record<string, string>>({});
  const [incidentStatus, setIncidentStatus] = useState<string>("DETECTED");

  useEffect(() => {
    const ws = new WebSocket("ws://localhost:8000/ws");

    ws.onopen = () => {
      console.log("WebSocket connected");
      setConnected(true);
    };

    ws.onmessage = (event) => {
      const data = JSON.parse(event.data);
      
      if (data.type === "agent_state") {
        setActiveAgents(prev => ({
          ...prev,
          [data.payload.agent]: data.payload.status
        }));
      } else if (data.type === "agent_output") {
        setRealtimeOutputs(prev => [...prev, data.payload]);
      } else if (data.type === "trace_event") {
        setRealtimeEvents(prev => [...prev, data.payload]);
      } else if (data.type === "incident_update") {
        setIncidentStatus(data.payload.status);
        if (data.payload.status === "PROCESSING") {
          // Clear previous outputs on new incident start
          setRealtimeOutputs([]);
          setRealtimeEvents([]);
        }
      }
    };

    ws.onclose = () => {
      console.log("WebSocket disconnected");
      setConnected(false);
    };

    return () => {
      ws.close();
    };
  }, []);

  return { connected, realtimeOutputs, realtimeEvents, activeAgents, incidentStatus };
}
