"use client";

import { AgentOutput } from "@/types";
import { DecisionBlock } from "./DecisionBlock";
import { motion, AnimatePresence } from "framer-motion";

interface GovernancePanelProps {
  outputs: AgentOutput[];
}

export function GovernancePanel({ outputs }: GovernancePanelProps) {
  if (outputs.length === 0) {
    return (
      <div className="h-full w-full flex items-center justify-center text-text-secondary font-mono text-sm uppercase tracking-widest">
        Awaiting Incident...
      </div>
    );
  }

  return (
    <div className="h-full w-full flex flex-col p-8 overflow-y-auto">
      <h2 className="text-sm font-bold text-text-secondary uppercase tracking-widest mb-8 border-b border-border pb-4">
        Governance Decision Theater
      </h2>
      
      <div className="max-w-3xl mx-auto w-full relative">
        {/* Connecting line */}
        <div className="absolute left-6 top-0 bottom-0 w-px bg-border -z-10" />
        
        <AnimatePresence>
          {outputs.map((output, idx) => (
            <motion.div 
              key={idx}
              layout
              initial={{ opacity: 0, x: -20 }}
              animate={{ opacity: 1, x: 0 }}
              transition={{ delay: 0.1 }}
            >
              <DecisionBlock output={output} />
            </motion.div>
          ))}
        </AnimatePresence>
      </div>
    </div>
  );
}
