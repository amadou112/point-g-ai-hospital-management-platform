"use client";

import { motion } from "framer-motion";
import { useTranslations } from "next-intl";
import { cn } from "@/lib/utils";
import type { Bed } from "@/types/bed";

const STATUS_STYLES: Record<string, string> = {
  available: "border-success/30 bg-success/5 hover:border-success/60 hover:bg-success/10",
  occupied: "border-primary/30 bg-primary/5 hover:border-primary/60 hover:bg-primary/10",
  cleaning: "border-warning/30 bg-warning/5",
  maintenance: "border-muted-foreground/20 bg-muted/40",
  reserved: "border-accent-foreground/20 bg-accent/40",
};

const STATUS_DOT: Record<string, string> = {
  available: "bg-success",
  occupied: "bg-primary",
  cleaning: "bg-warning",
  maintenance: "bg-muted-foreground",
  reserved: "bg-accent-foreground",
};

export function BedCard({ bed, onClick }: { bed: Bed; onClick: () => void }) {
  const t = useTranslations("beds");
  const interactive = bed.status === "available" || bed.status === "occupied";

  return (
    <motion.button
      type="button"
      onClick={interactive ? onClick : undefined}
      whileHover={interactive ? { y: -2 } : undefined}
      whileTap={interactive ? { scale: 0.98 } : undefined}
      className={cn(
        "flex flex-col gap-1.5 rounded-lg border p-3 text-left shadow-soft transition-colors",
        STATUS_STYLES[bed.status],
        interactive ? "cursor-pointer" : "cursor-default opacity-70",
      )}
    >
      <div className="flex items-center justify-between gap-2">
        <span className="font-mono text-xs font-semibold">{bed.bed_number}</span>
        <span className={cn("h-2 w-2 shrink-0 rounded-full", STATUS_DOT[bed.status])} />
      </div>
      <span className="text-[11px] text-muted-foreground">{t(`status.${bed.status}`)}</span>
      {bed.current_patient && (
        <span className="truncate text-xs font-medium">
          {bed.current_patient.first_name} {bed.current_patient.last_name}
        </span>
      )}
    </motion.button>
  );
}
