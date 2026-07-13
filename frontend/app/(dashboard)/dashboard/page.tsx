"use client";

import {
  Users,
  BedDouble,
  Activity,
  Building2,
  UserCog,
  PieChart,
} from "lucide-react";
import { StatCard } from "@/components/dashboard/stat-card";
import { useExecutiveSummary } from "@/hooks/use-executive-summary";
import { PageTransition } from "@/components/motion/page-transition";
import { StaggerContainer, StaggerItem } from "@/components/motion/stagger";

export default function DashboardPage() {
  const { data, isLoading, isError } = useExecutiveSummary();

  return (
    <PageTransition>
      <div className="flex flex-col gap-6">
        <div>
          <h1 className="text-display text-xl">Executive Dashboard</h1>
          <p className="text-sm text-muted-foreground">
            Real-time overview of hospital operations. All figures are drawn
            from synthetic demonstration data.
          </p>
        </div>

        {isError && (
          <div className="rounded-md border border-destructive/30 bg-destructive/10 p-4 text-sm text-destructive">
            Could not load the executive summary from the API. Confirm the
            backend is running and you are signed in.
          </div>
        )}

        <StaggerContainer className="grid gap-4 sm:grid-cols-2 lg:grid-cols-3 xl:grid-cols-4">
          <StaggerItem>
            <StatCard
              label="Registered Patients"
              value={data?.total_patients ?? "—"}
              icon={Users}
              loading={isLoading}
              hint={
                data ? `${data.patients_registered_today} registered today` : undefined
              }
            />
          </StaggerItem>
          <StaggerItem>
            <StatCard
              label="Current Inpatients"
              value={data?.current_inpatients ?? "—"}
              icon={Activity}
              loading={isLoading}
            />
          </StaggerItem>
          <StaggerItem>
            <StatCard
              label="Bed Occupancy"
              value={data ? `${Math.round(data.bed_occupancy_rate * 100)}%` : "—"}
              icon={BedDouble}
              loading={isLoading}
              hint={
                data
                  ? `${data.beds_occupied}/${data.beds_total} beds occupied · ${data.beds_available} available`
                  : undefined
              }
            />
          </StaggerItem>
          <StaggerItem>
            <StatCard
              label="Departments"
              value={data?.total_departments ?? "—"}
              icon={Building2}
              loading={isLoading}
            />
          </StaggerItem>
          <StaggerItem>
            <StatCard
              label="Staff on Record"
              value={data?.total_employees ?? "—"}
              icon={UserCog}
              loading={isLoading}
            />
          </StaggerItem>
          <StaggerItem>
            <StatCard
              label="Data Refreshed"
              value={
                data ? new Date(data.generated_at).toLocaleTimeString() : "—"
              }
              icon={PieChart}
              loading={isLoading}
            />
          </StaggerItem>
        </StaggerContainer>

        <div className="rounded-lg border border-dashed p-8 text-center text-sm text-muted-foreground">
          Emergency activity, laboratory/radiology turnaround, medication
          shortages, procurement, equipment status, and the AI-generated daily
          summary will populate here as later modules are built (see CLAUDE.md
          §5.21).
        </div>
      </div>
    </PageTransition>
  );
}
