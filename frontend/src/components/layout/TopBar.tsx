"use client";

import { useEffect, useState } from "react";
import { format } from "date-fns";
import { Activity } from "lucide-react";

export function TopBar() {
  const [time, setTime] = useState<Date | null>(null);
  const [mounted, setMounted] = useState(false);

  useEffect(() => {
    setMounted(true);
    setTime(new Date());
    const interval = setInterval(() => setTime(new Date()), 1000);
    return () => clearInterval(interval);
  }, []);

  return (
    <div className="h-14 border-b border-border bg-background flex items-center justify-between px-6 shrink-0">
      <div className="flex items-center gap-8">
        <div className="flex items-center gap-2">
          <div className="w-4 h-4 bg-cyan animate-pulse-slow neo-border" />
          <span className="font-bold tracking-widest text-lg">PENTIQ</span>
        </div>
        <div className="flex gap-6 text-sm font-semibold text-text-secondary uppercase tracking-wider">
          <span className="text-white">Incident Status</span>
          <span>Workflow</span>
          <span>Constitution</span>
        </div>
      </div>
      
      <div className="flex items-center gap-6">
        <div className="flex items-center gap-2 text-cyan">
          <Activity size={16} />
          <span className="font-bold text-sm tracking-widest">TRACE LIVE</span>
        </div>
        <div className="font-mono text-text-secondary text-sm">
          {mounted && time ? format(time, "HH:mm:ss 'UTC'X") : "---"}
        </div>
      </div>
    </div>
  );
}
