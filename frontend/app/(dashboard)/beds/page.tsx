"use client";

import { useMemo, useState } from "react";
import { useTranslations } from "next-intl";
import { useBeds } from "@/hooks/use-beds";
import { BedCard } from "@/components/beds/bed-card";
import { AdmitPatientDialog } from "@/components/beds/admit-patient-dialog";
import { BedDetailDialog } from "@/components/beds/bed-detail-dialog";
import { Skeleton } from "@/components/ui/skeleton";
import { PageTransition } from "@/components/motion/page-transition";
import { StaggerContainer, StaggerItem } from "@/components/motion/stagger";
import type { Bed } from "@/types/bed";

const STATUS_LEGEND = ["available", "occupied", "cleaning", "maintenance", "reserved"] as const;
const LEGEND_DOT: Record<string, string> = {
  available: "bg-success",
  occupied: "bg-primary",
  cleaning: "bg-warning",
  maintenance: "bg-muted-foreground",
  reserved: "bg-accent-foreground",
};

export default function BedsPage() {
  const t = useTranslations("beds");
  const { data: beds, isLoading, isError } = useBeds();
  const [admitBed, setAdmitBed] = useState<Bed | null>(null);
  const [detailBed, setDetailBed] = useState<Bed | null>(null);

  const grouped = useMemo(() => {
    const map = new Map<string, Bed[]>();
    for (const bed of beds ?? []) {
      const key = bed.department_name ?? t("unassigned");
      map.set(key, [...(map.get(key) ?? []), bed]);
    }
    return Array.from(map.entries()).sort(([a], [b]) => a.localeCompare(b));
  }, [beds, t]);

  function handleBedClick(bed: Bed) {
    if (bed.status === "available") setAdmitBed(bed);
    else if (bed.status === "occupied") setDetailBed(bed);
  }

  return (
    <PageTransition>
      <div className="flex flex-col gap-6">
        <div className="flex flex-wrap items-center justify-between gap-4">
          <div>
            <h1 className="text-display text-xl">{t("title")}</h1>
            <p className="text-sm text-muted-foreground">{t("subtitle")}</p>
          </div>
          <div className="flex flex-wrap items-center gap-3 text-xs text-muted-foreground">
            {STATUS_LEGEND.map((key) => (
              <span key={key} className="flex items-center gap-1.5">
                <span className={`h-2 w-2 rounded-full ${LEGEND_DOT[key]}`} />
                {t(`status.${key}`)}
              </span>
            ))}
          </div>
        </div>

        {isError && (
          <div className="rounded-md border border-destructive/30 bg-destructive/10 p-4 text-sm text-destructive">
            {t("loadError")}
          </div>
        )}

        {isLoading && (
          <div className="grid grid-cols-2 gap-3 sm:grid-cols-4 md:grid-cols-6 lg:grid-cols-8">
            {Array.from({ length: 24 }).map((_, i) => (
              <Skeleton key={i} className="h-20 w-full" />
            ))}
          </div>
        )}

        {!isLoading &&
          grouped.map(([departmentName, departmentBeds]) => (
            <div key={departmentName} className="flex flex-col gap-3">
              <h2 className="text-sm font-semibold text-muted-foreground">
                {departmentName}{" "}
                <span className="font-normal">
                  ({departmentBeds.filter((b) => b.status === "available").length}/{departmentBeds.length}{" "}
                  {t("available")})
                </span>
              </h2>
              <StaggerContainer className="grid grid-cols-2 gap-3 sm:grid-cols-4 md:grid-cols-6 lg:grid-cols-8">
                {departmentBeds.map((bed) => (
                  <StaggerItem key={bed.id}>
                    <BedCard bed={bed} onClick={() => handleBedClick(bed)} />
                  </StaggerItem>
                ))}
              </StaggerContainer>
            </div>
          ))}

        <AdmitPatientDialog
          bed={admitBed}
          open={admitBed !== null}
          onOpenChange={(open) => !open && setAdmitBed(null)}
        />
        <BedDetailDialog
          bed={detailBed}
          open={detailBed !== null}
          onOpenChange={(open) => !open && setDetailBed(null)}
        />
      </div>
    </PageTransition>
  );
}
