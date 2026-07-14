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
import type { MaintenanceRequest } from "@/types/maintenance-request";

const PAGE_SIZE = 20;

const STATUS_TONE: Record<string, StatusTone> = {
  open: "warning",
  in_progress: "info",
  resolved: "success",
};

const PRIORITY_TONE: Record<string, StatusTone> = {
  low: "neutral",
  medium: "info",
  high: "warning",
  urgent: "destructive",
};

export default function FacilitiesPage() {
  const [status, setStatus] = useState<string>("");
  const [page, setPage] = useState(1);
  const t = useTranslations("facilities");
  const tc = useTranslations("common");

  const { data, isLoading, isFetching, isError } = usePaginatedResource<MaintenanceRequest>(
    "maintenance-requests",
    "/facilities/requests",
    { status: status || undefined, page, page_size: PAGE_SIZE },
  );

  const statusLabel: Record<string, string> = {
    open: t("statusOpen"),
    in_progress: t("statusInProgress"),
    resolved: t("statusResolved"),
  };
  const priorityLabel: Record<string, string> = {
    low: t("priorityLow"),
    medium: t("priorityMedium"),
    high: t("priorityHigh"),
    urgent: t("priorityUrgent"),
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
            <SelectItem value="open">{t("statusOpen")}</SelectItem>
            <SelectItem value="in_progress">{t("statusInProgress")}</SelectItem>
            <SelectItem value="resolved">{t("statusResolved")}</SelectItem>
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
            <TableHead>{t("columnLocation")}</TableHead>
            <TableHead>{t("columnIssue")}</TableHead>
            <TableHead>{t("columnPriority")}</TableHead>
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
            data?.items.map((request) => (
              <TableRow key={request.id} className="transition-colors hover:bg-accent/40">
                <TableCell className="font-medium">{request.location}</TableCell>
                <TableCell className="text-sm">{request.issue_description}</TableCell>
                <TableCell>
                  <StatusBadge tone={PRIORITY_TONE[request.priority]}>{priorityLabel[request.priority] ?? request.priority}</StatusBadge>
                </TableCell>
                <TableCell className="text-sm" dir="ltr">
                  {new Date(request.reported_at).toLocaleDateString()}
                </TableCell>
                <TableCell>
                  <StatusBadge tone={STATUS_TONE[request.status]}>{statusLabel[request.status] ?? request.status}</StatusBadge>
                </TableCell>
              </TableRow>
            ))}
        </TableBody>
      </Table>
    </ListPageShell>
  );
}
