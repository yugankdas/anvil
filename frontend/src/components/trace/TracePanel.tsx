"use client";

import { TraceEvent } from "@/types";
import { format } from "date-fns";
import { useEffect, useRef } from "react";
import { cn } from "@/lib/utils";

interface TracePanelProps {
  events: TraceEvent[];
}

export function TracePanel({ events }: TracePanelProps) {
  const endRef = useRef<HTMLDivElement>(null);

  useEffect(() => {
    endRef.current?.scrollIntoView({ behavior: "smooth" });
  }, [events]);

  return (
    <div className="flex-1 overflow-y-auto font-mono text-xs flex flex-col gap-2">
      {events.map((event, idx) => {
        let actorColor = "text-text-secondary";
        if (event.actor === "System") actorColor = "text-cyan";
        else if (event.actor === "Risk" || event.actor === "Governance") actorColor = "text-amber";
        else if (event.actor === "Executor") actorColor = "text-green";

        return (
          <div key={idx} className="flex gap-3 p-2 hover:bg-background transition-colors neo-border">
            <div className="text-text-secondary shrink-0">
              {event.created_at ? format(new Date(event.created_at), "HH:mm:ss.SSS") : "---"}
            </div>
            <div className={cn("font-bold uppercase w-20 shrink-0", actorColor)}>
              [{event.actor}]
            </div>
            <div className="text-text-primary break-all">
              {event.message}
            </div>
          </div>
        );
      })}
      <div ref={endRef} />
    </div>
  );
}
