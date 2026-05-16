import type { Config } from "tailwindcss"

const config: Config = {
  content: [
    "./app/**/*.{js,ts,jsx,tsx,mdx}",
    "./components/**/*.{js,ts,jsx,tsx,mdx}"
  ],
  theme: {
    extend: {
      colors: {
        ink: "#0A0A0A",
        panel: "#111111",
        panel2: "#1A1A1A",
        paper: "#E2E0D4",
        lime: "#C8F135",
        cyan: "#C8F135",
        amber: "#E2E0D4",
        redline: "#FF4444",
        muted: "#6F6C64"
      },
      boxShadow: {
        brutal: "0 0 0 1px rgba(226, 224, 212, 0.10)"
      },
      fontFamily: {
        sans: ["Space Grotesk", "Inter", "Arial", "sans-serif"],
        mono: ["JetBrains Mono", "SFMono-Regular", "Consolas", "monospace"]
      }
    }
  },
  plugins: []
}

export default config
