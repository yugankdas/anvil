"use client";

import { useCallback, useEffect } from 'react';
import {
  ReactFlow,
  MiniMap,
  Controls,
  Background,
  useNodesState,
  useEdgesState,
  addEdge,
  BackgroundVariant
} from '@xyflow/react';
import '@xyflow/react/dist/style.css';

const initialNodes = [
  { id: '1', position: { x: 50, y: 50 }, data: { label: 'Incident Webhook' }, type: 'input' },
  { id: '2', position: { x: 50, y: 150 }, data: { label: 'Planner Agent' } },
  { id: '3', position: { x: 50, y: 250 }, data: { label: 'Risk Agent' } },
  { id: '4', position: { x: 50, y: 350 }, data: { label: 'Reliability Agent' } },
  { id: '5', position: { x: 50, y: 450 }, data: { label: 'Governance Agent' } },
  { id: '6', position: { x: 50, y: 550 }, data: { label: 'Executor Agent' }, type: 'output' },
];

const initialEdges = [
  { id: 'e1-2', source: '1', target: '2', animated: true, style: { stroke: 'var(--accent-cyan)' } },
  { id: 'e2-3', source: '2', target: '3', animated: true, style: { stroke: 'var(--accent-cyan)' } },
  { id: 'e3-4', source: '3', target: '4', animated: true, style: { stroke: 'var(--accent-cyan)' } },
  { id: 'e4-5', source: '4', target: '5', animated: true, style: { stroke: 'var(--accent-cyan)' } },
  { id: 'e5-6', source: '5', target: '6', animated: true, style: { stroke: 'var(--accent-cyan)' } },
];

interface GovernanceGraphProps {
  activeAgents?: Record<string, string>;
}

export function GovernanceGraph({ activeAgents = {} }: GovernanceGraphProps) {
  const [nodes, setNodes, onNodesChange] = useNodesState(initialNodes);
  const [edges, setEdges, onEdgesChange] = useEdgesState(initialEdges);

  useEffect(() => {
    setNodes((nds) =>
      nds.map((node) => {
        const agentName = node.data.label as string;
        // The label in the graph includes " Agent" but the activeAgents key is just "Planner", "Risk"
        const key = agentName.replace(" Agent", "");
        const isActive = activeAgents[key] === "ACTIVE";

        return {
          ...node,
          style: {
            ...node.style,
            border: isActive ? "2px solid var(--accent-cyan)" : "1px solid var(--border)",
            backgroundColor: isActive ? "var(--bg-secondary)" : "var(--bg-primary)",
            boxShadow: isActive ? "0 0 15px rgba(93,214,242,0.3)" : "none",
            color: "var(--text-primary)",
            borderRadius: "0",
            padding: "10px",
            textTransform: "uppercase",
            fontWeight: "bold",
            fontSize: "10px",
            letterSpacing: "0.1em"
          },
        };
      })
    );
  }, [activeAgents, setNodes]);

  const onConnect = useCallback(
    (params: any) => setEdges((eds) => addEdge(params, eds)),
    [setEdges]
  );

  return (
    <div style={{ width: '100%', height: '100%' }} className="bg-background">
      <ReactFlow
        nodes={nodes}
        edges={edges}
        onNodesChange={onNodesChange}
        onEdgesChange={onEdgesChange}
        onConnect={onConnect}
        fitView
      >
        <Controls showInteractive={false} className="bg-panel border-border fill-text-primary" />
        <Background variant={BackgroundVariant.Dots} gap={12} size={1} color="var(--border)" />
      </ReactFlow>
    </div>
  );
}
