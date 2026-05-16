"use client"

import { useEffect, useState } from "react"
import { ScrollText } from "lucide-react"
import { ConstitutionPanel } from "@/components/ConstitutionPanel"
import { requestJson } from "@/lib/api"

export default function ConstitutionPage() {
  const [constitution, setConstitution] = useState<Record<string, any> | null>(null)

  useEffect(() => {
    requestJson<Record<string, any>>("/constitution").then(setConstitution).catch(() => undefined)
  }, [])

  return (
    <main className="no-x-scroll min-h-screen bg-ink p-5 text-paper">
      <header className="panel mb-5 p-5">
        <div className="flex items-center gap-2">
          <ScrollText size={22} strokeWidth={3} />
          <h1 className="text-3xl font-black uppercase">Constitution</h1>
        </div>
      </header>
      <div className="max-w-4xl">
        <ConstitutionPanel constitution={constitution} />
      </div>
    </main>
  )
}
