"use client"

import { motion } from "framer-motion"
import { FileText } from "lucide-react"

type ReportPreviewProps = {
  report?: Record<string, any> | null
}

export function ReportPreview({ report }: ReportPreviewProps) {
  return (
    <motion.section
      initial={{ opacity: 0, y: 14 }}
      animate={{ opacity: 1, y: 0 }}
      transition={{ duration: 0.36, ease: [0.22, 1, 0.36, 1] }}
      className="panel p-4"
    >
      <div className="mb-4 flex items-center gap-2">
        <FileText size={18} strokeWidth={3} />
        <h2 className="font-mono text-sm font-black uppercase text-paper/55">Report Preview</h2>
      </div>
      {report?.markdown ? (
        <pre className="max-h-80 overflow-auto whitespace-pre-wrap border-2 border-paper/20 bg-ink p-3 text-xs leading-5 text-paper/80">
          {report.markdown}
        </pre>
      ) : (
        <p className="text-sm text-paper/60">Generated incident report appears after execution.</p>
      )}
    </motion.section>
  )
}
