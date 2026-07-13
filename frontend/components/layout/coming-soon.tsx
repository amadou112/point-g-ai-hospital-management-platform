"use client";

import { Construction } from "lucide-react";
import { motion } from "framer-motion";
import { useTranslations } from "next-intl";

export function ComingSoon({
  moduleKey,
  phaseKey,
}: {
  moduleKey: string;
  phaseKey: string;
}) {
  const tNav = useTranslations("nav");
  const tPhases = useTranslations("phases");
  const t = useTranslations("comingSoon");

  return (
    <motion.div
      initial={{ opacity: 0, y: 12 }}
      animate={{ opacity: 1, y: 0 }}
      transition={{ duration: 0.4, ease: [0.22, 1, 0.36, 1] }}
      className="relative flex flex-1 flex-col items-center justify-center gap-3 overflow-hidden rounded-lg border border-dashed p-16 text-center"
    >
      <div className="absolute inset-0 bg-dot-grid text-muted-foreground/[0.06]" />
      <div className="relative flex flex-col items-center gap-3 text-muted-foreground">
        <div className="flex h-14 w-14 items-center justify-center rounded-2xl bg-primary/10">
          <Construction className="h-7 w-7 text-primary" />
        </div>
        <h2 className="text-display text-lg text-foreground">
          {/* eslint-disable-next-line @typescript-eslint/no-explicit-any */}
          {tNav(moduleKey as any)}
        </h2>
        <p className="max-w-md text-sm">
          {/* eslint-disable-next-line @typescript-eslint/no-explicit-any */}
          {t("notBuilt", { phase: tPhases(phaseKey as any) })}
        </p>
      </div>
    </motion.div>
  );
}
