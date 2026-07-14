"use client";

import { useQuery } from "@tanstack/react-query";
import { useTranslations } from "next-intl";
import {
  Bar,
  BarChart,
  CartesianGrid,
  Legend,
  Line,
  LineChart,
  ResponsiveContainer,
  Tooltip,
  XAxis,
  YAxis,
} from "recharts";
import { api } from "@/lib/api";
import { Card, CardContent, CardHeader, CardTitle } from "@/components/ui/card";
import { Skeleton } from "@/components/ui/skeleton";
import { PageTransition } from "@/components/motion/page-transition";
import type { AdmissionsTrendPoint, DepartmentOccupancy, FinancialSummary } from "@/types/reports";

export default function ReportsPage() {
  const t = useTranslations("reports");

  const occupancyQuery = useQuery<DepartmentOccupancy[]>({
    queryKey: ["department-occupancy"],
    queryFn: () => api.get<DepartmentOccupancy[]>("/reports/department-occupancy"),
  });
  const trendQuery = useQuery<AdmissionsTrendPoint[]>({
    queryKey: ["admissions-trend"],
    queryFn: () => api.get<AdmissionsTrendPoint[]>("/reports/admissions-trend?days=14"),
  });
  const financeQuery = useQuery<FinancialSummary>({
    queryKey: ["financial-summary"],
    queryFn: () => api.get<FinancialSummary>("/reports/financial-summary"),
  });

  const occupancyData = [...(occupancyQuery.data ?? [])]
    .sort((a, b) => b.occupancy_rate - a.occupancy_rate)
    .map((d) => ({ name: d.department_name, occupancy: Math.round(d.occupancy_rate * 100) }));

  const trendData = (trendQuery.data ?? []).map((p) => ({
    day: new Date(p.day).toLocaleDateString(undefined, { month: "short", day: "numeric" }),
    [t("admissions")]: p.admissions,
    [t("discharges")]: p.discharges,
  }));

  return (
    <PageTransition>
      <div className="flex flex-col gap-6">
        <div>
          <h1 className="text-display text-xl">{t("title")}</h1>
          <p className="text-sm text-muted-foreground">{t("subtitle")}</p>
        </div>

        {financeQuery.data && (
          <div className="grid gap-4 sm:grid-cols-2 lg:grid-cols-4">
            <Card className="shadow-soft">
              <CardHeader>
                <CardTitle className="text-sm text-muted-foreground">{t("totalInvoiced")}</CardTitle>
              </CardHeader>
              <CardContent className="text-2xl font-semibold" dir="ltr">
                {financeQuery.data.total_invoiced.toLocaleString()} XOF
              </CardContent>
            </Card>
            <Card className="shadow-soft">
              <CardHeader>
                <CardTitle className="text-sm text-muted-foreground">{t("totalPaid")}</CardTitle>
              </CardHeader>
              <CardContent className="text-2xl font-semibold text-success" dir="ltr">
                {financeQuery.data.total_paid.toLocaleString()} XOF
              </CardContent>
            </Card>
            <Card className="shadow-soft">
              <CardHeader>
                <CardTitle className="text-sm text-muted-foreground">{t("totalPending")}</CardTitle>
              </CardHeader>
              <CardContent className="text-2xl font-semibold text-warning" dir="ltr">
                {financeQuery.data.total_pending.toLocaleString()} XOF
              </CardContent>
            </Card>
            <Card className="shadow-soft">
              <CardHeader>
                <CardTitle className="text-sm text-muted-foreground">{t("totalOverdue")}</CardTitle>
              </CardHeader>
              <CardContent className="text-2xl font-semibold text-destructive" dir="ltr">
                {financeQuery.data.total_overdue.toLocaleString()} XOF
              </CardContent>
            </Card>
          </div>
        )}

        <div className="grid gap-4 lg:grid-cols-2">
          <Card className="shadow-soft">
            <CardHeader>
              <CardTitle className="text-base">{t("departmentOccupancyTitle")}</CardTitle>
            </CardHeader>
            <CardContent>
              {occupancyQuery.isLoading ? (
                <Skeleton className="h-64 w-full" />
              ) : (
                <ResponsiveContainer width="100%" height={280}>
                  <BarChart data={occupancyData} layout="vertical" margin={{ left: 24 }}>
                    <CartesianGrid strokeDasharray="3 3" horizontal={false} stroke="var(--border)" />
                    <XAxis type="number" domain={[0, 100]} unit="%" stroke="var(--muted-foreground)" fontSize={12} />
                    <YAxis
                      type="category"
                      dataKey="name"
                      width={140}
                      stroke="var(--muted-foreground)"
                      fontSize={12}
                    />
                    <Tooltip
                      contentStyle={{
                        background: "var(--popover)",
                        border: "1px solid var(--border)",
                        borderRadius: 8,
                        fontSize: 12,
                      }}
                      formatter={(value) => [`${value}%`, t("occupancy")]}
                    />
                    <Bar dataKey="occupancy" fill="var(--color-chart-1)" radius={[0, 4, 4, 0]} />
                  </BarChart>
                </ResponsiveContainer>
              )}
            </CardContent>
          </Card>

          <Card className="shadow-soft">
            <CardHeader>
              <CardTitle className="text-base">{t("admissionsTrendTitle")}</CardTitle>
            </CardHeader>
            <CardContent>
              {trendQuery.isLoading ? (
                <Skeleton className="h-64 w-full" />
              ) : (
                <ResponsiveContainer width="100%" height={280}>
                  <LineChart data={trendData} margin={{ left: -16 }}>
                    <CartesianGrid strokeDasharray="3 3" stroke="var(--border)" />
                    <XAxis dataKey="day" stroke="var(--muted-foreground)" fontSize={12} />
                    <YAxis allowDecimals={false} stroke="var(--muted-foreground)" fontSize={12} />
                    <Tooltip
                      contentStyle={{
                        background: "var(--popover)",
                        border: "1px solid var(--border)",
                        borderRadius: 8,
                        fontSize: 12,
                      }}
                    />
                    <Legend wrapperStyle={{ fontSize: 12 }} />
                    <Line
                      type="monotone"
                      dataKey={t("admissions")}
                      stroke="var(--color-chart-1)"
                      strokeWidth={2}
                      dot={false}
                    />
                    <Line
                      type="monotone"
                      dataKey={t("discharges")}
                      stroke="var(--color-chart-2)"
                      strokeWidth={2}
                      dot={false}
                    />
                  </LineChart>
                </ResponsiveContainer>
              )}
            </CardContent>
          </Card>
        </div>
      </div>
    </PageTransition>
  );
}
