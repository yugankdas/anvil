"use client"

import "@xyflow/react/dist/style.css"
import { Background, Controls, Edge, Node, ReactFlow } from "@xyflow/react"
import { motion } from "framer-motion"

type GovernanceGraphProps = {
  governance?: Record<string, any> | null
}

export function GovernanceGraph({ governance }: GovernanceGraphProps) {
  const vetoed = Boolean(governance?.vetoes?.length)
  const changed = Boolean(governance?.executor_changed_action)
  const compactSteps = [
    { role: "Planner", state: "proposal", tone: "border-paper/35 text-paper" },
    { role: "Risk", state: vetoed ? "veto issued" : "risk scored", tone: vetoed ? "border-red text-red" : "border-paper/35 text-paper" },
    { role: "Reliability", state: "stability gate", tone: "border-lime text-lime" },
    { role: "Governance", state: changed ? "action changed" : "vote counted", tone: "border-lime text-lime" },
    { role: "Executor", state: governance?.execution_allowed ? "approved path" : "held", tone: "border-paper/35 text-paper" }
  ]

  const nodes: Node[] = [
    { id: "planner", position: { x: 0, y: 80 }, data: { label: "Planner" }, type: "default" },
    { id: "risk", position: { x: 220, y: 0 }, data: { label: "Risk" }, type: "default" },
    { id: "reliability", position: { x: 220, y: 160 }, data: { label: "Reliability" }, type: "default" },
    { id: "governance", position: { x: 460, y: 80 }, data: { label: "Governance" }, type: "default" },
    { id: "executor", position: { x: 700, y: 80 }, data: { label: "Executor" }, type: "default" }
  ]

  const edges: Edge[] = [
    {
      id: "planner-risk",
      source: "planner",
      target: "risk",
      label: "proposal",
      style: { stroke: "#E2E0D4" }
    },
    {
      id: "risk-gov",
      source: "risk",
      target: "governance",
      label: vetoed ? "veto" : "risk score",
      style: { stroke: vetoed ? "#FF4444" : "#E2E0D4" }
    },
    {
      id: "reliability-gov",
      source: "reliability",
      target: "governance",
      label: "stability",
      style: { stroke: "#C8F135" }
    },
    {
      id: "gov-exec",
      source: "governance",
      target: "executor",
      label: changed ? "changed action" : "approved",
      style: { stroke: changed ? "#C8F135" : "#E2E0D4" }
    }
  ]

  return (
    <motion.section
      initial={{ opacity: 0, y: 16 }}
      animate={{ opacity: 1, y: 0 }}
      transition={{ duration: 0.42, ease: [0.22, 1, 0.36, 1] }}
      className="panel p-3 xl:h-[360px]"
    >
      <div className="mb-2 flex flex-col gap-2 px-1 sm:flex-row sm:items-center sm:justify-between">
        <h2 className="font-mono text-sm font-black uppercase text-paper/55">Governance Graph</h2>
        <span className="w-fit max-w-full overflow-wrap-anywhere border-2 border-lime px-2 py-1 font-mono text-xs font-black uppercase text-lime">
          {governance?.decision || "pending"}
        </span>
      </div>
      <div className="grid gap-2 border-2 border-paper/25 bg-ink p-3 xl:hidden">
        {compactSteps.map((step, index) => (
          <motion.div
            key={step.role}
            initial={{ opacity: 0, x: -8 }}
            animate={{ opacity: 1, x: 0 }}
            transition={{ duration: 0.28, delay: index * 0.04, ease: [0.22, 1, 0.36, 1] }}
            className={`grid grid-cols-[minmax(0,1fr)_auto] items-center gap-3 border-2 bg-steel/40 p-3 ${step.tone}`}
          >
            <div className="min-w-0">
              <p className="overflow-wrap-anywhere font-mono text-xs font-black uppercase tracking-[0.18em] text-paper/45">
                {String(index + 1).padStart(2, "0")}
              </p>
              <p className="overflow-wrap-anywhere text-lg font-black uppercase leading-tight">{step.role}</p>
            </div>
            <span className="max-w-[9rem] overflow-wrap-anywhere text-right font-mono text-xs font-black uppercase text-paper/60">
              {step.state}
            </span>
          </motion.div>
        ))}
      </div>
      <div className="hidden h-[300px] overflow-hidden border-2 border-paper/40 xl:block">
        <ReactFlow
          nodes={nodes}
          edges={edges}
          fitView
          fitViewOptions={{ padding: 0.22 }}
          nodesDraggable={false}
          nodesConnectable={false}
          proOptions={{ hideAttribution: true }}
        >
          <Background color="#E2E0D4" gap={24} size={1} />
          <Controls showInteractive={false} />
        </ReactFlow>
      </div>
    </motion.section>
  )
}
