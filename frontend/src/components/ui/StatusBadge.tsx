import { cn } from "@/lib/utils";

interface StatusBadgeProps {
  status: string;
  className?: string;
}

export function StatusBadge({ status, className }: StatusBadgeProps) {
  const normalized = status.toLowerCase();
  
  let colorClass = "bg-border text-text-secondary"; // Default IDLE
  
  if (normalized === "active" || normalized === "processing" || normalized === "executing") {
    colorClass = "bg-cyan/20 text-cyan border border-cyan/50";
  } else if (normalized === "dissenting" || normalized === "veto" || normalized === "blocked") {
    colorClass = "bg-red/20 text-red border border-red/50";
  } else if (normalized === "approved" || normalized === "resolved") {
    colorClass = "bg-green/20 text-green border border-green/50";
  } else if (normalized === "modified" || normalized === "decided") {
    colorClass = "bg-amber/20 text-amber border border-amber/50";
  }

  return (
    <span className={cn(
      "px-2 py-0.5 text-[10px] font-bold uppercase tracking-widest neo-border",
      colorClass,
      className
    )}>
      {status}
    </span>
  );
}
