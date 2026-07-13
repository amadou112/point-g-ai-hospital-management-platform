"use client";

import {
  Users,
  BedDouble,
  Activity,
  Building2,
  UserCog,
  PieChart,
} from "lucide-react";
import { useTranslations } from "next-intl";
import { StatCard } from "@/components/dashboard/stat-card";
import { useExecutiveSummary } from "@/hooks/use-executive-summary";
import { PageTransition } from "@/components/motion/page-transition";
import { StaggerContainer, StaggerItem } from "@/components/motion/stagger";

export default function DashboardPage() {
  const { data, isLoading, isError } = useExecutiveSummary();
  const t = useTranslations("dashboard");

  return (
    <PageTransition>
      <div className="flex flex-col gap-6">
        <div>
          <h1 className="text-display text-xl">{t("title")}</h1>
          <p className="text-sm text-muted-foreground">{t("subtitle")}</p>
        </div>

        {isError && (
          <div className="rounded-md border border-destructive/30 bg-destructive/10 p-4 text-sm text-destructive">
            {t("loadError")}
          </div>
        )}

        <StaggerContainer className="grid gap-4 sm:grid-cols-2 lg:grid-cols-3 xl:grid-cols-4">
          <StaggerItem>
            <StatCard
              label={t("registeredPatients")}
              value={data?.total_patients ?? "—"}
              icon={Users}
              loading={isLoading}
              hint={
                data ? t("registeredToday", { count: data.patients_registered_today }) : undefined
              }
            />
          </StaggerItem>
          <StaggerItem>
            <StatCard
              label={t("currentInpatients")}
              value={data?.current_inpatients ?? "—"}
              icon={Activity}
              loading={isLoading}
            />
          </StaggerItem>
          <StaggerItem>
            <StatCard
              label={t("bedOccupancy")}
              value={data ? `${Math.round(data.bed_occupancy_rate * 100)}%` : "—"}
              icon={BedDouble}
              loading={isLoading}
              hint={
                data
                  ? t("bedsOccupiedHint", {
                      occupied: data.beds_occupied,
                      total: data.beds_total,
                      available: data.beds_available,
                    })
                  : undefined
              }
            />
          </StaggerItem>
          <StaggerItem>
            <StatCard
              label={t("departments")}
              value={data?.total_departments ?? "—"}
              icon={Building2}
              loading={isLoading}
            />
          </StaggerItem>
          <StaggerItem>
            <StatCard
              label={t("staffOnRecord")}
              value={data?.total_employees ?? "—"}
              icon={UserCog}
              loading={isLoading}
            />
          </StaggerItem>
          <StaggerItem>
            <StatCard
              label={t("dataRefreshed")}
              value={
                data ? new Date(data.generated_at).toLocaleTimeString() : "—"
              }
              icon={PieChart}
              loading={isLoading}
            />
          </StaggerItem>
        </StaggerContainer>

        <div className="rounded-lg border border-dashed p-8 text-center text-sm text-muted-foreground">
          {t("footerNote")}
        </div>
      </div>
    </PageTransition>
  );
}
