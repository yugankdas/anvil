import type { Metadata } from "next"
import "./globals.css"

export const metadata: Metadata = {
  title: "Pentiq",
  description: "Self-governing AI for operational decisions."
}

export default function RootLayout({ children }: Readonly<{ children: React.ReactNode }>) {
  return (
    <html lang="en">
      <body>{children}</body>
    </html>
  )
}

