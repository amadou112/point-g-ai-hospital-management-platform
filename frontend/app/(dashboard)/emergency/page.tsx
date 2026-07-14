"use client";

import { useState } from "react";
import Link from "next/link";
import { useTranslations } from "next-intl";
import { Skeleton } from "@/components/ui/skeleton";
import { Badge } from "@/components/ui/badge";
import {
  Table,
  TableBody,
  TableCell,
  TableHead,
  TableHeader,
  TableRow,
} from "@/components/ui/table";
import { Select, SelectContent, SelectItem, SelectTrigger, SelectValue } from "@/components/ui/select";
import { ListPageShell } from "@/components/shared/list-page-shell";
import { StatusBadge, type StatusTone } from "@/components/shared/status-badge";
import { usePaginatedResource } from "@/hooks/use-paginated-resource";
import type { EmergencyCase } from "@/types/emergency";

const PAGE_SIZE = 20;

const STATUS_TONE: Record<string, StatusTone> = {
  waiting: "warning",
  in_treatment: "info",
  admitted: "success",
  discharged: "neutral",
  left_without_treatment: "destructive",
};

const TRIAGE_TONE: Record<number, StatusTone> = {
  1: "destructive",
  2: "destructive",
  3: "warning",
  4: "info",
  5: "neutral",
};

export default function EmergencyPage() {
  const [status, setStatus] = useState<string>("");
  const [page, setPage] = useState(1);
  const t = useTranslations("emergency");
  const tc = useTranslations("common");

  const { data, isLoading, isFetching, isError } = usePaginatedResource<EmergencyCase>(
    "emergency-cases",
    "/emergency/cases",
    { status: status || undefined, page, page_size: PAGE_SIZE },
  );

  const statusLabel: Record<string, string> = {
    waiting: t("statusWaiting"),
    in_treatment: t("statusInTreatment"),
    admitted: t("statusAdmitted"),
    discharged: t("statusDischarged"),
    left_without_treatment: t("statusLeftWithoutTreatment"),
  };

  const totalPages = data ? Math.max(1, Math.ceil(data.total / PAGE_SIZE)) : 1;

  return (
    <ListPageShell
      title={t("title")}
      subtitle={t("subtitle")}
      filters={
        <Select value={status} onValueChange={(v) => { setStatus(v ?? ""); setPage(1); }}>
          <SelectTrigger className="w-48">
            <SelectValue placeholder={tc("allStatuses")}>
              {(value: string | null) => (value ? statusLabel[value] ?? value : tc("allStatuses"))}
            </SelectValue>
          </SelectTrigger>
          <SelectContent>
            <SelectItem value="waiting">{t("statusWaiting")}</SelectItem>
            <SelectItem value="in_treatment">{t("statusInTreatment")}</SelectItem>
            <SelectItem value="admitted">{t("statusAdmitted")}</SelectItem>
            <SelectItem value="discharged">{t("statusDischarged")}</SelectItem>
            <SelectItem value="left_without_treatment">{t("statusLeftWithoutTreatment")}</SelectItem>
          </SelectContent>
        </Select>
      }
      isError={isError}
      errorMessage={tc("loadError")}
      totalLabel={data ? tc("resultsCount", { count: data.total }) : ""}
      isFetching={isFetching && !isLoading}
      refreshingLabel={tc("refreshing")}
      page={page}
      totalPages={totalPages}
      onPageChange={setPage}
      previousLabel={tc("previous")}
      nextLabel={tc("next")}
      pageLabel={tc("pageOf", { page, total: totalPages })}
    >
      <Table>
        <TableHeader>
          <TableRow>
            <TableHead>{t("columnTriage")}</TableHead>
            <TableHead>{t("columnPatient")}</TableHead>
            <TableHead>{t("columnComplaint")}</TableHead>
            <TableHead>{t("columnArrival")}</TableHead>
            <TableHead>{t("columnBed")}</TableHead>
            <TableHead>{tc("status")}</TableHead>
          </TableRow>
        </TableHeader>
        <TableBody>
          {isLoading &&
            Array.from({ length: 6 }).map((_, i) => (
              <TableRow key={i}>
                {Array.from({ length: 6 }).map((__, j) => (
                  <TableCell key={j}>
                    <Skeleton className="h-4 w-full max-w-32" />
                  </TableCell>
                ))}
              </TableRow>
            ))}

          {!isLoading && data?.items.length === 0 && (
            <TableRow>
              <TableCell colSpan={6} className="h-24 text-center text-muted-foreground">
                {tc("noResults")}
              </TableCell>
            </TableRow>
          )}

          {!isLoading &&
            data?.items.map((emergencyCase) => (
              <TableRow key={emergencyCase.id} className="transition-colors hover:bg-accent/40">
                <TableCell>
                  <Badge
                    variant="outline"
                    className={
                      TRIAGE_TONE[emergencyCase.triage_level] === "destructive"
                        ? "border-destructive/30 bg-destructive/10 text-destructive"
                        : TRIAGE_TONE[emergencyCase.triage_level] === "warning"
                          ? "border-warning/30 bg-warning/10 text-warning"
                          : TRIAGE_TONE[emergencyCase.triage_level] === "info"
                            ? "border-primary/30 bg-primary/10 text-primary"
                            : "border-border bg-muted text-muted-foreground"
                    }
                  >
                    {t("triageLevel", { level: emergencyCase.triage_level })}
                  </Badge>
                </TableCell>
                <TableCell>
                  {emergencyCase.patient_id ? (
                    <Link href={`/patients/${emergencyCase.patient_id}`} className="font-medium hover:underline">
                      {emergencyCase.patient_name}
                    </Link>
                  ) : (
                    "—"
                  )}
                </TableCell>
                <TableCell className="text-sm">{emergencyCase.chief_complaint}</TableCell>
                <TableCell className="text-sm" dir="ltr">
                  {new Date(emergencyCase.arrival_at).toLocaleString()}
                </TableCell>
                <TableCell className="text-sm" dir="ltr">{emergencyCase.bed_number ?? "—"}</TableCell>
                <TableCell>
                  <StatusBadge tone={STATUS_TONE[emergencyCase.status]}>
                    {statusLabel[emergencyCase.status] ?? emergencyCase.status}
                  </StatusBadge>
                </TableCell>
              </TableRow>
            ))}
        </TableBody>
      </Table>
    </ListPageShell>
  );
}
