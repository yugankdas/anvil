"use client";

import { motion } from "framer-motion";
import { AgentOutput } from "@/types";
import { cn } from "@/lib/utils";

interface DecisionBlockProps {
  output: AgentOutput;
}

export function DecisionBlock({ output }: DecisionBlockProps) {
  const normalized = output.status.toLowerCase();
  
  let borderColor = "border-border";
  let textColor = "text-text-primary";
  let accentColor = "bg-border";
  
  if (normalized === "dissenting" || normalized === "veto" || normalized === "blocked") {
    borderColor = "border-red";
    textColor = "text-red";
    accentColor = "bg-red";
  } else if (normalized === "approved" || normalized === "executing") {
    borderColor = "border-green";
    textColor = "text-green";
    accentColor = "bg-green";
  } else if (normalized === "modified" || normalized === "proposed") {
    borderColor = "border-cyan";
    textColor = "text-cyan";
    accentColor = "bg-cyan";
  }

  return (
    <motion.div 
      initial={{ opacity: 0, y: 20 }}
      animate={{ opacity: 1, y: 0 }}
      className={cn("neo-card p-5 mb-6 relative pl-6 border-l-4", borderColor)}
    >
      <div className="flex justify-between items-start mb-3">
        <h4 className={cn("font-bold tracking-widest uppercase text-sm", textColor)}>
          {output.agent} {output.status.toUpperCase()}
        </h4>
        <div className="font-mono text-xs text-text-secondary">
          CONFIDENCE: {(output.confidence * 100).toFixed(0)}%
        </div>
      </div>
      
      <div className="mb-4">
        <div className="text-[10px] text-text-secondary uppercase tracking-widest mb-1">Position</div>
        <div className="text-lg font-semibold">{output.position}</div>
      </div>
      
      <div>
        <div className="text-[10px] text-text-secondary uppercase tracking-widest mb-1">Reasoning</div>
        <div className="text-sm text-text-secondary font-mono leading-relaxed bg-background p-3 neo-border border-l-2 border-l-border">
          {output.reasoning_summary}
        </div>
      </div>
    </motion.div>
  );
}
