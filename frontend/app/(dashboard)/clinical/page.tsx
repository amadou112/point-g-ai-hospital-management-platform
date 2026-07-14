"use client";

import { useState } from "react";
import Link from "next/link";
import { useTranslations } from "next-intl";
import { Skeleton } from "@/components/ui/skeleton";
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
import { StatusBadge } from "@/components/shared/status-badge";
import { usePaginatedResource } from "@/hooks/use-paginated-resource";
import type { Encounter } from "@/types/clinical";

const PAGE_SIZE = 20;

export default function ClinicalPage() {
  const [status, setStatus] = useState<string>("");
  const [page, setPage] = useState(1);
  const t = useTranslations("clinical");
  const tc = useTranslations("common");

  const { data, isLoading, isFetching, isError } = usePaginatedResource<Encounter>(
    "encounters",
    "/clinical/encounters",
    { status: status || undefined, page, page_size: PAGE_SIZE },
  );

  const typeLabel: Record<string, string> = {
    outpatient: t("typeOutpatient"),
    inpatient: t("typeInpatient"),
    emergency: t("typeEmergency"),
    telemedicine: t("typeTelemedicine"),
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
              {(value: string | null) =>
                value ? (value === "open" ? t("statusOpen") : t("statusClosed")) : tc("allStatuses")
              }
            </SelectValue>
          </SelectTrigger>
          <SelectContent>
            <SelectItem value="open">{t("statusOpen")}</SelectItem>
            <SelectItem value="closed">{t("statusClosed")}</SelectItem>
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
            <TableHead>{t("columnPatient")}</TableHead>
            <TableHead>{t("columnType")}</TableHead>
            <TableHead>{t("columnComplaint")}</TableHead>
            <TableHead>{t("columnClinician")}</TableHead>
            <TableHead>{t("columnDepartment")}</TableHead>
            <TableHead>{t("columnVisitDate")}</TableHead>
            <TableHead>{tc("status")}</TableHead>
          </TableRow>
        </TableHeader>
        <TableBody>
          {isLoading &&
            Array.from({ length: 6 }).map((_, i) => (
              <TableRow key={i}>
                {Array.from({ length: 7 }).map((__, j) => (
                  <TableCell key={j}>
                    <Skeleton className="h-4 w-full max-w-32" />
                  </TableCell>
                ))}
              </TableRow>
            ))}

          {!isLoading && data?.items.length === 0 && (
            <TableRow>
              <TableCell colSpan={7} className="h-24 text-center text-muted-foreground">
                {tc("noResults")}
              </TableCell>
            </TableRow>
          )}

          {!isLoading &&
            data?.items.map((encounter) => (
              <TableRow key={encounter.id} className="transition-colors hover:bg-accent/40">
                <TableCell>
                  <Link href={`/patients/${encounter.patient_id}`} className="font-medium hover:underline">
                    {encounter.patient_name}
                  </Link>
                </TableCell>
                <TableCell className="text-sm">{typeLabel[encounter.encounter_type] ?? encounter.encounter_type}</TableCell>
                <TableCell className="text-sm">
                  {encounter.chief_complaint}
                  {encounter.diagnosis && (
                    <span className="block text-xs text-muted-foreground">{encounter.diagnosis}</span>
                  )}
                </TableCell>
                <TableCell className="text-sm">{encounter.clinician_name ?? "—"}</TableCell>
                <TableCell className="text-sm">{encounter.department_name ?? "—"}</TableCell>
                <TableCell className="text-sm" dir="ltr">
                  {new Date(encounter.visit_at).toLocaleString()}
                </TableCell>
                <TableCell>
                  <StatusBadge tone={encounter.status === "open" ? "info" : "neutral"}>
                    {encounter.status === "open" ? t("statusOpen") : t("statusClosed")}
                  </StatusBadge>
                </TableCell>
              </TableRow>
            ))}
        </TableBody>
      </Table>
    </ListPageShell>
  );
}
