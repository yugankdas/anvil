"use client"

import { Pie, PieChart, ResponsiveContainer, Cell } from "recharts"
import { motion } from "framer-motion"

type VoteChartProps = {
  votes?: Record<string, number>
}

const colors = ["#C8F135", "#E2E0D4", "#6F6C64", "#FF4444"]

export function VoteChart({ votes }: VoteChartProps) {
  const data = Object.entries(votes || {}).map(([name, value]) => ({
    name,
    value: Math.round(value * 100)
  }))

  return (
    <motion.section
      initial={{ opacity: 0, y: 16 }}
      animate={{ opacity: 1, y: 0 }}
      transition={{ duration: 0.42, ease: [0.22, 1, 0.36, 1] }}
      className="panel p-4"
    >
      <h2 className="mb-4 font-mono text-sm font-black uppercase text-paper/55">Voting Summary</h2>
      <div className="grid gap-4 sm:grid-cols-[160px_1fr]">
        <div className="h-40">
          <ResponsiveContainer width="100%" height="100%">
            <PieChart>
              <Pie data={data} dataKey="value" nameKey="name" innerRadius={42} outerRadius={70} stroke="#0A0A0A" strokeWidth={3}>
                {data.map((entry, index) => (
                  <Cell key={entry.name} fill={colors[index % colors.length]} />
                ))}
              </Pie>
            </PieChart>
          </ResponsiveContainer>
        </div>
        <div className="space-y-2">
          {data.map((entry, index) => (
            <div key={entry.name} className="flex items-center justify-between border-2 border-paper/20 bg-panel2 p-2 text-sm">
              <span className="flex items-center gap-2 font-mono font-black uppercase">
                <span className="h-3 w-3 border-2 border-ink" style={{ background: colors[index % colors.length] }} />
                {entry.name}
              </span>
              <span className="font-mono font-black">{entry.value}%</span>
            </div>
          ))}
          {!data.length ? <p className="text-sm text-paper/60">Votes appear after governance runs.</p> : null}
        </div>
      </div>
    </motion.section>
  )
}
