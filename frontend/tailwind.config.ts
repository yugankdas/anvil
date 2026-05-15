import type { Config } from "tailwindcss"

const config = {
  darkMode: ["class"],
  content: [
    './pages/**/*.{ts,tsx}',
    './components/**/*.{ts,tsx}',
    './app/**/*.{ts,tsx}',
    './src/**/*.{ts,tsx}',
  ],
  prefix: "",
  theme: {
    extend: {
      colors: {
        background: "var(--bg-primary)",
        panel: "var(--bg-secondary)",
        border: "var(--border)",
        cyan: "var(--accent-cyan)",
        amber: "var(--accent-amber)",
        red: "var(--accent-red)",
        green: "var(--accent-green)",
        purple: "var(--accent-purple)",
      },
      fontFamily: {
        sans: ["var(--font-space-grotesk)"],
        mono: ["var(--font-jetbrains-mono)"],
      },
      animation: {
        "pulse-slow": "pulse 3s cubic-bezier(0.4, 0, 0.6, 1) infinite",
      }
    },
  },
  plugins: [require("tailwindcss-animate")],
} satisfies Config

export default config
