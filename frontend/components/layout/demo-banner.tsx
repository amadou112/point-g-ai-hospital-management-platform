"use client";

import { useTranslations } from "next-intl";

export function DemoBanner() {
  const t = useTranslations("common");

  return (
    <div className="w-full bg-warning/90 text-warning-foreground text-xs font-medium tracking-wide text-center py-1 px-4">
      {t("demoBanner")}
    </div>
  );
}
