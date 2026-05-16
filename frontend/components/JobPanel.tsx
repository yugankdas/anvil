"use client"

import { motion } from "framer-motion"
import { TimerReset } from "lucide-react"
import { StatusBadge } from "./StatusBadge"

type JobPanelProps = {
  jobs?: Record<string, any>[]
}

export function JobPanel({ jobs = [] }: JobPanelProps) {
  return (
    <motion.section
      initial={{ opacity: 0, y: 14 }}
      animate={{ opacity: 1, y: 0 }}
      transition={{ duration: 0.36, ease: [0.22, 1, 0.36, 1] }}
      className="panel p-4"
    >
      <div className="mb-4 flex items-center gap-2">
        <TimerReset size={18} strokeWidth={3} />
        <h2 className="font-mono text-sm font-black uppercase text-paper/55">Async Jobs</h2>
      </div>
      <div className="space-y-2">
        {jobs.map((job) => (
          <div key={job.job_id} className="border-2 border-paper/20 bg-panel2 p-3">
            <div className="flex items-center justify-between gap-3">
              <p className="font-mono text-xs font-black uppercase">{job.job_id}</p>
              <StatusBadge label={job.status} tone={job.status === "completed" ? "ok" : job.status === "failed" ? "danger" : "warn"} />
            </div>
            <p className="mt-2 font-mono text-xs text-paper/45">{job.job_type}</p>
          </div>
        ))}
        {!jobs.length ? <p className="text-sm text-paper/60">Async execution jobs appear here.</p> : null}
      </div>
    </motion.section>
  )
}
