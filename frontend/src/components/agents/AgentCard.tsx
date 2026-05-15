"use client";

import { motion } from "framer-motion";
import { StatusBadge } from "../ui/StatusBadge";
import { AgentState } from "@/types";

interface AgentCardProps {
  agent: AgentState;
}

export function AgentCard({ agent }: AgentCardProps) {
  const isActive = agent.status === "ACTIVE";
  
  return (
    <motion.div 
      className={`neo-card p-4 mb-4 relative overflow-hidden transition-colors ${isActive ? 'border-cyan shadow-[0_0_15px_rgba(93,214,242,0.1)]' : ''}`}
      animate={{
        borderColor: isActive ? "var(--accent-cyan)" : "var(--border)",
      }}
    >
      {/* Active Pulse Background */}
      {isActive && (
        <motion.div 
          className="absolute inset-0 bg-cyan/5"
          animate={{ opacity: [0.5, 1, 0.5] }}
          transition={{ duration: 2, repeat: Infinity, ease: "linear" }}
        />
      )}
      
      <div className="relative z-10">
        <div className="flex justify-between items-start mb-4">
          <h3 className="font-bold text-lg tracking-widest uppercase">{agent.name}</h3>
          <StatusBadge status={agent.status} />
        </div>
        
        <div className="flex justify-between items-end">
          <div>
            <div className="text-[10px] text-text-secondary uppercase tracking-widest mb-1">Trust Score</div>
            <div className="font-mono text-xl">{(agent.trust_score * 100).toFixed(0)}%</div>
          </div>
          
          {/* Trust Meter Visualization */}
          <div className="w-24 h-2 bg-background neo-border overflow-hidden">
            <div 
              className="h-full bg-cyan" 
              style={{ width: `${agent.trust_score * 100}%` }}
            />
          </div>
        </div>
      </div>
    </motion.div>
  );
}
