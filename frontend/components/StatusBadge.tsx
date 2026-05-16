"use client"

import { motion } from "framer-motion"
import { AlertTriangle, CheckCircle2, CircleDashed, Gavel, ShieldAlert } from "lucide-react"

type StatusBadgeProps = {
  label: string
  tone?: "ok" | "warn" | "danger" | "neutral" | "cyan"
}

const toneClasses = {
  ok: "border-lime bg-lime text-ink",
  warn: "border-amber bg-amber text-ink",
  danger: "border-redline bg-redline text-ink",
  neutral: "border-paper bg-panel text-paper",
  cyan: "border-cyan bg-cyan text-ink"
}

export function StatusBadge({ label, tone = "neutral" }: StatusBadgeProps) {
  const Icon =
    tone === "danger" ? ShieldAlert : tone === "warn" ? AlertTriangle : tone === "ok" ? CheckCircle2 : tone === "cyan" ? Gavel : CircleDashed

  return (
    <motion.span
      initial={{ opacity: 0, y: 6 }}
      animate={{ opacity: 1, y: 0 }}
      transition={{ duration: 0.28, ease: [0.22, 1, 0.36, 1] }}
      className={`inline-flex items-center gap-1.5 border-2 px-2.5 py-1 font-mono text-xs font-black uppercase ${toneClasses[tone]}`}
    >
      <Icon size={14} strokeWidth={3} />
      {label}
    </motion.span>
  )
}
