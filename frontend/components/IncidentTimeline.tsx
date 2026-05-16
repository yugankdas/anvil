"use client"

import { motion } from "framer-motion"
import { GitBranch } from "lucide-react"

type TimelineProps = {
  events: Record<string, any>[]
}

export function IncidentTimeline({ events }: TimelineProps) {
  return (
    <motion.section
      initial={{ opacity: 0, y: 14 }}
      animate={{ opacity: 1, y: 0 }}
      transition={{ duration: 0.36, ease: [0.22, 1, 0.36, 1] }}
      className="panel p-4"
    >
      <div className="mb-4 flex items-center gap-2">
        <GitBranch size={18} strokeWidth={3} />
        <h2 className="font-mono text-sm font-black uppercase text-paper/55">Timeline</h2>
      </div>
      <div className="space-y-3">
        {events.slice(0, 8).map((event, index) => (
          <div key={event.event_id || index} className="grid grid-cols-[28px_1fr] gap-3">
            <div className="flex flex-col items-center">
              <span className="h-4 w-4 border-2 border-lime bg-lime" />
              {index < events.length - 1 ? <span className="h-full min-h-8 w-0.5 bg-paper/35" /> : null}
            </div>
            <div className="pb-2">
              <p className="font-mono text-xs font-black uppercase text-paper/45">{event.actor || event.event_type}</p>
              <p className="text-sm text-paper">{event.message}</p>
            </div>
          </div>
        ))}
      </div>
    </motion.section>
  )
}
