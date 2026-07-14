"use client";

import { useState } from "react";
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
import { StatusBadge, type StatusTone } from "@/components/shared/status-badge";
import { usePaginatedResource } from "@/hooks/use-paginated-resource";
import type { DiseaseCase } from "@/types/disease-case";

const PAGE_SIZE = 20;

const STATUS_TONE: Record<string, StatusTone> = {
  active: "warning",
  recovered: "success",
  deceased: "destructive",
};

const SEVERITY_TONE: Record<string, StatusTone> = {
  mild: "success",
  moderate: "warning",
  severe: "destructive",
};

export default function PublicHealthPage() {
  const [status, setStatus] = useState<string>("");
  const [page, setPage] = useState(1);
  const t = useTranslations("publicHealth");
  const tc = useTranslations("common");

  const { data, isLoading, isFetching, isError } = usePaginatedResource<DiseaseCase>(
    "disease-cases",
    "/public-health/cases",
    { status: status || undefined, page, page_size: PAGE_SIZE },
  );

  const statusLabel: Record<string, string> = {
    active: t("statusActive"),
    recovered: t("statusRecovered"),
    deceased: t("statusDeceased"),
  };
  const severityLabel: Record<string, string> = {
    mild: t("severityMild"),
    moderate: t("severityModerate"),
    severe: t("severitySevere"),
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
            <SelectItem value="active">{t("statusActive")}</SelectItem>
            <SelectItem value="recovered">{t("statusRecovered")}</SelectItem>
            <SelectItem value="deceased">{t("statusDeceased")}</SelectItem>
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
            <TableHead>{t("columnCondition")}</TableHead>
            <TableHead>{t("columnDepartment")}</TableHead>
            <TableHead>{t("columnSeverity")}</TableHead>
            <TableHead>{t("columnReportedAt")}</TableHead>
            <TableHead>{tc("status")}</TableHead>
          </TableRow>
        </TableHeader>
        <TableBody>
          {isLoading &&
            Array.from({ length: 6 }).map((_, i) => (
              <TableRow key={i}>
                {Array.from({ length: 5 }).map((__, j) => (
                  <TableCell key={j}>
                    <Skeleton className="h-4 w-full max-w-32" />
                  </TableCell>
                ))}
              </TableRow>
            ))}

          {!isLoading && data?.items.length === 0 && (
            <TableRow>
              <TableCell colSpan={5} className="h-24 text-center text-muted-foreground">
                {tc("noResults")}
              </TableCell>
            </TableRow>
          )}

          {!isLoading &&
            data?.items.map((diseaseCase) => (
              <TableRow key={diseaseCase.id} className="transition-colors hover:bg-accent/40">
                <TableCell className="font-medium">{diseaseCase.condition_name}</TableCell>
                <TableCell className="text-sm">{diseaseCase.department_name ?? "—"}</TableCell>
                <TableCell>
                  <StatusBadge tone={SEVERITY_TONE[diseaseCase.severity]}>{severityLabel[diseaseCase.severity] ?? diseaseCase.severity}</StatusBadge>
                </TableCell>
                <TableCell className="text-sm" dir="ltr">
                  {new Date(diseaseCase.reported_at).toLocaleDateString()}
                </TableCell>
                <TableCell>
                  <StatusBadge tone={STATUS_TONE[diseaseCase.status]}>{statusLabel[diseaseCase.status] ?? diseaseCase.status}</StatusBadge>
                </TableCell>
              </TableRow>
            ))}
        </TableBody>
      </Table>
    </ListPageShell>
  );
}
