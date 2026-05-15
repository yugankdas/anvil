"use client";

import { TraceEvent } from "@/types";
import { format } from "date-fns";
import { motion } from "framer-motion";

interface TimelinePanelProps {
  events?: TraceEvent[];
}

export function TimelinePanel({ events = [] }: TimelinePanelProps) {
  // Only show key transition events for the timeline
  const keyEvents = events.filter(e => 
    e.event_type === "incident_started" || 
    e.event_type === "agent_decision" ||
    e.event_type === "incident_resolved"
  );

  return (
    <div className="h-full w-full flex flex-col">
      <h2 className="text-xs font-bold text-text-secondary uppercase tracking-widest mb-4">Event Memory Timeline</h2>
      
      <div className="flex-1 flex items-center overflow-x-auto pb-4 px-4">
        {keyEvents.length === 0 ? (
          <div className="text-text-secondary font-mono text-xs uppercase">Awaiting Events...</div>
        ) : (
          <div className="flex items-center">
            {keyEvents.map((event, idx) => (
              <div key={idx} className="flex items-center shrink-0">
                <motion.div 
                  initial={{ scale: 0 }}
                  animate={{ scale: 1 }}
                  className="flex flex-col items-center relative"
                >
                  <div className="text-[10px] text-text-secondary font-mono absolute -top-6 whitespace-nowrap">
                    {event.created_at ? format(new Date(event.created_at), "HH:mm:ss") : ""}
                  </div>
                  
                  <div className="w-4 h-4 bg-background neo-border border-cyan rounded-none flex items-center justify-center relative z-10">
                    <div className="w-2 h-2 bg-cyan animate-pulse" />
                  </div>
                  
                  <div className="text-xs font-bold uppercase mt-4 max-w-[120px] text-center whitespace-normal break-words h-10">
                    {event.actor === "System" ? "DETECTED" : `${event.actor} ${event.event_type === "agent_decision" ? "DECISION" : ""}`}
                  </div>
                </motion.div>
                
                {idx < keyEvents.length - 1 && (
                  <div className="w-24 h-px bg-border mx-2" />
                )}
              </div>
            ))}
          </div>
        )}
      </div>
    </div>
  );
}
