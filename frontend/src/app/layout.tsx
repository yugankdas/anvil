import type { Metadata } from "next";
import { spaceGrotesk, jetBrainsMono } from "@/styles/fonts";
import "./globals.css";

export const metadata: Metadata = {
  title: "PENTIQ — Autonomous Governance Runtime",
  description: "Institutional autonomous governance system for operational decision-making.",
};

export default function RootLayout({
  children,
}: Readonly<{
  children: React.ReactNode;
}>) {
  return (
    <html lang="en" className={`${spaceGrotesk.variable} ${jetBrainsMono.variable}`}>
      <body className="h-screen w-screen flex flex-col font-sans">
        {children}
      </body>
    </html>
  );
}
