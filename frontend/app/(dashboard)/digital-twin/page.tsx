"use client";

import { useQuery } from "@tanstack/react-query";
import { useTranslations } from "next-intl";
import { motion } from "framer-motion";
import { api } from "@/lib/api";
import { Skeleton } from "@/components/ui/skeleton";
import { PageTransition } from "@/components/motion/page-transition";
import { StaggerContainer, StaggerItem } from "@/components/motion/stagger";
import { cn } from "@/lib/utils";
import type { DepartmentOccupancy } from "@/types/reports";

function occupancyTone(rate: number): string {
  if (rate >= 0.9) return "bg-destructive";
  if (rate >= 0.7) return "bg-warning";
  return "bg-success";
}

export default function DigitalTwinPage() {
  const t = useTranslations("digitalTwin");
  const { data, isLoading, isError } = useQuery<DepartmentOccupancy[]>({
    queryKey: ["department-occupancy"],
    queryFn: () => api.get<DepartmentOccupancy[]>("/reports/department-occupancy"),
    refetchInterval: 30_000,
  });

  return (
    <PageTransition>
      <div className="flex flex-col gap-6">
        <div>
          <h1 className="text-display text-xl">{t("title")}</h1>
          <p className="text-sm text-muted-foreground">{t("subtitle")}</p>
        </div>

        <div className="rounded-md border border-primary/20 bg-primary/5 p-3 text-xs text-muted-foreground">
          {t("disclaimer")}
        </div>

        {isError && (
          <div className="rounded-md border border-destructive/30 bg-destructive/10 p-4 text-sm text-destructive">
            {t("loadError")}
          </div>
        )}

        {isLoading && (
          <div className="grid gap-4 sm:grid-cols-2 lg:grid-cols-3">
            {Array.from({ length: 6 }).map((_, i) => (
              <Skeleton key={i} className="h-32 w-full" />
            ))}
          </div>
        )}

        {!isLoading && data && (
          <StaggerContainer className="grid gap-4 sm:grid-cols-2 lg:grid-cols-3">
            {data.map((department) => {
              const percent = Math.round(department.occupancy_rate * 100);
              return (
                <StaggerItem key={department.department_id}>
                  <div className="flex h-full flex-col gap-3 rounded-lg border p-4 shadow-soft">
                    <div className="flex items-center justify-between">
                      <span className="font-medium">{department.department_name}</span>
                      <span className="text-sm text-muted-foreground">
                        {department.beds_occupied}/{department.beds_total}
                      </span>
                    </div>
                    <div className="h-2.5 w-full overflow-hidden rounded-full bg-muted">
                      <motion.div
                        className={cn("h-full rounded-full", occupancyTone(department.occupancy_rate))}
                        initial={{ width: 0 }}
                        animate={{ width: `${percent}%` }}
                        transition={{ duration: 0.6, ease: [0.22, 1, 0.36, 1] }}
                      />
                    </div>
                    <span className="text-xs text-muted-foreground">
                      {t("occupancyPercent", { percent })}
                    </span>
                  </div>
                </StaggerItem>
              );
            })}
          </StaggerContainer>
        )}
      </div>
    </PageTransition>
  );
}
