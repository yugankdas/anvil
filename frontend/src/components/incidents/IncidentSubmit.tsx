"use client";

import { useState } from "react";
import { submitIncident } from "@/lib/api";

export function IncidentSubmit() {
  const [loading, setLoading] = useState(false);

  const handleSubmit = async (e: React.FormEvent) => {
    e.preventDefault();
    setLoading(true);
    try {
      await submitIncident({
        service: "billing-api",
        severity: "CRITICAL",
        symptom: "503 Service Unavailable, latency spike",
        latency_ms: 5400,
        deployment_id: "dep_9876xyz"
      });
    } catch (err) {
      console.error(err);
    } finally {
      setLoading(false);
    }
  };

  return (
    <div className="neo-card p-4 mt-8">
      <h3 className="text-xs font-bold text-text-secondary uppercase tracking-widest mb-4">Simulate Webhook</h3>
      <form onSubmit={handleSubmit} className="flex flex-col gap-2">
        <button 
          disabled={loading}
          type="submit"
          className="bg-cyan/10 border border-cyan text-cyan px-4 py-2 text-xs font-bold uppercase tracking-widest hover:bg-cyan/20 transition-colors disabled:opacity-50"
        >
          {loading ? "Injecting..." : "Inject Critical Incident"}
        </button>
      </form>
    </div>
  );
}
