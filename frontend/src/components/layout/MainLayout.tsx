"use client";

import { ReactNode } from "react";
import { TopBar } from "./TopBar";
import { TimelinePanel } from "../timeline/TimelinePanel";

interface MainLayoutProps {
  leftPanel: ReactNode;
  centerPanel: ReactNode;
  rightPanel: ReactNode;
  bottomPanel?: ReactNode;
  incidentId: string | null;
}

export function MainLayout({ leftPanel, centerPanel, rightPanel, bottomPanel, incidentId }: MainLayoutProps) {
  return (
    <div className="flex flex-col h-screen w-full bg-background overflow-hidden">
      <TopBar />
      
      <div className="flex-1 flex overflow-hidden">
        {/* Left Panel: Institutional State */}
        <div className="w-80 border-r border-border bg-panel flex flex-col p-4 overflow-y-auto">
          <h2 className="text-xs font-bold text-text-secondary uppercase tracking-widest mb-6">Institutional State</h2>
          {leftPanel}
        </div>
        
        {/* Center Panel: Governance Decision Theater */}
        <div className="flex-1 bg-background flex flex-col relative overflow-hidden">
          {centerPanel}
        </div>
        
        {/* Right Panel: Live Trace Observatory */}
        <div className="w-96 border-l border-border bg-panel flex flex-col p-4 overflow-hidden">
          <h2 className="text-xs font-bold text-text-secondary uppercase tracking-widest mb-6 flex justify-between">
            <span>Live Trace</span>
            <span className="text-cyan font-mono">{incidentId || "AWAITING INCIDENT"}</span>
          </h2>
          {rightPanel}
        </div>
      </div>
      
      {/* Bottom Panel: Timeline */}
      <div className="h-48 border-t border-border bg-panel p-4 overflow-hidden">
        {bottomPanel}
      </div>
    </div>
  );
}
